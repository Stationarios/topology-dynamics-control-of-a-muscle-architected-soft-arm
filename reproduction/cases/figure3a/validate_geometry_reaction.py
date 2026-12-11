"""Complete the geometry-reaction validation after all numerical runs finish."""
import argparse,json,os,pickle,subprocess,sys,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'reproduction/runs/figure3a'
OUT=ROOT/'reproduction/reports/figure3a_connection_reaction/full_validation'
RUNS={'coarse':'dropout-geometry-reaction-01','half':'dropout-geometry-reaction-half-02','quarter':'dropout-geometry-reaction-quarter-02','eighth':'dropout-geometry-reaction-eighth-01'}

def read_meta(name):
    for attempt in range(300):
        try:return json.loads((BASE/name/'metadata.json').read_text(encoding='utf-8'))
        except (OSError,json.JSONDecodeError):time.sleep(.2)
    raise RuntimeError('Unreadable metadata: '+name)
def checkpoints(name):
    return [(float(json.loads((p/'metadata.json').read_text())['time']),p/'restart') for p in (BASE/name/'checkpoints').glob('step-*') if (p/'metadata.json').exists()]
def nearest(name,target):return min(checkpoints(name),key=lambda x:abs(x[0]-target))
def load(path):
    with np.load(path,allow_pickle=True) as s:return {k:s[k] for k in s.files}

