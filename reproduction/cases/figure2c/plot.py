"""Plot centerline snapshots and tip motion from saved Figure2c observations."""
import argparse
import os
from pathlib import Path
import pickle

ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'.cache'/'matplotlib'))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', required=True, type=Path)
    args = parser.parse_args()
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with (args.run/'observations.pickle').open('rb') as stream:
        data = pickle.load(stream)
    h = data['histories'][0]
    t, p = np.asarray(h['time']), np.asarray(h['position'])
    out = args.run/'plots'
    out.mkdir(exist_ok=True)
    fig = plt.figure(figsize=(8,7), constrained_layout=True)
    ax = fig.add_subplot(projection='3d')
    for i in np.unique(np.linspace(0,len(t)-1,7).astype(int)):
        ax.plot(*p[i],label=f'{t[i]:.2f} s')
    bounds = np.array([p.min(axis=(0,2)),p.max(axis=(0,2))])
    center = bounds.mean(axis=0); radius = max(np.ptp(bounds,axis=0))/2
    ax.set(xlim=(center[0]-radius,center[0]+radius),ylim=(center[1]-radius,center[1]+radius),zlim=(center[2]-radius,center[2]+radius),xlabel='x (mm)',ylabel='y (mm)',zlabel='z (mm)',title='Figure2c centerline snapshots')
    ax.set_box_aspect((1,1,1)); ax.legend()
    fig.savefig(out/'centerline.png',dpi=180); plt.close(fig)
    fig,ax = plt.subplots(figsize=(8,5),constrained_layout=True)
    for j,label in enumerate('xyz'):
        ax.plot(t,p[:,j,-1],label=label)
    ax.set(xlabel='Time (s)',ylabel='Tip position (mm)'); ax.legend()
    fig.savefig(out/'tip_position.png',dpi=180); plt.close(fig)
    np.savetxt(out/'tip_position.txt',np.column_stack((t,p[:,:,-1])),header='time_s x_mm y_mm z_mm')
    counts = data['rod_counts']
    rings = data['histories'][counts['straight']:counts['straight']+counts['ring']]
    indices = [int(np.argmin(abs(t-v))) for v in [0,1,2,3,4,5,6,7]]
    surfaces = [np.stack([np.asarray(h['position'][i]) for h in rings]) for i in indices]
    all_points = np.concatenate([s.transpose(1,0,2).reshape(3,-1) for s in surfaces],axis=1)
    low, high = all_points.min(axis=1)-10, all_points.max(axis=1)+10
    fig = plt.figure(figsize=(16,9),constrained_layout=True)
    for panel,(i,s) in enumerate(zip(indices,surfaces)):
        ax = fig.add_subplot(2,4,panel+1,projection='3d')
        s = np.concatenate((s,s[:,:,:1]),axis=2)
        ax.plot_surface(s[:,0,:],s[:,2,:],s[:,1,:],color='#9564b0',rcount=90,ccount=41,linewidth=0)
        # Track a perimeter longitudinal muscle to expose material rotation.
        marker = np.asarray(data['histories'][1]['position'][i])
        ax.plot(marker[0],marker[2],marker[1],color='#efb36c',linewidth=1.5)
        ax.set(xlim=(low[0],high[0]),ylim=(low[2],high[2]),zlim=(low[1],high[1]),title=f'{t[i]:.2f} s')
        ax.set_box_aspect((high-low)[[0,2,1]]); ax.view_init(18,-60); ax.set_axis_off()
    fig.suptitle('Uniform muscle actuation: Figure2c | published Fig. 3C sequence family')
    fig.savefig(out/'surface_sequence.png',dpi=180); plt.close(fig)
    print('Saved plots:',out)

if __name__ == '__main__':
    main()
