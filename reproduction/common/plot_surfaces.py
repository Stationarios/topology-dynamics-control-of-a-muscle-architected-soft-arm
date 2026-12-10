"""Render saved arm and cylindrical objects in fixed-view snapshots."""
import argparse, os, pickle
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--run',required=True,type=Path)
parser.add_argument('--rod-counts',nargs=3,type=int,metavar=('STRAIGHT','RING','HELICAL'))
args=parser.parse_args()
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgb
with (args.run/'observations.pickle').open('rb') as f: data=pickle.load(f)
h=data['histories'];counts=data.get('rod_counts')
if counts is None:
    if args.rod_counts is None:parser.error('Provide --rod-counts for legacy diagnostic observations')
    counts=dict(zip(['straight','ring','helical'],args.rod_counts))
ns,nr,nh=[counts[k] for k in ['straight','ring','helical']]
assert ns+nr+nh<=len(h)
if len(h[0]['time'])>1 and h[0]['time'][0]==0 and h[0]['time'][1]>1:
    h=[{key:value[1:] for key,value in history.items()} for history in h]
t=np.asarray(h[0]['time']);indices=np.unique(np.linspace(0,len(t)-1,8).astype(int))
def triangles(g):
    a,b,c,d=g[:-1,:-1],g[1:,:-1],g[1:,1:],g[:-1,1:]
    return np.concatenate([np.stack(v,axis=-2).reshape(-1,3,3) for v in [(a,b,c),(a,c,d)]])
meshes=[]
for i in indices:
    arm=np.stack([np.asarray(r['position'][i]) for r in h[ns:ns+nr]])
    arm=np.concatenate((arm,arm[:,:,:1]),axis=2)
    parts=[triangles(arm[:,[0,2,1],:].transpose(0,2,1))]; colors=[np.tile(to_rgb('#9564b0'),(len(parts[0]),1))]
    for obj in h[ns+nr+nh:]:
        c=np.asarray(obj['position'][i]);axis=c[:,-1]-c[:,0];axis/=np.linalg.norm(axis)
        u=np.cross(axis,np.eye(3)[np.argmin(abs(axis))]);u/=np.linalg.norm(u);v=np.cross(axis,u)
        a=np.linspace(0,2*np.pi,41);r=float(np.asarray(obj['radius'][i])[0])
        centers=c[:,0,None]+(c[:,-1]-c[:,0])[:,None]*np.linspace(0,1,40)
        grid=centers[:,:,None]+r*(u[:,None,None]*np.cos(a)+v[:,None,None]*np.sin(a))
        faces=triangles(grid[[0,2,1]].transpose(1,2,0))
        parts.append(faces);colors.append(np.tile(to_rgb('#efb36c'),(len(faces),1)))
    faces=np.concatenate(parts);color=np.concatenate(colors)
    normal=np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0]);normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-12)
    color*= (.55+.45*np.abs(normal@np.array([.4,-.5,.75])))[:,None]
    meshes.append((faces,color))
points=np.concatenate([f.reshape(-1,3) for f,c in meshes]);lo=points.min(axis=0)-10;hi=points.max(axis=0)+10
fig=plt.figure(figsize=(16,9),constrained_layout=True)
for j,(i,(faces,color)) in enumerate(zip(indices,meshes)):
    ax=fig.add_subplot(2,4,j+1,projection='3d')
    ax.add_collection3d(Poly3DCollection(faces,facecolors=color,edgecolors='none',antialiased=False))
    ax.set(xlim=(lo[0],hi[0]),ylim=(lo[1],hi[1]),zlim=(lo[2],hi[2]),title=f'{t[i]:.2f} s')
    ax.set_box_aspect(hi-lo);ax.view_init(18,-60);ax.set_axis_off()
fig.suptitle(args.run.parent.name+' | saved surface snapshots')
out=args.run/'plots';out.mkdir(exist_ok=True)
fig.savefig(out/'surface_sequence.png',dpi=160);plt.close(fig)
print('Saved surfaces:',out)
