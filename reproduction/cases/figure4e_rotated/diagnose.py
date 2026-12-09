"""Locate late-stage curvature and stretch peaks in saved observations."""
import os,pickle,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--run',type=Path,default=ROOT/'reproduction/runs/figure4e_rotated/baseline-01')
RUN=parser.parse_args().run
with (RUN/'observations.pickle').open('rb') as f: data=pickle.load(f)
h=data['histories'];out=RUN/'diagnostics';out.mkdir(exist_ok=True)
time=np.asarray(h[195]['time']);tail=time>=3.5
fig,axes=plt.subplots(2,2,figsize=(12,7),constrained_layout=True)
records=[]
for row,idx in enumerate([195,196]):
    rod=h[idx];k=np.linalg.norm(np.asarray(rod['kappa']),axis=1)
    stretch=np.asarray(rod['dilatation']);pos=np.asarray(rod['position'])
    kc=int(np.argmax(k[-1]));sc=int(np.argmax(stretch[-1]));point=pos[-1,:,kc+1]
    for ax,values,label in [(axes[row,0],k,'Curvature magnitude (1/mm)'),(axes[row,1],stretch,'Stretch ratio')]:
        mesh=ax.pcolormesh(np.arange(values.shape[1]),time[tail],values[tail],shading='auto')
        ax.set(xlabel='Rod element / Voronoi index',ylabel='Time (s)',title=f'Rod {idx}: {label}')
        fig.colorbar(mesh,ax=ax)
    distances=[]
    for j,obj in enumerate(h[197:],197):
        if not obj.get('position'):continue
        c=np.asarray(obj['position'][-1]);a,b=c[:,0],c[:,-1];axis=b-a;length=np.linalg.norm(axis);axis/=length
        rel=point-(a+b)/2;axial=np.dot(rel,axis);radial=np.linalg.norm(rel-axial*axis)
        radius=float(np.asarray(obj['radius'][-1])[0]);q=np.array([radial-radius,abs(axial)-length/2])
        sdf=float(np.linalg.norm(np.maximum(q,0))+min(max(q),0))
        distances.append(dict(object_callback=j,point_to_cylinder_surface_mm=sdf,axial_fraction=float((axial+length/2)/length)))
    record=dict(rod=idx,time_s=float(time[-1]),curvature_index=kc,curvature_norm=float(k[-1,kc]),node_position_mm=point.tolist(),stretch_peak_index=sc,stretch_peak=float(stretch[-1,sc]),object_distances=distances)
    records.append(record)
fig.savefig(out/'local_heatmaps.png',dpi=170);plt.close(fig)
fig,axes=plt.subplots(1,3,figsize=(16,5),constrained_layout=True)
for ax,(a,b) in zip(axes,[(0,1),(0,2),(1,2)]):
    for idx in range(189,197):
        p=np.asarray(h[idx]['position'][-1]);ax.plot(p[a],p[b],color='#b5a5c5',lw=.6)
    for obj in h[197:]:
        if not obj.get('position'):continue
        p=np.asarray(obj['position'][-1]);ax.plot(p[a],p[b],color='#b27c27',lw=7,alpha=.45)
    for rec,color in zip(records,['#c52339','#1264b0']):
        p=np.asarray(h[rec['rod']]['position'][-1]);ax.plot(p[a],p[b],color=color,lw=1,label=f"Rod {rec['rod']}")
        q=rec['node_position_mm'];ax.scatter(q[a],q[b],color=color,s=45)
        ax.annotate(str(rec['curvature_index']),(q[a],q[b]),xytext=(6,7),textcoords='offset points')
    ax.set(xlabel='xyz'[a]+' (mm)',ylabel='xyz'[b]+' (mm)',aspect='equal');ax.grid(alpha=.2)
axes[-1].legend();fig.suptitle(f'Last sampled state: {time[-1]:.5f} s | markers: curvature peaks; gold: object axes')
fig.savefig(out/'peak_locations.png',dpi=170);plt.close(fig)
(out/'peak_locations.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print(json.dumps(records,indent=2))

