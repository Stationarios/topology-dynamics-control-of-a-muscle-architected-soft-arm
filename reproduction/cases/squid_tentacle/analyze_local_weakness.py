"""Decompose saved squid responses into local extension and pressure contributions."""
import os,json,pickle
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=ROOT/'reproduction/reports/squid_local_weakness';out.mkdir(exist_ok=True)
names=['baseline-01','weak-proximal-01','weak-distal-01'];labels=['Baseline','Proximal weakness','Distal weakness'];data=[]
for name in names:
 with (ROOT/'reproduction/runs/squid_tentacle'/name/'observations.pickle').open('rb') as f:d=pickle.load(f)
 h=d['histories'];p=np.asarray(h[0]['position']);vel=np.asarray(h[0]['velocity']);t=np.asarray(h[0]['time']);dy=np.diff(p[:,1],axis=1);dv=np.diff(vel[:,1],axis=1)
 circ=np.stack([np.asarray(r['lengths']).sum(axis=1) for r in h[13:109]],axis=1)
 ph=d['pressure_histories'];pt=np.asarray(ph[0]['time']);pressure=np.stack([np.asarray(r['pressure_mag']) for r in ph]);area=np.stack([np.asarray(r['cross_sectional_area']) for r in ph]);traction=(pressure*area).sum(axis=0)
 # The pressure recorder stores difference(+p*A*t); actual applied force is its negative.
 power=np.zeros(len(pt));element_power=np.zeros((len(pt),96))
 for i,r in enumerate(ph):
  f=-np.asarray(r['external_forces']);v=np.asarray(h[i]['velocity']);vt=np.empty_like(f)
  for a in range(3):
   for j in range(v.shape[2]):vt[:,a,j]=np.interp(pt,t,v[:,a,j])
  power+=np.sum(f*vt,axis=(1,2))
  traction_vector=np.cumsum(-f,axis=2)[:,:,:-1]
  element_power+=np.sum(traction_vector*np.diff(vt,axis=2),axis=1)
 assert np.allclose(power,element_power.sum(axis=1),rtol=1e-10,atol=1e-5)
 data.append(dict(element_power=element_power,t=t,p=p,vel=vel,dy=dy,dv=dv,circ=circ,pt=pt,traction=traction,pressure=(pressure*area).sum(axis=0)/area.sum(axis=0),power=power))
 del d
b=data[0];kp=int(np.argmax(b['p'][:,1,-1]));kv=int(np.argmax(b['vel'][:,1,-1]));zones=[slice(0,19),slice(19,77),slice(77,96)];report=dict(length_time_s=float(b['t'][kp]),velocity_time_s=float(b['t'][kv]),cases=[])
for n,a in zip(names,data):
 assert np.allclose(a['t'],b['t'])
 loss=b['dy'][kp]-a['dy'][kp];vloss=b['dv'][kv]-a['dv'][kv]
 q=int(np.argmin(abs(a['pt']-b['t'][kv])));r=int(np.argmin(abs(a['pt']-b['t'][kp])))
 record=dict(run=n,extension_loss_by_zone_mm=[float(loss[s].sum()) for s in zones],total_extension_loss_mm=float(loss.sum()),tip_extension_loss_mm=float(b['p'][kp,1,-1]-a['p'][kp,1,-1]),velocity_loss_by_zone_m_s=[float(vloss[s].sum()*.001) for s in zones],traction_at_velocity_peak_by_zone_source_units=[float(a['traction'][q,s].mean()) for s in zones],pressure_at_velocity_peak_by_zone_Pa=[float(a['pressure'][q,s].mean()) for s in zones],ring_circumference_ratio_at_length_peak_by_zone=[float(np.mean(a['circ'][kp,s]/a['circ'][0,s])) for s in zones],pressure_work_by_zone_to_velocity_peak_mJ=[float(np.trapz(a['element_power'][:q+1,s].sum(axis=1),a['pt'][:q+1])*1e-6) for s in zones],pressure_work_to_velocity_peak_mJ=float(np.trapz(a['power'][:q+1],a['pt'][:q+1])*1e-6),max_arc_vs_axial_length_mm=float(np.max(np.sum(np.linalg.norm(np.diff(a['p'],axis=2),axis=1),axis=1)-a['dy'].sum(axis=1))))
 assert abs(record['total_extension_loss_mm']-record['tip_extension_loss_mm'])<1e-8
 report['cases'].append(record)
