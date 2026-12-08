"""Plot the two-stage bend-propagation baseline."""
import argparse
import os
from pathlib import Path
import pickle
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--run',type=Path,required=True)
args = parser.parse_args()
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
stages=[]
for stage in ['inject','transport']:
    with (args.run/stage/'observations.pickle').open('rb') as f:
        h = pickle.load(f)['histories'][0]
        if stage == 'transport':
            h = {key: value[1:] for key,value in h.items()}
        stages.append(h)
t=np.concatenate([np.asarray(h['time']) for h in stages])
p=np.concatenate([np.asarray(h['position']) for h in stages])
k=np.concatenate([np.asarray(h['kappa']) for h in stages])
keep=np.r_[True,np.diff(t)>0];t,p,k=t[keep],p[keep],k[keep]
out=args.run/'plots';out.mkdir(exist_ok=True)
fig,axes=plt.subplots(1,2,figsize=(12,5),constrained_layout=True)
for h,label in zip(stages,['Inject','Transport']):
    times=np.asarray(h['time']);pos=np.asarray(h['position'])
    for i in np.unique(np.linspace(0,len(times)-1,5).astype(int)):
        axes[0 if label=='Inject' else 1].plot(pos[i,1],pos[i,0],label=f'{times[i]:.2f} s')
for ax,label in zip(axes,['Bend injection','Activation-pulse transport']):
    ax.set(xlabel='y (mm)',ylabel='x (mm)',aspect='equal',title=label);ax.legend();ax.grid(alpha=.2)
fig.savefig(out/'bend_sequence.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(9,5),constrained_layout=True)
curvature=np.linalg.norm(k[:,:2,:],axis=1)
mesh=ax.pcolormesh(np.linspace(0,1,curvature.shape[1]),t,curvature,shading='auto')
ax.set(xlabel='Normalized material coordinate',ylabel='Absolute time (s)',title='Bending-curvature magnitude')
fig.colorbar(mesh,ax=ax,label='Curvature (1/mm)')
fig.savefig(out/'curvature_map.png',dpi=180);plt.close(fig)
print('Saved figure3b plots:',out)


