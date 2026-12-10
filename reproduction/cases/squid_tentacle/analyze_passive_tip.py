"""Check passive axial force at club-bearing nodes using saved geometry."""
from pathlib import Path
import pickle,json
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
out=ROOT/'reproduction/reports/squid_half_load';results=[]
for region in ['normal','proximal','distal']:
 run=ROOT/'reproduction/runs/squid_tentacle'/f'half-load-{region}-01'
 with sorted((run/'checkpoints').glob('checkpoint-*.pickle'))[-1].open('rb') as f:states=pickle.load(f)['system_states'][96:109]
 records=[]
 with (run/'force_ledger.pickle-stream').open('rb') as f:
  while True:
   try:records.append(pickle.load(f))
   except EOFError:break
 predictions=[];actual=[];times=[];strain=[]
 for v in records:
  force=0.;local_strain=[]
  for p,s in zip(v['position'],states):
   assert not np.any(s['fiber_activation']) and not np.any(s['dissipation_constant_for_forces'])
   edge=p[:,-1]-p[:,-2];length=np.linalg.norm(edge);lam=length/s['rest_lengths'][-1];eps=lam-1;local_strain.append(float(eps))
   if eps<=s['compression_strain_limit'][-1]:stress=s['E_compression'][-1]*(eps-s['compression_strain_limit'][-1])
   elif eps<=s['extension_strain_limit'][-1]:stress=0.
   else:stress=np.polyval(s['passive_force_coefficients'][:,-1],lam)*s['maximum_active_stress'][-1]*s['tension_passive_force_scale'][-1]
   force-=s['rest_area'][-1]*stress/lam*edge[1]/length
  times.append(v['time_mid']);predictions.append(force/1000);actual.append(sum(f[1,-1] for f in v['internal_forces'])/1000);strain.append(float(np.median(local_strain)))
 times=np.array(times);predictions=np.array(predictions);actual=np.array(actual);mask=(times>=.030)&(times<=.0411);j=np.argmin(abs(times-.034))
 results.append(dict(region=region,method='Passive axial reconstruction using geometric stretch and tangent-aligned director assumption; not exact material-frame replay',mean_abs_force_error_30_41ms_mN=float(np.mean(abs(predictions[mask]-actual[mask]))),maximum_abs_force_error_30_41ms_mN=float(np.max(abs(predictions[mask]-actual[mask]))),near34ms_time_s=float(times[j]),near34ms_median_terminal_strain=strain[j],near34ms_predicted_mN=float(predictions[j]),near34ms_recorded_mN=float(actual[j])))
(out/'passive_axial_check.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
