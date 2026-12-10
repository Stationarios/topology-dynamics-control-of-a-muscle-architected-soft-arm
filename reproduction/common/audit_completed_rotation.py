"""Screen completed runs for material rotation using final states or energy bounds."""
import ast,gc,hashlib,importlib,json,os,pickle,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'reproduction/reports/completed_rotation';OUT.mkdir(exist_ok=True)
SPECS=[('squid_tentacle','baseline-01'),('figure2c','baseline-01'),('figure2e','retry-03'),('figure3a','baseline-01/transport'),('figure3b','baseline-01/transport'),('figure3c','baseline-01/transport'),('figure4a','baseline-01'),('figure4e_cross','baseline-01'),('figure4f','baseline-01'),('figure4g','baseline-01'),('figure4i','overnight-01'),('sifigure9','overnight-01'),('sifigure10b','overnight-02'),('sifigure11a','overnight-02')]

def module_for(case):
    if case in ['figure3a','figure3b','figure3c']:return 'Cases.Figure3'+case[-1]+'.Transport.set_environment'
    tree=ast.parse((ROOT/'reproduction/cases'/case/'compute.py').read_text(encoding='utf-8-sig'))
    return next(n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.module and n.module.startswith('Cases.') and n.module.endswith('set_environment'))

def bounds(E,J,e):
    eig=np.linalg.eigvalsh(np.moveaxis(J,2,0))/np.asarray(e)[:,None]
    assert np.all(eig>0) and np.isfinite(E) and E>=0
    n=len(e)
    return float(np.sqrt(2*E/(n*eig.max()))),float(np.sqrt(2*E/(n*eig.min())))