baseline=report['cases'][0]
report['derived_summary']=[]
for a in report['cases'][1:]:
    i=0 if 'proximal' in a['run'] else 2
    report['derived_summary'].append(dict(run=a['run'],affected_zone_extension_loss_mm=a['extension_loss_by_zone_mm'][i],outside_zone_extension_loss_mm=a['total_extension_loss_mm']-a['extension_loss_by_zone_mm'][i],pressure_work_loss_mJ=baseline['pressure_work_to_velocity_peak_mJ']-a['pressure_work_to_velocity_peak_mJ'],pressure_work_loss_pct=100*(1-a['pressure_work_to_velocity_peak_mJ']/baseline['pressure_work_to_velocity_peak_mJ']),affected_zone_pressure_work_loss_mJ=baseline['pressure_work_by_zone_to_velocity_peak_mJ'][i]-a['pressure_work_by_zone_to_velocity_peak_mJ'][i]))
report['baseline_proximal_to_distal_equal_zone_work_ratio']=baseline['pressure_work_by_zone_to_velocity_peak_mJ'][0]/baseline['pressure_work_by_zone_to_velocity_peak_mJ'][2]
(out/'mechanics_metrics.json').write_text(json.dumps(report,indent=2))
import csv
with (out/'zone_decomposition.csv').open('w',newline='') as stream:
    writer=csv.writer(stream);writer.writerow(['run','zone','extension_loss_mm','velocity_loss_m_s','pressure_work_to_velocity_peak_mJ'])
    for a in report['cases']:
        for i,z in enumerate(['proximal_19','middle_58','distal_19']):writer.writerow([a['run'],z,a['extension_loss_by_zone_mm'][i],a['velocity_loss_by_zone_m_s'][i],a['pressure_work_by_zone_to_velocity_peak_mJ'][i]])
print(json.dumps(report,indent=2))
# Spatial patterns at identical baseline peak times.
s=(np.arange(96)+.5)/96
fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
for label,a in zip(labels,data):
 axes[0,0].plot(s,a['dy'][kp]/a['dy'][0]-1,label=label)
 axes[0,1].plot(s,a['traction'][np.argmin(abs(a['pt']-b['t'][kv]))]/1000,label=label)
 axes[1,0].plot(s,a['circ'][kp]/a['circ'][0],label=label)
 axes[1,1].plot(a['pt']*1000,a['power']*1e-6,label=label)
for ax in axes.flat:ax.grid(alpha=.2);ax.legend(fontsize=8)
for ax in [axes[0,0],axes[0,1],axes[1,0]]:
 ax.axvline(19/96,color='gray',ls=':',lw=1);ax.axvline(77/96,color='gray',ls=':',lw=1);ax.set_xlabel('Initial material coordinate s/L')
axes[0,0].set(title=f'Local axial strain at {b["t"][kp]*1000:.2f} ms',ylabel='Projected axial strain')
axes[0,1].set(title=f'Pressure-derived axial resultant at {b["t"][kv]*1000:.2f} ms',ylabel='Sum p*A across 13 rods (mN)')
axes[1,0].set(title='Transverse ring contraction at peak length',ylabel='Circumference / initial circumference')
axes[1,1].set(title='Pressure-force mechanical power',xlabel='Time (ms)',ylabel='Power (mW)')
fig.savefig(out/'mechanics_profiles.png',dpi=180);fig.savefig(out/'mechanics_profiles.svg');plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(11,4.5),constrained_layout=True)
x=np.arange(3)
for offset,label,rec in zip([-.18,.18],labels[1:],report['cases'][1:]):
 axes[0].bar(x+offset,rec['extension_loss_by_zone_mm'],width=.34,label=label)
 axes[1].bar(x+offset,rec['velocity_loss_by_zone_m_s'],width=.34,label=label)
for ax in axes:
 ax.set_xticks(x,['Proximal 19','Middle 58','Distal 19']);ax.axhline(0,color='gray',lw=1);ax.grid(axis='y',alpha=.2);ax.legend(fontsize=8)
axes[0].set(title='Where is peak extension lost?',ylabel='Baseline minus treatment (mm)')
axes[1].set(title='Where is peak tip velocity lost?',ylabel='Sum of local velocity differences (m/s)')
fig.savefig(out/'mechanics_decomposition.png',dpi=180);plt.close(fig)
