"""Small isolated probes of the unchanged compiled contact kernel."""
import os,sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
os.environ.setdefault('NUMBA_CACHE_DIR',str(ROOT/'.cache/numba-a'))
import numpy as np
from Connections.contact_with_rigid_body import _calculate_contact_forces,_find_min_dist
out=ROOT/'reproduction/reports/rotated_comparison';out.mkdir(exist_ok=True)
source=ROOT/'Connections/contact_with_rigid_body.py'
initial_hash=hashlib.sha256(source.read_bytes()).hexdigest()

def probe(name,start,edge,cylinder_start,cylinder_edge,radius_sum,velocity):
 start=np.array(start,dtype=float);edge=np.array(edge,dtype=float);cs=np.array(cylinder_start,dtype=float);ce=np.array(cylinder_edge,dtype=float)
 rod_force=np.zeros((3,2));cyl_force=np.zeros((3,1));torque=np.zeros((3,1))
 delta,_=_find_min_dist(start,edge,cs,ce);distance=float(np.linalg.norm(delta))
 result=dict(name=name,start=start.tolist(),edge=edge.tolist(),cylinder_start=cs.tolist(),cylinder_edge=ce.tolist(),radius_sum=radius_sum,velocity=velocity,distance=distance,overlap=radius_sum-distance)
 try:
  _calculate_contact_forces(start.reshape(3,1),edge.reshape(3,1),cs,ce,np.array([radius_sum]),np.array([np.linalg.norm(edge)+np.linalg.norm(ce)]),np.zeros((3,2)),rod_force,cyl_force,torque,np.eye(3),np.tile(np.array(velocity,dtype=float).reshape(3,1),(1,2)),np.zeros((3,1)),100.,1.,cs+ce/2)
  result.update(rod_total_force=rod_force.sum(axis=1).tolist(),cylinder_force=cyl_force[:,0].tolist(),finite=bool(np.isfinite(rod_force).all() and np.isfinite(cyl_force).all() and np.isfinite(torque).all()),force_balance=(rod_force.sum(axis=1)+cyl_force[:,0]).tolist())
 except Exception as exc:result['exception']=repr(exc)
 return result
r=[]
r.append(probe('physical_node_interval',[0,0,0],[2,0,0],[0,-2,.5],[0,4,0],.75,[0,0,0]))
r.append(probe('source_midpoint_interval',[1,0,0],[2,0,0],[0,-2,.5],[0,4,0],.75,[0,0,0]))
r.append(probe('stationary_overlap',[-.5,0,.9],[1,0,0],[0,-2,0],[0,4,0],1.,[0,0,0]))
r.append(probe('separating_overlap',[-.5,0,.9],[1,0,0],[0,-2,0],[0,4,0],1.,[0,0,20]))
r.append(probe('zero_axis_distance',[-.5,0,0],[1,0,0],[0,-2,0],[0,4,0],1.,[0,0,0]))
assert r[0]['overlap']>0 and r[1]['overlap']<0
assert r[2]['rod_total_force'][2]>0
assert r[3]['rod_total_force'][2]<0
assert ('exception' in r[4]) or not r[4]['finite']
assert initial_hash==hashlib.sha256(source.read_bytes()).hexdigest()
# JSON uses null for nonfinite values; finite flags retain the diagnostic outcome.
def clean(v):
 if isinstance(v,float) and not np.isfinite(v):return None
 if isinstance(v,list):return [clean(x) for x in v]
 if isinstance(v,dict):return {k:clean(x) for k,x in v.items()}
 return v
payload=dict(source_sha256=initial_hash,k=100,nu=1,initial_internal_and_external_forces='zero',execution='unchanged Numba-compiled kernel',results=clean(r))
(out/'contact_microtests.json').write_text(json.dumps(payload,indent=2),encoding='utf-8')
print(json.dumps(clean(r),indent=2))
