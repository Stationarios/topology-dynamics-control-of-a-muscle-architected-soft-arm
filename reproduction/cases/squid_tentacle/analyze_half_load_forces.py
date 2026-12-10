"""Audit translational force/impulse balances in saved half-load ledgers."""
import os,pickle,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=ROOT/'reproduction/reports/squid_half_load';summary=[];series={}
for region in ['normal','proximal','distal']:
 run=ROOT/'reproduction/runs/squid_tentacle'/f'half-load-{region}-01';meta=json.loads((run/'metadata.json').read_text());dt=meta['time_step'];records=[]
 with (run/'force_ledger.pickle-stream').open('rb') as f:
  while True:
   try:records.append(pickle.load(f))
   except EOFError:break
 final=sorted((run/'checkpoints').glob('checkpoint-*.pickle'))[-1]
 with final.open('rb') as f:cp=pickle.load(f)
 states=cp['system_states'][96:109];mass=np.stack([r['mass'] for r in states]);assert mass.shape==(13,97)
 t=np.array([r['time_mid'] for r in records]);vi=np.stack([r['velocity'] for r in records]);vf=np.stack([r['final_velocity'] for r in records]);before=np.stack([r['velocity_before_constraints'] for r in records]);internal=np.stack([r['internal_forces'] for r in records]);connection=np.stack([r['feature_force_increments']['MemoryBlockConnections.__call__'] for r in records]);pressure=np.stack([r['feature_force_increments']['Forcing.__call__'] for r in records]);impulse=np.stack([r['constraint_nodal_impulse'] for r in records]);equiv=impulse/dt
 measured=mass[None,:,None,:]*(vf-vi)/dt;net=internal+connection+pressure+equiv
 residual=float(np.max(np.abs(measured-net)));scale=float(np.max(np.abs(net)));assert residual<1e-4+1e-8*scale,(region,residual,scale)
 assert np.allclose(impulse,mass[None,:,None,:]*(vf-before),atol=1e-10)
 # Axial terms at the 13 club-bearing distal nodes; force in mN.
 forces={key:a[:,:,1,-1].sum(axis=1)/1000 for key,a in [('internal',internal),('connections',connection),('pressure',pressure),('rate_constraints_equivalent',equiv),('net',net)]}
 momentum=(mass[None,:,-1]*vi[:,:,1,-1]).sum(axis=1);tip_velocity=momentum/mass[:,-1].sum()/1000
 # Integrate 30..41 ms using the available ~1 ms samples; report closure error.
 ids=np.where((t>=.030)&(t<=.0411))[0];start,end=ids[0],ids[-1]
 integrated={k:float(np.trapz(v[ids],t[ids])) for k,v in forces.items()} # mN*s = mN s
 actual=float((momentum[end]-momentum[start])*1e-3)
 maxpoint=np.argmin(abs(t-.041))
 rec=dict(region=region,frames=len(records),first_time_s=float(t[0]),last_time_s=float(t[-1]),single_step_max_force_residual_source_units=residual,single_step_relative_to_max_net=residual/max(scale,1e-30),tip_nodal_mass_g=float(mass[:,-1].sum()),integration_start_s=float(t[start]),integration_end_s=float(t[end]),integrated_force_mN_s=integrated,measured_momentum_change_mN_s=actual,coarse_integration_residual_mN_s=actual-integrated['net'],forces_near_41ms_mN={k:float(v[maxpoint]) for k,v in forces.items()},mass_weighted_tip_velocity_near_41ms_m_s=float(tip_velocity[maxpoint]))
 summary.append(rec);series[region]=dict(t=t,forces=forces,tip_velocity=tip_velocity)
report=dict(definition='13 distal longitudinal nodes; pressure and connection actual feature increments; rate constraints converted from exact per-step impulse for balance only.',regions=summary)
(out/'force_balance_metrics.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
fig,axes=plt.subplots(2,3,figsize=(14,8),constrained_layout=True)
for col,(region,a) in enumerate(series.items()):
 for key,color in [('pressure','#2879b9'),('internal','#e88525'),('connections','#329441'),('rate_constraints_equivalent','#9865b0')]:axes[0,col].plot(a['t']*1000,a['forces'][key],label=key,color=color)
 axes[0,col].plot(a['t']*1000,a['forces']['net'],color='black',label='net',lw=1.5);axes[0,col].set(title=region,ylabel='Distal-node axial force (mN)',xlabel='Time (ms)');axes[0,col].grid(alpha=.2)
 axes[1,col].plot(a['t']*1000,a['tip_velocity']);axes[1,col].set(title='Mass-weighted distal velocity',ylabel='Velocity (m/s)',xlabel='Time (ms)');axes[1,col].grid(alpha=.2)
axes[0,0].legend(fontsize=7)
fig.savefig(out/'force_balance.png',dpi=170);plt.close(fig)
