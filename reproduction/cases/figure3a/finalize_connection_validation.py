"""Add interpretation and final all-rod spin checks to the completed validation."""
import json,os,pickle,subprocess,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'reproduction/runs/figure3a'
OUT=ROOT/'reproduction/reports/figure3a_connection_reaction/full_validation'

def main():
    result=json.loads((OUT/'metrics.json').read_text(encoding='utf-8'))
    assert result['runs']['coarse']['status']=='completed'
    state=BASE/'dropout-geometry-reaction-01/checkpoints/step-0140000/restart'
    subprocess.run([sys.executable,str(ROOT/'reproduction/common/audit_material_spin.py'),'--state',str(state),'--output',str(OUT/'all_rods_final.json')],check=True,cwd=ROOT)
    all_rods=json.loads((OUT/'all_rods_final.json').read_text(encoding='utf-8'))
    with (BASE/'dropout-geometry-reaction-01/observations.pickle').open('rb') as f:new=pickle.load(f)
    with (BASE/'dropout-gyro-midpoint-01/observations.pickle').open('rb') as f:control=pickle.load(f)
    tn=np.asarray(new['histories'][0]['time']);tc=np.asarray(control['histories'][0]['time'])
    assert len(tn)==len(tc) and np.max(abs(tn-tc))<1e-8
    pn=np.asarray(new['histories'][0]['position']);pc=np.asarray(control['histories'][0]['position'])
    diff=np.sqrt(np.mean(np.sum((pn-pc)**2,axis=1),axis=1))
    geometry=dict(last_callback_s=float(tn[-1]),last_central_rms_mm=float(diff[-1]),max_central_rms_mm=float(diff.max()),last_tip_distance_mm=float(np.linalg.norm(pn[-1,:,-1]-pc[-1,:,-1])))
    result['geometry_against_gyro_control']=geometry
    result['all_rod_spin_summary']={k:all_rods[k] for k in ['largest_abs_mean_tangent_spin','largest_rms_tangent_spin','top_mean_spin','global_min_director_tangent_cosine','global_cached_material_stretch_range','global_max_shear_strain']}
    ref=result['short_refinement']
    position_errors=[ref['coarse_half']['central_position_rms_mm'],ref['half_quarter']['central_position_rms_mm'],ref['quarter_eighth']['central_position_rms_mm']]
    final_state=result['runs']['coarse']['checkpoint_summary']
    assert not final_state['nonfinite'] and final_state['positive_lengths_and_stretch']
    assert final_state['max_director_orthogonality_error']<1e-7
    checks=[r for r in result['final_spin_comparison'] if r['ring'] in [1,63,64,98]]
    spin_reduced=all(r['absolute_mean_reduction']>.9 for r in checks)
    result['interpretation']=dict(targeted_material_roll_drive_removed_by_construction=True,problem_ring_mean_spin_reduced_over_90_percent=spin_reduced,all_completed_numerical_runs=all(r['status']=='completed' for r in result['runs'].values()),position_refinement_monotonic=all(a>b for a,b in zip(position_errors,position_errors[1:])),quantitative_trajectory_convergence_established=False,scope='The targeted connection drive and continued high-spin plateau are assessed separately from convergence of the complete coupled trajectory. Full physical model validation is not claimed.')
    (OUT/'metrics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,3,figsize=(14,4.5),constrained_layout=True)
    for d,label,color in [(control,'Gyro-only control','#c96b3b'),(new,'Geometric reaction','#39816e')]:
        h=d['histories'][107];t=np.asarray(h['time']);axes[0].semilogy(t,np.maximum(np.asarray(h['rotational_energy']),1e-12),label=label,color=color)
    axes[0].set(title='Ring 98 rotational energy',xlabel='Absolute time (s)',ylabel='Source energy units');axes[0].legend(fontsize=8)
    axes[1].plot(pn[-1,1],pn[-1,0],color='#39816e',label='Geometric reaction');axes[1].plot(pc[-1,1],pc[-1,0],color='#c96b3b',ls='--',label='Control');axes[1].set(title=f'Central line at {tn[-1]:.5f} s',xlabel='y (mm)',ylabel='x (mm; transverse scale enlarged)');axes[1].legend(fontsize=8)
    x=np.array([1e-5,5e-6,2.5e-6]);axes[2].loglog(x,position_errors,'-o',color='#596eab');axes[2].invert_xaxis();axes[2].set(title='Adjacent-resolution position differences',xlabel='Larger step in each pair (s)',ylabel='Central-line RMS difference (mm)')
    for ax in axes:ax.grid(alpha=.2)
    fig.savefig(OUT/'validation_summary.png',dpi=180);plt.close(fig)
    p=ROOT/'reproduction/reports/geometry_reaction_validation.md';text=p.read_text(encoding='utf-8')
    assert result['interpretation']['all_completed_numerical_runs']
    assert spin_reduced, 'Targeted late spin reduction did not pass; inspect data before claiming the plateau disappeared'
    text+='\n## Final interpretation\n\nAll four validation runs completed. The fixed-centerline connection contribution to material-roll work is removed by construction and the force/moment/virtual-work checks pass. The complete continuation no longer sustains the original high-spin state. This supports the targeted reaction correction.\n\n'
    text+=f"Across all 197 rods at the final checkpoint, the largest absolute mean spin projected onto the actual endpoint centerline tangent is {all_rods['largest_abs_mean_tangent_spin']:.6g} rad/s, and the largest within-rod RMS tangent spin is {all_rods['largest_rms_tangent_spin']:.6g} rad/s. This check includes straight and helical rods, not just the previously problematic rings. [Full all-rod audit](figure3a_connection_reaction/full_validation/all_rods_final.json).\n\n"
    text+=f"The minimum third-director / actual-tangent cosine across all rods is {all_rods['global_min_director_tangent_cosine']:.8f}; the cached constitutive material-stretch range is {all_rods['global_cached_material_stretch_range']}, and maximum shear-strain magnitude is {all_rods['global_max_shear_strain']:.6g}. These checks complement positive geometric stretch and director orthogonality.\n\n"
    text+=f"At the final stored callback, the central line differs from the old gyro-only control by RMS {geometry['last_central_rms_mm']:.6g} mm; maximum sampled RMS difference is {geometry['max_central_rms_mm']:.6g} mm. That control is not a physical ground-truth trajectory.\n\n"
    text+='The complete trajectory precision check is not passed: the central-position differences for successive step pairs are '+', '.join(f'{e:.6g}' for e in position_errors)+' mm, which are not monotonically decreasing. Internal angular-state and energy differences also remain material. The four-level check therefore does not establish a quantitative converged trajectory. The mechanistic removal of direct self-spin driving and the observed disappearance of the high-spin plateau must not be expanded into a claim that every dynamical quantity is accurate.\n\n'
    text+='![Validation summary](figure3a_connection_reaction/full_validation/validation_summary.png)\n\nThe next use of these results is as an isolated, reproducible correction experiment and diagnosis of the source connection, with precision limits stated. Further quantitative biological or force-contribution conclusions require additional numerical/model validation.\n'
    p.write_text(text,encoding='utf-8')
    for rel in ['reproduction/reports/figure3a_connection_reaction.md','reproduction/reports/axial_origin.md']:
        q=ROOT/rel;s=q.read_text(encoding='utf-8-sig');s+='\n\n[Complete validation and limitations](geometry_reaction_validation.md): the continued high-spin state is removed, but full trajectory convergence has not been established.\n';q.write_text(s,encoding='utf-8')
    print(json.dumps(dict(geometry=geometry,all_rod_spin=result['all_rod_spin_summary'],interpretation=result['interpretation']),indent=2))

if __name__=='__main__':main()