def summarize(directory):
    bad=[];positive=True;orth=0.;det_error=0.;fields=0;rings=[];emin=float('inf');emax=0.;geom_det=float('inf')
    for path in directory.glob('rod_*.npz'):
        s=load(path)
        for k,v in s.items():
            if np.issubdtype(v.dtype,np.number):
                fields+=1
                if not np.isfinite(v).all():bad.append([path.name,k])
        D=s['director_collection'];I=np.eye(3)[:,:,None]
        orth=max(orth,float(np.max(abs(np.einsum('aik,ajk->ijk',D,D)-I))))
        det_error=max(det_error,float(np.max(abs(np.linalg.det(np.moveaxis(D,2,0))-1))))
        e=s['dilatation'];emin=min(emin,float(e.min()));emax=max(emax,float(e.max()));positive=positive and bool(np.all(e>0)) and bool(np.all(s['lengths']>0))
        if 'ring_rod_flag' not in s or not bool(s['ring_rod_flag']):continue
        w=s['omega_collection'];J=s['mass_second_moment_of_inertia'];E=.5*np.sum(w*np.einsum('ijk,jk->ik',J,w)/e)
        rings.append(dict(ring=int(path.stem.split('_')[1]),mean_omega3=float(w[2].mean()),rms_speed=float(np.sqrt(np.mean(np.sum(w*w,axis=0)))),max_component=float(abs(w).max()),rotational_energy=float(E),max_curvature=float(np.linalg.norm(s['kappa'],axis=0).max())))
        p=s['position_collection'];n=p.shape[1]
        for j in range(0,n,max(1,n//8)):
            q=p[:,np.array([j,(j+n//2)%n,(j+n//4)%n,(j+3*n//4)%n])];r=q-q.mean(axis=1,keepdims=True)
            M=np.eye(3)*np.sum(r*r)-r@r.T;geom_det=min(geom_det,float(np.linalg.det(M)/np.trace(M)**3))
    return dict(numeric_fields=fields,nonfinite=bad,positive_lengths_and_stretch=positive,stretch_range=[emin,emax],max_director_orthogonality_error=orth,max_director_determinant_error=det_error,min_reaction_geometry_normalized_determinant=geom_det,rings=rings,largest_abs_mean_axial_spin=max(abs(r['mean_omega3']) for r in rings),largest_ring_rms_speed=max(r['rms_speed'] for r in rings))

def compare(a,b):
    position=omega=angle=0.;nodes=elems=0;Ea=Eb=0.;central=None
    for path in a.glob('rod_*.npz'):
        s=load(path);t=load(b/path.name);delta=s['position_collection']-t['position_collection']
        position+=float(np.sum(delta*delta));nodes+=delta.shape[1]
        wa=np.einsum('ijk,ik->jk',s['director_collection'],s['omega_collection']);wb=np.einsum('ijk,ik->jk',t['director_collection'],t['omega_collection']);omega+=float(np.sum((wa-wb)**2));elems+=wa.shape[1]
        theta=np.arccos(np.clip((np.einsum('ijk,ijk->k',s['director_collection'],t['director_collection'])-1)/2,-1,1));angle+=float(np.sum(theta**2))
        for state,name in [(s,'a'),(t,'b')]:
            w=state['omega_collection'];E=.5*np.sum(w*np.einsum('ijk,jk->ik',state['mass_second_moment_of_inertia'],w)/state['dilatation'])
            if name=='a':Ea+=float(E)
            else:Eb+=float(E)
        if path.name=='rod_180.npz':central=float(np.sqrt(np.mean(np.sum(delta*delta,axis=0))))
    return dict(all_node_position_rms_mm=float(np.sqrt(position/nodes)),central_position_rms_mm=central,world_angular_velocity_rms_difference=float(np.sqrt(omega/elems)),director_angle_rms_rad=float(np.sqrt(angle/elems)),rod_rotational_energy_relative_difference=float(abs(Ea-Eb)/max(Ea,Eb,1e-30)))

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--watch',action='store_true');args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    while True:
        metas={k:read_meta(v) for k,v in RUNS.items()};active=[k for k,m in metas.items() if m['status'] in ['initializing','integrating']]
        (OUT/'progress.json').write_text(json.dumps({k:dict(status=m['status'],time=m.get('reached_time'),steps=m.get('completed_steps')) for k,m in metas.items()},indent=2))
        if not active:break
        if not args.watch:print('Still running:',active);return
        print('Waiting:',{k:round(m.get('reached_time',0),6) for k,m in metas.items()},flush=True);time.sleep(30)
    result=dict(status='analyzing',runs={k:dict(name=RUNS[k],status=m['status'],reached_time=m.get('reached_time'),elapsed_seconds=m.get('elapsed_seconds')) for k,m in metas.items()})
    for k,name in RUNS.items():
        available=checkpoints(name)
        if available:
            t,path=max(available,key=lambda x:x[0]);result['runs'][k].update(checkpoint_time=t,checkpoint_summary=summarize(path))
    target=3.64001
    coarse_time,coarse=nearest('dropout-geometry-reaction-short-01',target)
    half_time,half=nearest(RUNS['half'],target);quarter_time,quarter=nearest(RUNS['quarter'],target)
    eighth_time,eighth=nearest(RUNS['eighth'],target)
    if max(abs(t-target) for t in [coarse_time,half_time,quarter_time,eighth_time])<1e-8:
        ab=compare(coarse,half);bc=compare(half,quarter);cd=compare(quarter,eighth)
        result['short_refinement']=dict(times=[coarse_time,half_time,quarter_time,eighth_time],coarse_half=ab,half_quarter=bc,quarter_eighth=cd,finer_error_ratios={key:bc[key]/cd[key] if cd[key]>1e-20 else None for key in bc},error_ratios={key:ab[key]/bc[key] if bc[key]>1e-20 else None for key in ab})
    else:result['short_refinement']=dict(error='No matched checkpoint triplet',times=[coarse_time,half_time,quarter_time,eighth_time])
    common=[]
    for target in [3.70001,3.75001,3.78001,3.80001]:
        ta,a=nearest(RUNS['coarse'],target);tb,b=nearest(RUNS['half'],target)
        if max(abs(ta-target),abs(tb-target))<1e-8:common.append(dict(time=target,actual_times=[ta,tb],comparison=compare(a,b)))
    result['critical_window_refinement']=common
    selected=[]
    control=BASE/'dropout-gyro-midpoint-01/checkpoints/step-0140000/restart'
    new=max(checkpoints(RUNS['coarse']),key=lambda x:x[0])[1]
    for i in [1,63,64,97,98,99]:
        a=load(control/f'rod_{i}.npz');b=load(new/f'rod_{i}.npz');old=float(a['omega_collection'][2].mean());fresh=float(b['omega_collection'][2].mean())
        selected.append(dict(ring=i,control_mean_omega3=old,new_mean_omega3=fresh,absolute_mean_reduction=1-abs(fresh)/max(abs(old),1e-30)))
    result['final_spin_comparison']=selected
    full=metas['coarse']['status']=='completed';result['full_interval_completed']=full
    if full:
        for script in ['export_centerline','plot_motion','plot_surfaces']:
            command=[sys.executable,str(ROOT/f'reproduction/common/{script}.py'),'--run',str(BASE/RUNS['coarse'])]
            if script!='export_centerline':command+=['--rod-counts','9','180','8']
            subprocess.run(command,cwd=ROOT,check=True)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(12,4.5),constrained_layout=True)
    for key,name in RUNS.items():
        data=[json.loads(s) for s in (BASE/name/'rotation_summary.jsonl').read_text().splitlines()]
        for ax,i in zip(axes,[1,98]):ax.plot([r['time'] for r in data],[r['rings'][str(i)]['mean_omega3'] for r in data],label=key)
    for ax,i in zip(axes,[1,98]):ax.set(title=f'Ring {i}: mean material-axis spin',xlabel='Absolute time (s)',ylabel='rad/s');ax.grid(alpha=.2);ax.legend()
    fig.savefig(OUT/'spin_histories.png',dpi=180);plt.close(fig)
    result['status']='completed';(OUT/'metrics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    lines=['# Geometry-reaction validation','','## Full interval','','| Run | Numerical status | Reached time (s) | Wall time (min) |','|---|---|---:|---:|']
    for key,row in result['runs'].items():lines.append(f"| {key} | {row['status']} | {row['reached_time']:.8f} | {row.get('elapsed_seconds',0)/60:.2f} |")
    s=result['runs']['coarse']['checkpoint_summary'];lines+=['',f"Final saved fields checked: {s['numeric_fields']}; nonfinite fields: {len(s['nonfinite'])}. Stretch range across rods: {s['stretch_range']}. Maximum director orthogonality error: {s['max_director_orthogonality_error']:.3e}. Maximum determinant error: {s['max_director_determinant_error']:.3e}. Smallest reaction-geometry det(M)/trace(M)^3: {s['min_reaction_geometry_normalized_determinant']:.3e}.",'','## Final material spin','','| Ring | Gyro-midpoint control mean omega3 | Geometric-reaction mean omega3 |','|---|---:|---:|']
    for r in selected:lines.append(f"| {r['ring']} | {r['control_mean_omega3']:.4f} | {r['new_mean_omega3']:.4f} |")
    lines+=['','![Spin histories](figure3a_connection_reaction/full_validation/spin_histories.png)','','## Time-step refinement','','The 0.04 s comparison uses dt=1e-5, 5e-6, 2.5e-6 and 1.25e-6 with common start state and matched end time/filter-application phase. The half-step run additionally covers the original failure window. Filter counts per physical time are retained; within-interval filter/force splitting differs. These are continuation checks from a stored state, not a convergence proof from the original undeformed initial condition.']
    if 'coarse_half' in result['short_refinement']:
        a=result['short_refinement']['coarse_half'];b=result['short_refinement']['half_quarter'];lines+=['','| Quantity | Coarse-half difference | Half-quarter difference | Ratio |','|---|---:|---:|---:|']
        for key in a:
            ratio=result['short_refinement']['error_ratios'][key];lines.append(f"| {key} | {a[key]:.6g} | {b[key]:.6g} | {ratio if ratio is not None else 'n/a'} |")
        lines+=['','Additional quarter-eighth differences: '+json.dumps(result['short_refinement']['quarter_eighth']), '','Half-quarter / quarter-eighth ratios: '+json.dumps(result['short_refinement']['finer_error_ratios'])]
    lines+=['','## Interpretation and scope','','The source torque law on the straight side is retained. The ring reaction is applied through a zero-resultant nodal force couple; no additional damping or initial-velocity reset is used. Algebraic force/moment and rigid virtual-work checks are in the experiment record. The fixed-centerline material-roll cycle no longer receives direct reaction work.','','A completed, finite, step-refined continuation supports this targeted correction. It does not establish a conservative potential for arbitrary reference-node deformation, or validate every case against physical experiments. Rod-energy sums are not a conserved system energy because activation, damping, constraints and connection potentials contribute. A failed refinement trend or residual high-spin state should be reported rather than concealed by numerical completion.','','[Complete numerical records](figure3a_connection_reaction/full_validation/metrics.json). [Implementation and assumptions](../cases/figure3a/connection_experiment/README.md).']
    if full:lines+=['','[Interactive central line](../runs/figure3a/'+RUNS['coarse']+'/plots/centerline_3d.html). [Surface sequence](../runs/figure3a/'+RUNS['coarse']+'/plots/surface_sequence.png).']
    status_path=ROOT/'reproduction/reports/figure3a_connection_reaction.md'
    status_text=status_path.read_text(encoding='utf-8-sig').replace('## Full continuation in progress','## Full continuation and validation results')
    status_text+='\n\nThe numerical runs have ended. [Full validation results](geometry_reaction_validation.md) provide actual completion status, residual material spin and refinement differences; completion is not by itself a precision claim.\n'
    status_path.write_text(status_text,encoding='utf-8')
    (ROOT/'reproduction/reports/geometry_reaction_validation.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print('Validation artifacts saved:',OUT,flush=True)
if __name__=='__main__':main()
