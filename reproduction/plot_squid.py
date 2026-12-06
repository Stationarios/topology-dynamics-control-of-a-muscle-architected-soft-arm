"""Plot saved observations without constructing or integrating the model."""
import argparse
import json
import os
from pathlib import Path
import pickle

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache' / 'matplotlib'))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--reference', type=Path,
                        default=ROOT/'reproduction'/'recovered_reference_s8')
    parser.add_argument('--output', type=Path, help='Defaults to RUN/plots')
    args = parser.parse_args()
    run, reference = args.run.resolve(), args.reference.resolve()
    output = args.output.resolve() if args.output else run/'plots'
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    metadata = json.loads((run/'metadata.json').read_text(encoding='utf-8'))
    if metadata['status'] != 'completed':
        raise ValueError('Run is not marked completed')
    # Only load observation files generated locally by compute_squid.py.
    with (run/'observations.pickle').open('rb') as stream:
        payload = pickle.load(stream)
    if payload['schema_version'] != 1:
        raise ValueError('Unsupported observation schema')
    h = payload['histories'][0]
    time_ms = np.asarray(h['time'])*1000
    outputs = {'length': np.asarray(h['position'])[:,1,-1]+payload['club_length'],
               'velocity': np.asarray(h['velocity'])[:,1,-1]*0.001}
    refs = {}
    for quantity in outputs:
        for source in ['exp','sim']:
            path = reference/f'tentacle_{quantity}_vs_time_{source}_Kier.txt'
            data = np.loadtxt(path, ndmin=2)
            if data.shape[0] < 2 or data.shape[1] != 2 or not np.isfinite(data).all() or not (np.diff(data[:,0])>0).all():
                raise ValueError(f'Invalid reference: {path}')
            if 'APPROXIMATE' not in path.read_text(encoding='utf-8'):
                raise ValueError('Review reference provenance before using this plotting script')
            refs[quantity,source] = data
    output.mkdir(parents=True, exist_ok=True)
    for quantity, values in outputs.items():
        fig, ax = plt.subplots(figsize=(8,5), constrained_layout=True)
        ax.plot(time_ms,values,label='Current PyElastica simulation')
        for source, label in [('exp','Historical experiment'),('sim','Historical model')]:
            data = refs[quantity,source]
            ax.plot(data[:,0],data[:,1],'--',label=label+' (digitized SI S8)')
        ax.set(xlabel='Time (ms)', ylabel='Tentacle length (mm)' if quantity=='length' else 'Extension velocity (m/s)',
               title='Reference curves approximately digitized; not raw data')
        ax.legend(); ax.grid(alpha=.2)
        fig.savefig(output/f'tentacle_{quantity}.png',dpi=180)
        fig.savefig(output/f'tentacle_{quantity}.svg')
        plt.close(fig)
        np.savetxt(output/f'tentacle_{quantity}_simulation.txt', np.column_stack((time_ms,values)),
                   header='time_ms '+('length_mm' if quantity=='length' else 'velocity_m_per_s'))
    print('Saved plots:',output)

if __name__ == '__main__':
    main()
