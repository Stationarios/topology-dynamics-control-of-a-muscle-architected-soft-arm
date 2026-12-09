"""Audit saved rod-cylinder segment geometry using the source distance kernel."""
import os,sys,json,pickle
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
os.environ.setdefault('NUMBA_CACHE_DIR',str(ROOT/'.cache/numba-a'))
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))
import numpy as np
from Connections.contact_with_rigid_body import _find_min_dist
closest=_find_min_dist.py_func
out=ROOT/'reproduction/reports/rotated_comparison';records=[];summaries=[]
for run in ['baseline-01','half-step-01']:
 with (ROOT/'reproduction/runs/figure4e_rotated'/run/'observations.pickle').open('rb') as f:data=pickle.load(f)
 h=data['histories'];times=np.asarray(h[195]['time']);frames=np.where(times>=3.85)[0]
 for frame in frames:
  for ri in [195,196]:
   rod=h[ri];p=rod['position'][frame];edges=rod['lengths'][frame]*rod['tangents'][frame];radii=rod['radius'][frame];v=rod['velocity'][frame]
   for oi in range(197,len(h)):
    obj=h[oi];cp=obj['position'][frame];start=cp[:,0];edge=cp[:,-1]-start;radius=float(obj['radius'][frame][0]);vc=obj['com_velocity'][frame]
    for j in range(edges.shape[1]):
     values={}
     for mode,x in [('source_midpoint',(p[:,j]+p[:,j+1])/2),('node_segment',p[:,j])]:
      delta,_=closest(x,edges[:,j],start,edge);distance=float(np.linalg.norm(delta));gamma=float(radii[j]+radius-distance)
      damping=float(np.dot((v[:,j]+v[:,j+1])/2-vc,delta/distance)) if distance else None
      values[mode]={'distance_mm':distance,'overlap_mm':gamma,'spring_plus_damping':100*gamma+damping if damping is not None else None,'damping':damping}
     if max(z['overlap_mm'] for z in values.values())>0 or (ri==195 and j in [309,310,311,312,313,357,358]):
      records.append(dict(run=run,time=float(times[frame]),rod=ri,element=j,object=oi,**values))
 rr=[r for r in records if r['run']==run];contact=[r for r in rr if r['source_midpoint']['overlap_mm']>0]
 summaries.append(dict(run=run,frames=len(frames),audited_rods=[195,196],source_contact_pairs=len(contact),contact_classification_disagreements=sum((r['source_midpoint']['overlap_mm']>0)!=(r['node_segment']['overlap_mm']>0) for r in rr),minimum_source_distance_mm=min(r['source_midpoint']['distance_mm'] for r in rr),maximum_overlap_difference_mm=max(abs(r['source_midpoint']['overlap_mm']-r['node_segment']['overlap_mm']) for r in rr),negative_spring_plus_damping_count=sum(r['source_midpoint']['spring_plus_damping']<0 for r in contact)))
 del data,h
(out/'contact_geometry_audit.json').write_text(json.dumps({'summary':summaries,'records':records},indent=2))
print(json.dumps(summaries,indent=2))
