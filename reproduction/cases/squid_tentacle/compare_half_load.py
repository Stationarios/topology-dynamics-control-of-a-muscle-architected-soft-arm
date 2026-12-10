"""Compare activation-location sensitivity at two club loads."""
import os,json,pickle
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=ROOT/'reproduction/reports/squid_half_load';out.mkdir(exist_ok=True)
groups={1.8:['baseline-01','weak-proximal-01','weak-distal-01'],.9:['half-load-normal-01','half-load-proximal-01','half-load-distal-01']}
metrics=[];fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
for row,(mass,names) in enumerate(groups.items()):
 local=[]
 for region,color,name in zip(['normal','proximal','distal'],['#2879b9','#e88525','#329441'],names):
  p=ROOT/'reproduction/runs/squid_tentacle'/name;m=json.loads((p/'metadata.json').read_text());assert m['status']=='completed'
  with (p/'observations.pickle').open('rb') as f:d=pickle.load(f)
  h=d['histories'][0];t=np.asarray(h['time'])*1000;length=np.asarray(h['position'])[:,1,-1]+d['club_length'];velocity=np.asarray(h['velocity'])[:,1,-1]*.001
  axes[row,0].plot(t,length,color=color,label=region);axes[row,1].plot(t,velocity,color=color,label=region)
  v=dict(run=name,club_mass_g=mass,region=region,initial_length_mm=float(length[0]),peak_length_mm=float(length.max()),peak_extension_mm=float(length.max()-length[0]),peak_velocity_m_s=float(velocity.max()),length_peak_time_ms=float(t[length.argmax()]),velocity_peak_time_ms=float(t[velocity.argmax()]),runtime_seconds=m['total_seconds']);local.append(v)
  np.savetxt(out/f'{name}.csv',np.column_stack([t,length,velocity]),delimiter=',',header='time_ms,length_mm,velocity_m_s')
 for v in local:
  v['extension_penalty_pct']=100*(1-v['peak_extension_mm']/local[0]['peak_extension_mm']);v['velocity_penalty_pct']=100*(1-v['peak_velocity_m_s']/local[0]['peak_velocity_m_s'])
 metrics.extend(local)
 axes[row,0].set(title=f'Club load {mass:g} g',xlabel='Time (ms)',ylabel='Total length (mm)');axes[row,1].set(title=f'Club load {mass:g} g',xlabel='Time (ms)',ylabel='Extension velocity (m/s)')
for ax in axes.flat:ax.grid(alpha=.2);ax.legend()
fig.savefig(out/'load_comparison.png',dpi=180);fig.savefig(out/'load_comparison.svg');plt.close(fig)
gaps=[]
for mass in groups:
 rr=[v for v in metrics if v['club_mass_g']==mass];gaps.append(dict(club_mass_g=mass,extension_sensitivity_gap_pp=rr[1]['extension_penalty_pct']-rr[2]['extension_penalty_pct'],velocity_sensitivity_gap_pp=rr[1]['velocity_penalty_pct']-rr[2]['velocity_penalty_pct']))
(out/'metrics.json').write_text(json.dumps(dict(cases=metrics,sensitivity_gaps=gaps,definition='Each deficit is normalized to the normal-activation control at its own load.'),indent=2))
with (ROOT/'reproduction/reports/squid_half_load.md').open('a',encoding='utf-8') as f:
 f.write('\n\n## Completed load comparison\n\n![Two-load response curves](squid_half_load/load_comparison.png)\n\n')
 for v in metrics:f.write(f"- Load {v['club_mass_g']} g, {v['region']}: extension {v['peak_extension_mm']:.3f} mm; velocity {v['peak_velocity_m_s']:.4f} m/s; penalties {v['extension_penalty_pct']:.2f}% extension and {v['velocity_penalty_pct']:.2f}% velocity.\n")
 for g in gaps:f.write(f"\nLoad {g['club_mass_g']} g: proximal-minus-distal penalty gap {g['extension_sensitivity_gap_pp']:.3f} percentage points for extension and {g['velocity_sensitivity_gap_pp']:.3f} for velocity.\n")
print('Saved two-load comparison:',out)
