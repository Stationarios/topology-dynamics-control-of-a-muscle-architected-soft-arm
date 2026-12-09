"""Compare unchanged and experimental compiled kernels on isolated scenes."""
import os,sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT))
os.environ.setdefault('NUMBA_CACHE_DIR',str(ROOT.parent/'.cache/contact-test'))
import numpy as np
import contact_revised as revised
import Connections.contact_with_rigid_body as original
BASE=Path(__file__).resolve().parent

def kernel(module,start=(-.5,0,.9),edge=(1,0,0),velocity=(0,0,0),cylinder_edge=(0,4,0)):
 x=np.array(start,dtype=float).reshape(3,1);e=np.array(edge,dtype=float).reshape(3,1)
 f=np.zeros((3,2));fc=np.zeros((3,1));tau=np.zeros((3,1));ce=np.array(cylinder_edge,dtype=float)
 module._calculate_contact_forces(x,e,np.array([0.,-2.,0.]),ce,np.array([1.]),np.array([np.linalg.norm(e)+np.linalg.norm(ce)]),np.zeros((3,2)),f,fc,tau,np.eye(3),np.tile(np.array(velocity,dtype=float).reshape(3,1),(1,2)),np.zeros((3,1)),100.,1.,np.array([0.,-2.,0.])+ce/2)
 return f,fc,tau

def wrapper(module):
 # One physical segment x=0..2,z=0, cylinder x=0,z=.5.
 f=np.zeros((3,2));fc=np.zeros((3,1));tau=np.zeros((3,1))
 director=np.array([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]])[:,:,None]
 module.ExternalContactForMemoryBlock._apply_forces(
 np.array([100.]),np.array([1.]),1,np.array([0]),np.array([0]),
 np.array([0]),np.array([1]),np.array([0]),np.array([2]),np.array([0]),np.array([1]),
 np.array([[0.,2.],[0.,0.],[0.,0.]]),np.array([[1.],[0.],[0.]]),np.array([.25]),np.array([2.]),
 np.zeros((3,2)),f,np.zeros((3,2)),np.array([[0.],[0.],[.5]]),director,np.array([.5]),np.array([4.]),fc,np.zeros((3,1)),tau)
 return f,fc,tau

def summary(a):
 f,fc,tau=a
 return dict(force=f.sum(axis=1).tolist(),finite=bool(all(np.isfinite(x).all() for x in a)),balance=float(np.linalg.norm(f.sum(axis=1)+fc[:,0])))
scenes={'stationary':{},'approaching':{'velocity':(0,0,-20)},'separating':{'velocity':(0,0,20)},'no_contact':{'start':(-.5,0,2.)},'axis_intersection':{'start':(-.5,0,0)},'parallel':{'start':(.9,-.5,0),'edge':(0,1,0)},'near_parallel':{'start':(.9,-.5,0),'edge':(1e-4,1,0)}}
results={}
for name,kw in scenes.items():
 results[name]={m:summary(kernel(mod,**kw)) for m,mod in [('original',original),('revised',revised)]}
results['wrapper_interval']={m:summary(wrapper(mod)) for m,mod in [('original',original),('revised',revised)]}
for name,row in results.items():
 assert row['revised']['finite'],name
 assert row['revised']['balance']<1e-10,name
for name in ['stationary','approaching','no_contact','parallel','near_parallel']:
 assert np.allclose(results[name]['original']['force'],results[name]['revised']['force']),name
assert results['separating']['original']['force'][2]<0
assert np.allclose(results['separating']['revised']['force'],0)
assert not results['axis_intersection']['original']['finite']
assert np.allclose(results['wrapper_interval']['original']['force'],0)
assert results['wrapper_interval']['revised']['force'][2]<0
try:kernel(revised,edge=(0,0,0))
except ValueError:results['degenerate_segment']={'revised':'explicit ValueError'}
else:raise AssertionError('Degenerate segment was not rejected')
# Only the last element touches: validate the corrected endpoint weights.
def distal(module):
    f=np.zeros((3,3));fc=np.zeros((3,1));tau=np.zeros((3,1))
    module._calculate_contact_forces(np.array([[2.,1.],[0.,0.],[.9,.9]]),np.array([[-1.,-1.],[0.,0.],[0.,0.]]),np.array([0.,-2.,0.]),np.array([0.,4.,0.]),np.ones(2),np.full(2,5.),np.zeros((3,3)),f,fc,tau,np.eye(3),np.zeros((3,3)),np.zeros((3,1)),100.,1.,np.zeros(3))
    return f,fc,tau
old=distal(original);new=distal(revised)
assert np.allclose(old[0][2],[0,5,5])
assert np.allclose(new[0][2],[0,20/3,10/3])
assert summary(new)['balance']<1e-10
results['distal_endpoint']={'original_node_z_forces':old[0][2].tolist(),'revised_node_z_forces':new[0][2].tolist()}
p=json.loads((BASE/'provenance.json').read_text())
assert hashlib.sha256((ROOT/p['original']).read_bytes()).hexdigest()==p['original_sha256']
assert hashlib.sha256((BASE/'contact_revised.py').read_bytes()).hexdigest()==p['revised_sha256']
def clean(x):
 if isinstance(x,float) and not np.isfinite(x):return None
 if isinstance(x,list):return [clean(v) for v in x]
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 return x
report=ROOT/'reproduction/reports/rotated_comparison/contact_revision_tests.json'
report.write_text(json.dumps(clean({'provenance':p,'results':results,'assertions':'passed'}),indent=2))
for k,v in results.items():print(k,clean(v))
print('All assertions passed.')

