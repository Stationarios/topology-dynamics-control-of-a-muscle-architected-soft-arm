"""Compare saved late-stage helical-rod trajectories without rerunning dynamics."""
import os,pickle,json
from pathlib import Path
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[3]
out=root/'reproduction/reports/rotated_comparison';out.mkdir(exist_ok=True)
fig,axes=plt.subplots(2,4,figsize=(17,8),constrained_layout=True)
records=[]
for label in ['baseline-01','half-step-01']:
 with (root/'reproduction/runs/figure4e_rotated'/label/'observations.pickle').open('rb') as f:d=pickle.load(f)
 h=d['histories'];t=np.asarray(h[195]['time']);ids=np.where(t>=3.85)[0]
 for row,idx in enumerate([195,196]):
  r=h[idx];metrics=[]
  for key in ['kappa','dilatation','velocity','external_forces']:
   a=np.asarray([r[key][i] for i in ids]);v=a.max(axis=1) if key=='dilatation' else np.linalg.norm(a,axis=1).max(axis=1);metrics.append(v)
  for col,(v,title) in enumerate(zip(metrics,['Maximum curvature (1/mm)','Maximum stretch','Maximum speed (mm/s)','Maximum external force (source units)'])):
   axes[row,col].plot(t[ids],v,'o-',ms=3,label=label);axes[row,col].set(title=f'Helix {idx}: {title}',xlabel='Time (s)');axes[row,col].grid(alpha=.2)
  for i in ids:
   k=np.linalg.norm(r['kappa'][i],axis=0);j=int(k.argmax());node=j+1;p=r['position'][i][:,node];gaps=[]
   for oi,obj in enumerate(h[197:],197):
    c=obj['position'][i];a,b=c[:,0],c[:,-1];axis=b-a;length=np.linalg.norm(axis);axis/=length;rel=p-(a+b)/2;axial=rel@axis;rad=np.linalg.norm(rel-axial*axis);q=np.array([rad-float(obj['radius'][i][0]),abs(axial)-length/2]);sdf=np.linalg.norm(np.maximum(q,0))+min(q.max(),0)
    gaps.append({'object':oi,'node_surface_distance_mm':float(sdf),'node_distance_minus_local_radius_mm':float(sdf-r['radius'][i][min(j+1,len(r['radius'][i])-1)])})
   records.append(dict(run=label,rod=idx,time=float(t[i]),curvature_peak=float(k[j]),curvature_index=j,stretch_peak=float(np.max(r['dilatation'][i])),external_force_peak=float(np.linalg.norm(r['external_forces'][i],axis=0).max()),gaps=gaps))
 del d,h
axes[0,0].legend();fig.savefig(out/'late_stage_comparison.png',dpi=170);plt.close(fig)
(out/'late_stage_measurements.json').write_text(json.dumps(records,indent=2))
for label in ['baseline-01','half-step-01']:
 for idx in [195,196]:
  rr=[v for v in records if v['run']==label and v['rod']==idx];print(label,idx,[(round(v['time'],4),round(v['curvature_peak'],3),v['curvature_index'],round(v['stretch_peak'],3)) for v in rr[-5:]])
