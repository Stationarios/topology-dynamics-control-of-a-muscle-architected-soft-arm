"""Export an offline orbit viewer and orthographic views from saved callbacks."""
import argparse
import json
import os
from pathlib import Path
import pickle

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache/matplotlib'))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    args = parser.parse_args()
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with (args.run/'observations.pickle').open('rb') as stream:
        data = pickle.load(stream)
    h = data['histories'][0]
    if len(h['time'])>1 and h['time'][0]==0 and h['time'][1]>1:
        h = {key:value[1:] for key,value in h.items()}
    t = np.asarray(h['time']); p = np.asarray(h['position'])
    indices = np.unique(np.linspace(0,len(t)-1,7).astype(int))
    out = args.run/'plots'; out.mkdir(exist_ok=True)
    fig,axes = plt.subplots(1,3,figsize=(15,5),constrained_layout=True)
    for ax,(a,b) in zip(axes,[(0,1),(0,2),(1,2)]):
        for i in indices:
            ax.plot(p[i,a],p[i,b],label=f'{t[i]:.2f} s')
        ax.set(xlabel='xyz'[a]+' (mm)',ylabel='xyz'[b]+' (mm)',aspect='equal')
        ax.grid(alpha=.2)
    axes[-1].legend(); fig.suptitle('Centerline orthographic views')
    fig.savefig(out/'centerline_three_views.png',dpi=180); plt.close(fig)
    payload = {'time':t.tolist(),'points':p.transpose(0,2,1).round(5).tolist(),
               'snapshots':indices.tolist()}
    # All dependencies are embedded; the viewer works without network access.
    template = Path(__file__).with_name('centerline_viewer.html').read_text(encoding='utf-8')
    (out/'centerline_3d.html').write_text(template.replace('__DATA__',json.dumps(payload)),encoding='utf-8')
    print('Exported centerline viewer and three views:',out)

if __name__ == '__main__':
    main()
