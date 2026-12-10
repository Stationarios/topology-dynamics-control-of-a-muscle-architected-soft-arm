"""Compare transport-only curvature and geometry for local activation deficits."""
import os,json,pickle
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=ROOT/'reproduction/reports/figure3a_local_weakness';out.mkdir(exist_ok=True)
items=[('baseline-01/transport','Baseline',1.),('wave-weak50-01','Band scale 0.5',.5),('wave-dropout-01','Band scale 0',0.)];data=[];metrics=[]
for path,label,scale in items:
 run=ROOT/'reproduction/runs/figure3a'/path;m=json.loads((run/'metadata.json').read_text());assert m['status'] in ['completed','invalid']
 with (run/'observations.pickle').open('rb') as f:h=pickle.load(f)['histories'][0]
 t=np.asarray(h['time']);p=np.asarray(h['position']);k=np.asarray(h['kappa']);keep=t>=3.;t,p,k=t[keep],p[keep],k[keep]
 valid=np.isfinite(p).all(axis=(1,2)) & np.isfinite(k).all(axis=(1,2));t,p,k=t[valid],p[valid],k[valid]
 label=label if m['status']=='completed' else label+' (partial)'
 bend=np.linalg.norm(k[:,:2],axis=1);s=(np.arange(bend.shape[1])+1)/(bend.shape[1]+1);interior=(s>=.05)&(s<=.95);weights=bend[:,interior]**2
 centroid=(weights*s[interior]).sum(axis=1)/np.maximum(weights.sum(axis=1),1e-20);peak=s[interior][bend[:,interior].argmax(axis=1)]
 band=(s>=.35)&(s<.55)
 data.append(dict(t=t,p=p,bend=bend,s=s,centroid=centroid,peak=peak,label=label,status=m['status'],stop_time=m['reached_time']))
 metrics.append(dict(run=path,scale=scale,status=m['status'],stop_time_s=m['reached_time'],last_time_s=float(t[-1]),maximum_bending_curvature_per_mm=float(bend.max()),maximum_band_curvature_per_mm=float(bend[:,band].max()),last_sample_band_mean_curvature_per_mm=float(bend[-1,band].mean()),final_band_mean_curvature_per_mm=float(bend[-1,band].mean()) if m['status']=='completed' else None,final_interior_mean_curvature_per_mm=float(bend[-1,interior].mean()) if m['status']=='completed' else None,last_sample_curvature_centroid=float(centroid[-1]),final_curvature_centroid=float(centroid[-1]) if m['status']=='completed' else None,runtime_seconds=m['total_seconds']))
 np.savetxt(out/f"scale-{scale:g}_curvature.csv",np.column_stack([t,centroid,peak,bend.max(axis=1),bend[:,band].max(axis=1)]),delimiter=',',header='absolute_time_s,interior_squared_curvature_centroid,interior_peak_location,max_bending_curvature_per_mm,max_band_curvature_per_mm')
fig,axes=plt.subplots(2,3,figsize=(15,8),constrained_layout=True);vmax=max(a['bend'].max() for a in data)
for j,a in enumerate(data):
 mesh=axes[0,j].pcolormesh(a['s'],a['t'],a['bend'],shading='auto',vmin=0,vmax=vmax);axes[0,j].axvline(.35,color='white',ls=':');axes[0,j].axvline(.55,color='white',ls=':');axes[0,j].set(title=a['label'],xlabel='Initial material coordinate s/L',ylabel='Absolute time (s)')
 for i in np.unique(np.linspace(0,len(a['t'])-1,5).astype(int)):axes[1,j].plot(a['p'][i,1],a['p'][i,0],label=f"{a['t'][i]:.2f} s")
 axes[0,j].set_ylim(3,5)
 if a['status']!='completed':
  axes[0,j].axhspan(a['stop_time'],5,color='gray',alpha=.2);axes[0,j].axhline(a['stop_time'],color='red',ls='--');axes[0,j].text(.05,4.8,f"Stopped {a['stop_time']:.4f} s",color='red',fontsize=8)
 axes[1,j].set(xlabel='y (mm)',ylabel='x (mm)',aspect='equal');axes[1,j].legend(fontsize=7);axes[1,j].grid(alpha=.2)
fig.colorbar(mesh,ax=list(axes[0]),label='Bending-curvature magnitude (1/mm)');fig.savefig(out/'transport_comparison.png',dpi=170);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4.5),constrained_layout=True)
for a in data:ax.plot(a['t'],a['centroid'],label=a['label'])
ax.set(xlabel='Absolute time (s)',ylabel='Squared-curvature centroid s/L',title='Interior curvature location (s/L=0.05..0.95)');ax.axhspan(.35,.55,color='gray',alpha=.1);ax.grid(alpha=.2);ax.legend();fig.savefig(out/'curvature_centroid.png',dpi=180);plt.close(fig)
(out/'metrics.json').write_text(json.dumps(dict(cases=metrics,metric_scope='Curvature magnitude and interior centroid; automatic output does not classify packet transmission or validate bend velocity.'),indent=2))
with (ROOT/'reproduction/reports/figure3a_local_weakness.md').open('a',encoding='utf-8') as f:
 f.write('\n\n## Completed comparison\n\n![Transport comparison](figure3a_local_weakness/transport_comparison.png)\n\n![Curvature location](figure3a_local_weakness/curvature_centroid.png)\n\n')
 for v in metrics:f.write(f"- Scale {v['scale']:g}, status {v['status']}: last valid sampled time {v['last_time_s']:.5f} s; maximum band curvature {v['maximum_band_curvature_per_mm']:.5f} per mm; runtime {v['runtime_seconds']/3600:.2f} h.\n")
print('Saved transport comparison:',out)