def screen(case,run_name):
    run=ROOT/'reproduction/runs'/case/run_name
    meta=json.loads((run/'metadata.json').read_text(encoding='utf-8'))
    assert meta['status']=='completed'
    restart=run/'restart'
    result=dict(case=case,run=run_name,stop_time=meta['reached_time'],rings=[])
    if list(restart.glob('rod_*.npz')):
        for path in sorted(restart.glob('rod_*.npz'),key=lambda p:int(p.stem.split('_')[1])):
            with np.load(path,allow_pickle=True) as s:
                if 'ring_rod_flag' not in s.files or not bool(s['ring_rod_flag']):continue
                w=s['omega_collection'];J=s['mass_second_moment_of_inertia'];e=s['dilatation']
                E=float(.5*np.sum(w*np.einsum('ijk,jk->ik',J,w)/e));lo,hi=bounds(E,J,e)
                tangent_local=np.einsum('ijk,jk->ik',s['director_collection'],s['tangents'])
                axial=np.sum(w*tangent_local,axis=0)
                result['rings'].append(dict(ring=int(path.stem.split('_')[1]),time=float(s['time']),rotational_energy=E,rms_speed_lower_bound=lo,rms_speed_upper_bound=hi,exact_rms_speed=float(np.sqrt(np.mean(np.sum(w*w,axis=0)))),mean_omega3=float(w[2].mean()),rms_omega3=float(np.sqrt(np.mean(w[2]**2))),max_component=float(abs(w).max()),mean_tangent_projected_spin=float(axial.mean())))
        for row in result['rings']:
            with np.load(restart/('rod_%d.npz'%row['ring']),allow_pickle=True) as s:
                ext=np.einsum('ijk,jk->ik',s['mass_second_moment_of_inertia'],s['alpha_collection'])/s['dilatation']-s['internal_torques']
                coefficient=float(np.sum(s['dissipation_constant_for_torques']*s['lengths']))
                row['torque_balance']=dict(external_axis3_torque_sum=float(ext[2].sum()),drive_over_damping_spin_estimate=float(ext[2].sum()/coefficient),connection_elements=np.flatnonzero(abs(ext[2])>1e-7).tolist())
        result['evidence']='direct final checkpoint angular velocities'
    else:
        # Rebuild only initial geometry/inertia; do not take a simulation time step.
        with (run/'observations.pickle').open('rb') as f:
            preflight=pickle.load(f)
        if not preflight['histories'][0].get('rotational_energy',[]):
            raise ValueError('Saved callbacks contain no rotational-energy samples; angular-speed inference is unavailable')
        del preflight;gc.collect()
        module=module_for(case);relative=Path(*module.split('.')).with_suffix('.py')
        recorded=meta['source_sha256']
        source_matches={}
        for rel in [relative,Path('elastica/_elastica_numba/_rod/_muscular_rod.py')]:
            expected=recorded.get(str(rel),recorded.get(str(rel).replace('\\','/')))
            actual=hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()
            assert expected==actual,('source hash changed',str(rel))
            source_matches[str(rel)]=actual
        os.chdir((ROOT/relative).parent)
        Environment=importlib.import_module(module).Environment
        env=Environment(meta['final_time'],**meta['parameters']);env.reset()
        inertia=[r.mass_second_moment_of_inertia.copy() for r in env.ring_rod_list_outer]
        ns,nr,nh=len(env.straight_rod_list),len(inertia),len(env.helical_rod_list)
        del env;gc.collect()
        with (run/'observations.pickle').open('rb') as f:data=pickle.load(f)
        assert data.get('rod_counts',dict(straight=ns,ring=nr,helical=nh))==dict(straight=ns,ring=nr,helical=nh)
        assert len(data['histories'])>=ns+nr+nh
        for i,J in enumerate(inertia):
            h=data['histories'][ns+i];t=np.asarray(h['time']);E=np.asarray(h['rotational_energy']);e=np.asarray(h['dilatation'])
            lo,hi=bounds(float(E[-1]),J,e[-1]);late=t>=t[-1]-.1*max(t[-1]-t[0],0)
            late_lo=[bounds(float(v),J,stretch)[0] for v,stretch in zip(E[late],e[late])]
            result['rings'].append(dict(ring=i,time=float(t[-1]),rotational_energy=float(E[-1]),rms_speed_lower_bound=lo,rms_speed_upper_bound=hi,late_window_min_rms_speed_lower_bound=float(min(late_lo))))
        result.update(evidence='rigorous RMS angular-speed bounds from saved energy and reconstructed reference inertia',source_sha256=source_matches,notes='Initial geometry reset only, zero integration steps. Direction/sign and axial fraction cannot be recovered from ring callbacks. Bounds use the source energy formula and all three eigenvalues of J/e.')
        del data,inertia;gc.collect()
    rings=result['rings'];assert rings
    result['maximum_ring_rms_lower_bound']=max(r['rms_speed_lower_bound'] for r in rings)
    result['rings_with_rms_lower_bound_above_1000']=sum(r['rms_speed_lower_bound']>1000 for r in rings)
    result['top_rings']=sorted(rings,key=lambda r:r['rms_speed_lower_bound'],reverse=True)[:5]
    if 'exact_rms_speed' in rings[0]:
        result['maximum_exact_ring_rms_speed']=max(r['exact_rms_speed'] for r in rings)
        result['largest_abs_mean_omega3']=max(rings,key=lambda r:abs(r['mean_omega3']))
    return result

