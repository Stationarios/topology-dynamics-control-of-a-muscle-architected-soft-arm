"""Compare local transverse activation deficits against the existing baseline."""
import os,json,pickle
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
runs=ROOT/'reproduction/runs/squid_tentacle'
out=ROOT/'reproduction/reports/squid_local_weakness';out.mkdir(exist_ok=True)
fig,axes=plt.subplots(1,2,figsize=(12,4.5),constrained_layout=True);metrics=[]
for name,label in [('baseline-01','Baseline'),('weak-proximal-01','Proximal 19 rings x 0.5'),('weak-distal-01','Distal 19 rings x 0.5')]:
 path=runs/name;m=json.loads((path/'metadata.json').read_text());assert m['status']=='completed',name
 with (path/'observations.pickle').open('rb') as f:d=pickle.load(f)
 h=d['histories'][0];t=np.asarray(h['time'])*1000;length=np.asarray(h['position'])[:,1,-1]+d['club_length'];velocity=np.asarray(h['velocity'])[:,1,-1]*.001
 axes[0].plot(t,length,label=label);axes[1].plot(t,velocity,label=label)
 metrics.append(dict(run=name,label=label,initial_length_mm=float(length[0]),peak_extension_mm=float(length.max()-length[0]),peak_length_mm=float(length.max()),peak_length_time_ms=float(t[length.argmax()]),peak_velocity_m_s=float(velocity.max()),peak_velocity_time_ms=float(t[velocity.argmax()]),final_length_mm=float(length[-1]),minimum_velocity_m_s=float(velocity.min()),total_seconds=m['total_seconds']))
 for quantity,values in [('length_mm',length),('velocity_m_s',velocity)]:np.savetxt(out/f'{name}_{quantity}.csv',np.column_stack([t,values]),delimiter=',',header='time_ms,'+quantity)
for ax,title,ylabel in zip(axes,['Tentacle extension','Extension velocity'],['Length (mm)','Velocity (m/s)']):
 ax.set(xlabel='Time (ms)',ylabel=ylabel,title=title);ax.grid(alpha=.2);ax.legend(fontsize=8)
fig.savefig(out/'comparison.png',dpi=180);fig.savefig(out/'comparison.svg');plt.close(fig)
base=metrics[0]
for v in metrics:
 v['peak_extension_change_pct']=100*(v['peak_extension_mm']/base['peak_extension_mm']-1)
for v in metrics[1:]:
 v['peak_length_change_pct']=100*(v['peak_length_mm']/base['peak_length_mm']-1)
 v['peak_velocity_change_pct']=100*(v['peak_velocity_m_s']/base['peak_velocity_m_s']-1)
(out/'metrics.json').write_text(json.dumps(metrics,indent=2))
with (ROOT/'reproduction/reports/squid_local_weakness.md').open('a',encoding='utf-8') as f:
 f.write('\n\n## Completed comparison\n\n![Length and velocity](squid_local_weakness/comparison.png)\n\n')
 for v in metrics:f.write(f"- {v['label']}: peak length {v['peak_length_mm']:.3f} mm; peak velocity {v['peak_velocity_m_s']:.4f} m/s; runtime {v['total_seconds']/60:.2f} min.\n")
 f.write('\nMetrics and sampled curves are stored with the comparison figure.\n')
print('Saved local weakness comparison:',out)
