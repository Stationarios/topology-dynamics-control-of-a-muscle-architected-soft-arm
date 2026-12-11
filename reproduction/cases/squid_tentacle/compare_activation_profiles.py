"""Compare dose and spatial allocation using saved squid trajectories."""
import os,json,pickle
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
PROFILES=['proximal75','distal75','uniform75','favor_proximal','favor_distal']
names=['baseline-01','weak-proximal-01','weak-distal-01']+['activation-'+s+'-01' for s in PROFILES]
labels=['Normal 100%','Proximal 50%','Distal 50%','Proximal 75%','Distal 75%','Uniform 75%','Favor proximal','Favor distal']
out=ROOT/'reproduction/reports/squid_activation_profiles';out.mkdir(exist_ok=True)
metrics=[];curves={}
for name,label in zip(names,labels):
 run=ROOT/'reproduction/runs/squid_tentacle'/name;m=json.loads((run/'metadata.json').read_text());assert m['status']=='completed',name
 with (run/'observations.pickle').open('rb') as f:d=pickle.load(f)
 h=d['histories'][0];t=np.asarray(h['time']);pos=np.asarray(h['position']);vel=np.asarray(h['velocity']);length=pos[:,1,-1]+d['club_length'];v=vel[:,1,-1]*.001
 record=dict(run=name,label=label,initial_length_mm=float(length[0]),peak_extension_mm=float(length.max()-length[0]),peak_length_mm=float(length.max()),peak_length_time_ms=float(t[length.argmax()]*1000),peak_velocity_m_s=float(v.max()),peak_velocity_time_ms=float(t[v.argmax()]*1000),final_length_mm=float(length[-1]),minimum_velocity_m_s=float(v.min()),total_seconds=m['total_seconds'])
 power=None;pt=None
 for i,r in enumerate(d['pressure_histories']):
  rt=np.asarray(r['time']);force=-np.asarray(r['external_forces']);vh=d['histories'][i];vt=np.asarray(vh['time']);vv=np.asarray(vh['velocity'])
  assert force.shape[1:]==vv.shape[1:]
  vi=np.empty_like(force)
  for a in range(3):
   for j in range(vv.shape[2]):vi[:,a,j]=np.interp(rt,vt,vv[:,a,j])
  pr=np.sum(force*vi,axis=(1,2))
  if power is None:pt=rt;power=pr
  else:assert np.allclose(pt,rt);power+=pr
 q=int(np.argmin(abs(pt-t[v.argmax()])));record['pressure_work_to_own_velocity_peak_mJ']=float(np.trapz(power[:q+1],pt[:q+1])*1e-6)
 common=pt<=0.042;record['pressure_work_to_42ms_mJ']=float(np.trapz(power[common],pt[common])*1e-6);record['last_pressure_sample_before_42ms_ms']=float(pt[common][-1]*1000)
 metrics.append(record);curves[name]=(t*1000,length,v,pt*1000,power*1e-6)
 np.savetxt(out/(name+'_curves.csv'),np.column_stack([t*1000,length,v]),delimiter=',',header='time_ms,length_mm,velocity_m_s')
 del d
baseline=metrics[0];uniform=next(r for r in metrics if r['run']=='activation-uniform75-01')
for r in metrics:
 control=uniform if r['run'] in ['activation-favor_proximal-01','activation-favor_distal-01','activation-uniform75-01'] else baseline
 r['reference_run']=control['run']
 for key in ['peak_extension_mm','peak_velocity_m_s']:r[key+'_change_pct']=100*(r[key]/control[key]-1)
(out/'metrics.json').write_text(json.dumps(metrics,indent=2))
fig,ax=plt.subplots(2,3,figsize=(14,8),constrained_layout=True)
groups=[['baseline-01','weak-proximal-01','weak-distal-01','activation-proximal75-01','activation-distal75-01'],['activation-uniform75-01','activation-favor_proximal-01','activation-favor_distal-01']]
for row,group in enumerate(groups):
 for name in group:
  t,l,v,pt,power=curves[name];label=labels[names.index(name)]
  ax[row,0].plot(t,l,label=label);ax[row,1].plot(t,v,label=label);ax[row,2].plot(pt,power,label=label)
 for col,(title,unit) in enumerate([('Total length','mm'),('Extension velocity','m/s'),('Pressure-force power','mW')]):
  ax[row,col].set(title=title,xlabel='Time (ms)',ylabel=unit);ax[row,col].grid(alpha=.2);ax[row,col].legend(fontsize=7)
fig.savefig(out/'comparison.png',dpi=170);plt.close(fig)
text=['# Squid activation dose and spatial allocation','','Five new 80 ms runs retain the original 1.8 g club, source mechanics and numerical update. No angular or connection correction is applied. Proximal/distal blocks contain 19 rings each.','','## Design','','The dose runs set one end block to 75% and all other rings to 100%. They are compared with the existing normal and 50% groups. The allocation runs use a 75% background, with equal-sized end blocks at 100%/50% or 50%/100%; the uniform 75% group has the same sum of activation amplitudes (72 across 96 rings). Equal activation sum does not imply equal muscle work.','','## Results','','| Group | Peak extension (mm) | Peak velocity (m/s) | Length peak (ms) | Pressure work to own velocity peak (mJ) |','|---|---:|---:|---:|---:|']
for r in metrics:text.append(f"| {r['label']} | {r['peak_extension_mm']:.4f} | {r['peak_velocity_m_s']:.4f} | {r['peak_length_time_ms']:.3f} | {r['pressure_work_to_own_velocity_peak_mJ']:.4f} |")
text+=['','![Comparison](squid_activation_profiles/comparison.png)','','Pressure-force work uses the applied-force sign, interpolated node velocities, and trapezoidal integration of saved samples. It covers the first saved pressure frame through the nearest saved pressure frame to each run鈥檚 own velocity peak. A common <=42 ms sampled-window integral is also in metrics.json. These are pressure-force contributions, not total active-muscle or metabolic energy.','', '[Metrics](squid_activation_profiles/metrics.json). CSV files store time, length and velocity for each group.']
(ROOT/'reproduction/reports/squid_activation_profiles.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
print(json.dumps(metrics,indent=2),flush=True)