def main():
    previous={}
    if '--resume' in sys.argv and (OUT/'metrics.json').exists():
        previous={r['case']:r for r in json.loads((OUT/'metrics.json').read_text(encoding='utf-8'))['cases']}
    if '--refresh-direct' in sys.argv:
        for case in ['figure3a','figure3b','figure3c']:previous.pop(case,None)
    results=[]
    for case,run in SPECS:
        if case in previous and 'rings' in previous[case]:
            results.append(previous[case]);continue
        print('Screening',case,run,flush=True)
        try:
            row=screen(case,run);results.append(row)
            print('Done',case,'max RMS lower bound',row['maximum_ring_rms_lower_bound'],'top ring',row['top_rings'][0]['ring'],flush=True)
        except Exception as exc:
            results.append(dict(case=case,run=run,error=repr(exc)));print('Unavailable',case,repr(exc),flush=True)
        (OUT/'metrics.json').write_text(json.dumps(dict(status='running',cases=results),indent=2),encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    valid=[r for r in results if 'rings' in r]
    fig,ax=plt.subplots(figsize=(10,7),constrained_layout=True)
    for i,row in enumerate(valid):
        best=row['top_rings'][0];lo,hi=best['rms_speed_lower_bound'],best['rms_speed_upper_bound']
        ax.plot([lo,hi],[i,i],color='#74777f',lw=3)
        ax.plot(lo,i,'o',color='#c96b3b')
        if 'exact_rms_speed' in best:ax.plot(best['exact_rms_speed'],i,'D',color='#357f70')
    ax.set_yticks(range(len(valid)),[r['case'] for r in valid]);ax.invert_yaxis();ax.set_xscale('log');ax.set(xlabel='Angular speed RMS across one ring (rad/s)',title='Largest final ring-speed lower bound in each completed case')
    ax.axvline(1000,color='gray',ls=':',label='1000 rad/s screening level (not a validity criterion)');ax.grid(axis='x',alpha=.2)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([0],[0],color='#74777f',lw=3,label='Energy-derived rigorous interval'),Line2D([0],[0],color='#357f70',marker='D',ls='',label='Direct checkpoint RMS, where available')],fontsize=8)
    fig.savefig(OUT/'screening.png',dpi=180);plt.close(fig)
    (OUT/'metrics.json').write_text(json.dumps(dict(status='completed',cases=results,scope='Final transverse equivalent-muscle rings only. Material angular velocities are not whole-arm rotation. An RMS lower bound proves a speed magnitude, not axial self-spin or a numerical bug. 1000 rad/s is an illustrative screening level, not a physical validity threshold.'),indent=2),encoding='utf-8')
    lines=['# Completed-case rotation screening','','All results use saved final states or saved rotational energies. No simulation time steps were taken. For energy-only cases, the original environment was reset to recover reference inertia after checking source hashes.','','| Case | Top ring | RMS speed interval (rad/s) | Direct mean omega3, if available | Rings with RMS lower bound >1000 |','|---|---:|---:|---:|---:|']
    for row in valid:
        top=row['top_rings'][0];mean=f"{top['mean_omega3']:.2f}" if 'mean_omega3' in top else 'not stored'
        lines.append(f"| {row['case']} | {top['ring']} | {top['rms_speed_lower_bound']:.2f} to {top['rms_speed_upper_bound']:.2f} | {mean} | {row['rings_with_rms_lower_bound_above_1000']} |")
    lines+=['','![Screening](completed_rotation/screening.png)','','Intervals follow E=0.5 sum(omega dot (J omega/e)). If a_min and a_max are the smallest and largest eigenvalues across ring elements of J/e, then sqrt(2E/(N*a_max)) <= RMS(|omega|) <= sqrt(2E/(N*a_min)). These bounds are independent of unknown rotation direction.','','Direct mean omega3 describes coherent material-axis spin; RMS includes all angular components. Ring indices refer to the transverse-muscle ring list. The fixed base and muscle-activation boundaries should be inspected individually before assigning a mechanism. Comparisons span different physical tasks and durations.','','The energy-only evidence supports hidden fast material rotation, but cannot prove that its mechanism matches ring98. For direction-resolved comparisons, future runs should retain omega and directors for every ring. An apparently plausible central-line trajectory does not establish reliable material rotation.','','Complete records: [metrics](completed_rotation/metrics.json). Script: `reproduction/common/audit_completed_rotation.py`.']
    for row in valid:
        if 'largest_abs_mean_omega3' in row:
            top=row['largest_abs_mean_omega3'];balance=top['torque_balance']
            lines+=['',f"For {row['case']} ring {top['ring']}, direct mean omega3 is {top['mean_omega3']:.2f} rad/s; external axial torque divided by the summed rotational damping coefficient gives {balance['drive_over_damping_spin_estimate']:.2f} rad/s. This is an approximate drive/damping check, not a complete torque balance; elastic terms remain relevant."]
    errors=[r for r in results if 'error' in r]
    if errors:
        lines+=['','Data availability: squid baseline callbacks store neither angular velocity nor rotational energy, so the saved run cannot be screened.']
    (ROOT/'reproduction/reports/completed_rotation.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('Completed screening:',len(valid),'of',len(SPECS),flush=True)

if __name__=='__main__':main()
