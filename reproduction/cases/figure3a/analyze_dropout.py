"""Audit saved ring dynamics at a zero-wave activation boundary."""
import os,pickle,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=ROOT/'reproduction/reports/figure3a_local_weakness';out.mkdir(exist_ok=True)
fig,axes=plt.subplots(1,3,figsize=(14,4.5),constrained_layout=True);rows=[]
for name,label in [('baseline-01/transport','Baseline'),('wave-weak50-01','Band scale 0.5'),('wave-dropout-01','Band scale 0 (partial)')]:
 with (ROOT/'reproduction/runs/figure3a'/name/'observations.pickle').open('rb') as f:data=pickle.load(f)
 h=data['histories'][107];t=np.asarray(h['time']);keep=(t>=3.)&(t<=3.79657);k=np.linalg.norm(np.asarray(h['kappa']),axis=1).max(axis=1);energy=np.asarray(h['rotational_energy']);axes[0].semilogy(t[keep],np.maximum(energy[keep],1e-15),label=label);axes[1].plot(t[keep],k[keep],label=label)
 i=np.argmin(abs(t-3.78183));ring_energy=np.array([r['rotational_energy'][i] for r in data['histories'][9:189]])
 axes[2].semilogy(np.arange(180),np.maximum(ring_energy,1e-15),label=label)
 p=np.asarray(h['position'][i]);p=p-p.mean(axis=1,keepdims=True);sv=np.linalg.svd(p,compute_uv=False)
 rows.append(dict(run=name,time_s=float(t[i]),ring98_rotational_energy_source_units=float(energy[i]),ring98_total_bending_energy_source_units=float(h['total_bending_energy'][i]),ring98_max_curvature_magnitude_per_mm=float(k[i]),ring98_min_dilatation=float(np.min(h['dilatation'][i])),ring98_max_dilatation=float(np.max(h['dilatation'][i])),ring98_planarity_ratio=float(sv[-1]/sv[0]),maximum_ring_rotational_energy_index=int(ring_energy.argmax())))
axes[0].set(title='Ring 98 rotational energy',xlabel='Absolute time (s)',ylabel='Energy (source units)');axes[1].set(title='Ring 98 curvature growth',xlabel='Absolute time (s)',ylabel='Maximum curvature magnitude (1/mm)');axes[2].set(title='All transverse rings at 3.78183 s',xlabel='Ring index',ylabel='Rotational energy (source units)');axes[2].axvspan(63,98,color='gray',alpha=.1);axes[2].axvline(98,color='red',ls=':')
for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=7)
fig.savefig(out/'dropout_ring_dynamics.png',dpi=180);plt.close(fig)
terminal=ROOT/'reproduction/runs/figure3a/wave-dropout-01/checkpoints/terminal-step-0079656/restart';neighbors=[]
for idx in [97,98,99]:
 with np.load(terminal/f'rod_{idx}.npz',allow_pickle=True) as state:
  c=state['passive_force_coefficients'][:,0];roots=np.roots(c)
  finite=lambda a:a[np.isfinite(a)]
  def limits(key):
   a=finite(state[key]);return [float(a.min()),float(a.max())] if len(a) else None
  neighbors.append(dict(ring=idx,nonfinite_fields={key:int((~np.isfinite(v)).sum()) for key,v in state.items() if np.issubdtype(v.dtype,np.number) and not np.isfinite(v).all()},finite_ranges={key:limits(key) for key in ['dilatation','omega_collection','internal_torques','internal_stress']},activation_range=limits('fiber_activation'),passive_polynomial_values={str(x):float(np.polyval(c,x)) for x in [1.5,2.,2.5,3.,4.]},passive_real_roots_above_one=[float(x.real) for x in roots if abs(x.imag)<1e-7 and x.real>1]))
result=dict(comparison_at_common_time=rows,dropout_vs_baseline_rotational_energy_ratio=rows[2]['ring98_rotational_energy_source_units']/rows[0]['ring98_rotational_energy_source_units'],terminal_neighbors=neighbors,note='Terminal state and 60 Hz callbacks do not identify the first failing calculation stage. Post-callback external force buffers are reset and cannot identify the force applied during the failed step.')
(out/'dropout_ring_dynamics.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
