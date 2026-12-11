"""Plot the short geometric-reaction experiment against its stored control."""
import json,os,pickle
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'.cache/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    base=ROOT/'reproduction/runs/figure3a';run=base/'dropout-geometry-reaction-short-01';out=ROOT/'reproduction/reports/figure3a_connection_reaction'
    series=[json.loads(s) for s in (run/'rotation_summary.jsonl').read_text().splitlines()]
    times=np.array([r['time'] for r in series]);stats=json.loads((out/'short_metrics.json').read_text())
    with (run/'observations.pickle').open('rb') as f:new=pickle.load(f)
    with (base/'dropout-gyro-midpoint-01/observations.pickle').open('rb') as f:control=pickle.load(f)
    tnew=np.asarray(new['histories'][0]['time']);tcontrol=np.asarray(control['histories'][0]['time'])
    fig,axes=plt.subplots(1,3,figsize=(14,4),constrained_layout=True)
    for i in [1,63,64]:
        initial=next(r for r in stats['rings'] if r['ring']==i)['initial_mean_spin']
        axes[0].plot(times,[r['rings'][str(i)]['mean_omega3']/initial for r in series],label=f'Ring {i}')
    axes[0].set(title='Previously fast-spinning rings',xlabel='Absolute time (s)',ylabel='Mean axial spin / initial signed mean');axes[0].legend(fontsize=8)
    for data,label,color in [(new,'Geometric reaction','#39816e'),(control,'Material-torque reaction control','#c96b3b')]:
        h=data['histories'][10];t=np.asarray(h['time']);keep=(t>=3.6)&(t<=3.64)
        axes[1].plot(t[keep],np.asarray(h['rotational_energy'])[keep],'-o',label=label,color=color)
    axes[1].set(title='Ring 1 rotational energy',xlabel='Absolute time (s)',ylabel='Source energy units');axes[1].legend(fontsize=7)
    target=float(tnew[-1]);j=int(np.argmin(abs(tcontrol-target)));a=np.asarray(new['histories'][0]['position'][-1]);b=np.asarray(control['histories'][0]['position'][j]);delta=a-b
    stats['centerline_callback_comparison']=dict(new_time=target,control_time=float(tcontrol[j]),rms_distance_mm=float(np.sqrt(np.mean(np.sum(delta**2,axis=0)))),tip_distance_mm=float(np.linalg.norm(delta[:,-1])))
    axes[2].plot(a[1],a[0],color='#39816e',label='Geometric reaction');axes[2].plot(b[1],b[0],color='#c96b3b',ls='--',label='Control')
    axes[2].set(title=f'Central line near {target:.5f} s',xlabel='y (mm)',ylabel='x (mm)',aspect='equal');axes[2].legend(fontsize=7)
    for ax in axes:ax.grid(alpha=.2)
    fig.savefig(out/'short_comparison.png',dpi=180);plt.close(fig)
    (out/'short_metrics.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    print(json.dumps(stats['centerline_callback_comparison'],indent=2))
if __name__=='__main__':main()
