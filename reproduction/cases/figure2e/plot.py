"""Plot centerline snapshots and tip motion from saved Figure2e observations."""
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
    ax.set(xlim=(center[0]-radius,center[0]+radius),ylim=(center[1]-radius,center[1]+radius),zlim=(center[2]-radius,center[2]+radius),xlabel='x (mm)',ylabel='y (mm)',zlabel='z (mm)',title='Figure2e centerline snapshots')
    ax.set_box_aspect((1,1,1)); ax.legend()
    fig.savefig(out/'centerline.png',dpi=180); plt.close(fig)
    fig,ax = plt.subplots(figsize=(8,5),constrained_layout=True)
    for j,label in enumerate('xyz'):
        ax.plot(t,p[:,j,-1],label=label)
    ax.set(xlabel='Time (s)',ylabel='Tip position (mm)'); ax.legend()
    fig.savefig(out/'tip_position.png',dpi=180); plt.close(fig)
    np.savetxt(out/'tip_position.txt',np.column_stack((t,p[:,:,-1])),header='time_s x_mm y_mm z_mm')
    print('Saved plots:',out)

if __name__ == '__main__':
    main()

