"""Diagnose the saved first-nonfinite state without reintegrating the model."""
import os,json,pickle,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
os.environ.setdefault('NUMBA_CACHE_DIR',str(ROOT.parent/'.cache/numba-a'))
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from elastica._elastica_numba._rotations import _get_rotation_matrix
run=ROOT/'reproduction/runs/figure4e_rotated/stage-diagnostic-01';out=run/'diagnostics';out.mkdir(exist_ok=True)
with (run/'first_nonfinite_state.pickle').open('rb') as f:d=pickle.load(f)
event=d['event'];r=d['system_states'][195];meta=json.loads((run/'metadata.json').read_text());dt=meta['time_step']
rot=_get_rotation_matrix(1.0,.5*dt*r['omega_collection'])
rotation_bad=np.where(~np.isfinite(rot).all(axis=(0,1)))[0].tolist();director_bad=np.where(~np.isfinite(r['director_collection']).all(axis=(0,1)))[0].tolist();assert rotation_bad==director_bad
all_bad=[]
for i,state in d['system_states'].items():
 for k,v in state.items():
  if isinstance(v,np.ndarray) and np.issubdtype(v.dtype,np.number) and not np.isfinite(v).all():all_bad.append(dict(system=i,field=k))
rows=[];ext=[]
for v in d['recent_states']:
 s=v['states'][195];j=358;lam=float(s['sigma'][2,j]-s['rest_sigma'][2,j]+1)
 row=dict(step=v['step'],time_s=v['time'],max_velocity=float(abs(s['velocity_collection']).max()),max_omega=float(abs(s['omega_collection']).max()),max_alpha=float(abs(s['alpha_collection']).max()),max_internal_stress=float(abs(s['internal_stress']).max()),max_dilatation=float(abs(s['dilatation']).max()),tip_material_stretch=lam,tip_axial_internal_stress=float(s['internal_stress'][2,j]));rows.append(row)
 if lam>1+s['extension_strain_limit'][j] and s['fiber_activation'][j]==0:
  predicted=float(s['rest_area'][j]*s['maximum_active_stress'][j]*s['tension_passive_force_scale'][j]*np.polyval(s['passive_force_coefficients'][:,j],lam))
  ext.append(dict(step=v['step'],time_s=v['time'],material_stretch=lam,predicted_axial_internal_stress=predicted,recorded_axial_internal_stress=float(s['internal_stress'][2,j])))
coeff=r['passive_force_coefficients'][:,358];roots=np.roots(coeff);positive_roots=[float(x.real) for x in roots if abs(x.imag)<1e-7 and x.real>1.1]
result=dict(event=event,all_system_nonfinite_fields=all_bad,rotation_replay_bad_elements=rotation_bad,director_bad_elements=director_bad,maximum_finite_omega=float(abs(r['omega_collection']).max()),passive_polynomial_coefficients=coeff.tolist(),large_stretch_zero_crossings=positive_roots,recent_states=rows,passive_tension_reconstruction=ext,note='Negative passive tension and angular overflow are confirmed amplification/terminal mechanisms; the earlier trigger is not identified by this last-50-step buffer.')
(out/'stage_stop_analysis.json').write_text(json.dumps(result,indent=2))
t=np.array([x['time_s'] for x in rows]);x=(t-event['time'])*1e6
fig,axes=plt.subplots(1,3,figsize=(14,4.5),constrained_layout=True)
for key,label in [('max_omega','Angular velocity'),('max_internal_stress','Internal force resultant'),('max_dilatation','Geometric stretch')]:axes[0].plot(x,np.log10(np.maximum([v[key] for v in rows],1e-300)),label=label)
axes[0].set(xlabel='Time before observed NaN (microseconds)',ylabel='log10(max absolute value; respective source units)',title='Finite values diverge before NaN');axes[0].legend(fontsize=7);axes[0].grid(alpha=.2)
lam=np.linspace(1.025,3.2,400);axes[1].plot(lam,np.polyval(coeff,lam));axes[1].axhline(0,color='gray');axes[1].axvline(positive_roots[-1],color='red',ls='--',label=f'Zero at {positive_roots[-1]:.4f}');axes[1].set(xlabel='Material axial stretch',ylabel='Passive normalized polynomial',title='Source passive-tension extrapolation');axes[1].legend();axes[1].grid(alpha=.2)
axes[2].plot(x,[v['tip_material_stretch'] for v in rows]);axes[2].axhline(positive_roots[-1],color='red',ls='--');axes[2].set(xlabel='Time before observed NaN (microseconds)',ylabel='Material axial stretch at element 358',title='Distal material stretch (late divergence)',ylim=(-5,8));axes[2].grid(alpha=.2)
fig.savefig(out/'stage_stop_analysis.png',dpi=180);plt.close(fig)
print(json.dumps({k:result[k] for k in ['event','all_system_nonfinite_fields','rotation_replay_bad_elements','maximum_finite_omega','large_stretch_zero_crossings']},indent=2))
print('Last tensile-branch reconstructions:',ext[-3:])

