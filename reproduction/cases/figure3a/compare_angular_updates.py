"""Compare saved zero-wave continuations, ring dynamics and arm geometry."""
import json,os,pickle
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    base=ROOT/'reproduction/runs/figure3a'
    out=ROOT/'reproduction/reports/figure3a_angular_updates';out.mkdir(exist_ok=True)
    cases=[('wave-dropout-01','Original dt, explicit (partial)','#c96b3b'),
           ('dropout-halfstep-01','Half dt, explicit (short window)','#5b8eb3'),
           ('dropout-gyro-midpoint-01','Original dt, gyro midpoint','#39816e'),
           ('baseline-01/transport','Full activation, original solver','#74777f'),
           ('wave-weak50-01','50% wave, original solver','#a285ad')]
    traces=[];metrics=[]
    for name,label,color in cases:
        run=base/name
        with (run/'observations.pickle').open('rb') as f:d=pickle.load(f)
        h=d['histories'];t=np.asarray(h[0]['time']);keep=t>=3.6
        central=np.asarray(h[0]['position'])[keep];k=np.asarray(h[0]['kappa'])[keep]
        ring=h[107];bend=np.linalg.norm(k[:,:2],axis=1)
        Er=np.asarray(ring['rotational_energy'])[keep]
        Kr=np.linalg.norm(np.asarray(ring['kappa'])[keep],axis=1).max(axis=1)
        totals={field:sum(np.asarray(r[field])[keep] for r in h) for field in ['rotational_energy','translational_energy','total_bending_energy']}
        ts=t[keep];s=(np.arange(bend.shape[1])+1)/(bend.shape[1]+1)
        interior=(s>=.05)&(s<=.95);weights=bend[:,interior]**2
        centroid=(weights*s[interior]).sum(axis=1)/np.maximum(weights.sum(axis=1),1e-30)
        idx=int(np.argmin(abs(t-3.78183)))
        ring_energy=np.array([r['rotational_energy'][idx] for r in h[9:189]])
        ringpos=np.asarray(ring['position'])[keep]
        spans=np.ptp(ringpos,axis=2);planarity=[]
        for p in ringpos:
            sv=np.linalg.svd(p-p.mean(axis=1,keepdims=True),compute_uv=False)
            planarity.append(float(sv[-1]/sv[0]))
        trace=dict(name=name,label=label,color=color,t=ts,p=central,bend=bend,s=s,
                   Er=Er,Kr=Kr,totals=totals,centroid=centroid,ring_energy=ring_energy,
                   ringpos=ringpos,planarity=np.array(planarity))
        traces.append(trace)
        metrics.append(dict(run=name,first_callback_s=float(ts[0]),last_callback_s=float(ts[-1]),
                            ring98_peak_callback_rotational_energy=float(Er.max()),
                            ring98_last_callback_rotational_energy=float(Er[-1]),
                            ring98_peak_curvature_per_mm=float(Kr.max()),
                            ring98_max_planarity_ratio=max(planarity),
                            maximum_central_bending_curvature_per_mm=float(bend.max()),
                            last_central_curvature_centroid=float(centroid[-1]),
                            last_tip_mm=central[-1,:,-1].tolist(),
                            ring_energy_comparison_time_s=float(t[idx])))
        np.savetxt(out/(name.replace('/','_')+'.csv'),np.column_stack([ts,Er,Kr,centroid,totals['rotational_energy'],totals['translational_energy'],totals['total_bending_energy'],planarity]),delimiter=',',header='time_s,ring98_rotational_energy,ring98_max_curvature_per_mm,central_curvature_centroid,rod_sum_rotational_energy,rod_sum_translational_energy,rod_sum_bending_energy,ring98_planarity_ratio')
        del d,h,ring
    fig,axes=plt.subplots(2,3,figsize=(15,8),constrained_layout=True)
    for a in traces:
        for ax,values in zip(axes.flat,[a['Er'],a['Kr'],a['totals']['rotational_energy'],a['centroid'],a['totals']['total_bending_energy'],a['planarity']]):
            ax.plot(a['t'],values,label=a['label'],color=a['color'])
    titles=['Ring 98 rotational energy','Ring 98 maximum curvature','Sum of rod rotational energies','Central-rod squared-curvature centroid','Sum of rod bending energies','Ring 98 out-of-plane ratio']
    units=['Source energy units','1/mm','Source energy units','Initial material coordinate s/L','Source energy units','Smallest/largest position singular value']
    for i,ax in enumerate(axes.flat):
        if i in [0,2,4,5]:ax.set_yscale('log')
        ax.set(title=titles[i],xlabel='Absolute time (s)',ylabel=units[i],xlim=(3.6,5.01));ax.axvline(3.79656,color='gray',ls=':',lw=1);ax.grid(alpha=.2)
    axes[0,0].legend(fontsize=7)
    fig.savefig(out/'dynamics.png',dpi=170);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(14,4.5),constrained_layout=True)
    for ax,target in zip(axes,[3.70,3.78,4.99801]):
        for a in traces:
            if not a['t'][0]-.009<=target<=a['t'][-1]+.009:continue
            i=int(np.argmin(abs(a['t']-target)))
            ax.plot(a['p'][i,1],a['p'][i,0],label=a['label']+f" ({a['t'][i]:.4f}s)",color=a['color'])
        ax.set(title=f'Nearest callbacks to {target:.3f} s',xlabel='y (mm)',ylabel='x (mm)',aspect='equal',xlim=(-5,185),ylim=(-5,80));ax.grid(alpha=.2)
    axes[0].legend(fontsize=6,loc='upper left');fig.savefig(out/'centerline_comparison.png',dpi=180);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(14,4.5),constrained_layout=True)
    for ax,a in zip(axes,traces[:3]):
        image=ax.pcolormesh(a['s'],a['t'],a['bend'],shading='auto',vmin=0,vmax=max(x['bend'].max() for x in traces[:3]))
        ax.set(title=a['label'],xlabel='Initial material coordinate s/L',ylabel='Absolute time (s)',ylim=(3.6,5.01));ax.axvspan(.35,.55,color='white',alpha=.1)
        if a['t'][-1]<4.9:ax.axhspan(a['t'][-1],5.01,color='gray',alpha=.3)
    fig.colorbar(image,ax=axes,label='Central-rod bending curvature (1/mm)');fig.savefig(out/'curvature_comparison.png',dpi=170);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),constrained_layout=True)
    for a in traces:
        axes[0].semilogy(np.arange(180),a['ring_energy'],color=a['color'],label=a['label'])
    for a in [traces[0],traces[2]]:
        i=int(np.argmin(abs(a['t']-3.78183)));p=a['ringpos'][i]
        axes[1].plot(p[0]-p[0].mean(),p[2]-p[2].mean(),label=a['label'],color=a['color'])
    axes[0].set(title='Transverse-ring rotational energy near 3.78183 s',xlabel='Ring index',ylabel='Source energy units');axes[0].axvline(98,color='gray',ls=':')
    axes[1].set(title='Ring 98 centered x-z projection near 3.78183 s',xlabel='x - mean(x) (mm)',ylabel='z - mean(z) (mm)',aspect='equal')
    for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=7)
    fig.savefig(out/'ring_comparison.png',dpi=180);plt.close(fig)
    checkpoint_rows=[]
    for name in [cases[0][0],'dropout-diagnostic-01',cases[1][0],cases[2][0]]:
        for folder in sorted((base/name/'checkpoints').iterdir()):
            if folder.name.startswith('terminal'):continue
            file=folder/'restart/rod_98.npz'
            if not file.exists():continue
            with np.load(file,allow_pickle=True) as s:
                w=s['omega_collection'];j=np.einsum('ijk,jk->ik',s['mass_second_moment_of_inertia'],w)/s['dilatation']
                checkpoint_rows.append(dict(run=name,time=float(s['time']),max_omega_component_rad_s=float(abs(w).max()),
                    ring98_rotational_energy=float(.5*np.sum(w*j)),max_curvature_per_mm=float(np.linalg.norm(s['kappa'],axis=0).max()),
                    omega_axis_max_rad_s=np.max(abs(w),axis=1).tolist(),
                    max_transverse_angular_speed_rad_s=float(np.linalg.norm(w[:2],axis=0).max()),
                    rotational_energy_by_axis=(.5*np.sum(w*j,axis=1)).tolist(),
                    axial_spin_mean_rad_s=float(w[2].mean()),axial_spin_std_rad_s=float(w[2].std()),
                    stretch_range=[float(s['dilatation'].min()),float(s['dilatation'].max())]))
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),constrained_layout=True)
    for name,label,color in [('dropout-diagnostic-01','Original dt, explicit','#c96b3b'),cases[1],cases[2]]:
        rows=[r for r in checkpoint_rows if r['run']==name]
        axes[0].semilogy([r['time'] for r in rows],[r['omega_axis_max_rad_s'][2] for r in rows],'-o',color=color,label=label)
        axes[1].semilogy([r['time'] for r in rows],[r['max_transverse_angular_speed_rad_s'] for r in rows],'-o',color=color,label=label)
    for ax,title in zip(axes,['Ring 98 axial spin (omega3)','Ring 98 transverse angular speed']):
        ax.set(title=title,xlabel='Absolute time (s)',ylabel='Maximum across ring elements (rad/s)',xlim=(3.59,5.01));ax.grid(alpha=.2);ax.legend(fontsize=7)
    fig.savefig(out/'angular_components.png',dpi=180);plt.close(fig)
    result=dict(callback_metrics=metrics,checkpoint_metrics=checkpoint_rows,
                scope='Same-activation method comparisons are original dropout, half-step dropout and gyroscopic midpoint. Full-activation and 50% runs are different physical controls, not ground truth. Rod energy sums omit connection potentials and muscle work and are not a conserved system energy. Callback comparisons use nearest times; exact times are recorded.')
    (out/'metrics.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(dict(callback_metrics=metrics,checkpoint_metrics=[r for r in checkpoint_rows if r['time']>3.779]),indent=2))


if __name__=='__main__':main()
