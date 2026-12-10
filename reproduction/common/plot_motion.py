"""Plot target motion and central-rod curvature from saved observations."""
import argparse
import json
import os
import pickle
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.cache/matplotlib'))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--run', type=Path, required=True)
parser.add_argument('--rod-counts',nargs=3,type=int,metavar=('STRAIGHT','RING','HELICAL'))
args = parser.parse_args()
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

with (args.run / 'observations.pickle').open('rb') as stream:
    data = pickle.load(stream)
histories = data['histories']
out = args.run / 'plots'
out.mkdir(exist_ok=True)
counts = data.get('rod_counts')
if counts is None:
    if args.rod_counts is None:parser.error('Provide --rod-counts for legacy diagnostic observations')
    counts=dict(zip(['straight','ring','helical'],args.rod_counts))
objects = histories[sum(counts.values()):]
summary = {'objects': []}
if objects:
    fig, axes = plt.subplots(len(objects), 2, figsize=(11, 4 * len(objects)), squeeze=False, constrained_layout=True)
    for i, h in enumerate(objects):
        t = np.asarray(h['time'])
        p = np.asarray(h['position'])
        center = p.mean(axis=2)
        axis = p[:, :, -1] - p[:, :, 0]
        axis /= np.linalg.norm(axis, axis=1, keepdims=True)
        angle = np.degrees(np.arccos(np.clip(axis @ axis[0], -1, 1)))
        for j, name in enumerate('xyz'):
            axes[i, 0].plot(t, center[:, j], label=name)
        axes[i, 0].set(xlabel='Time (s)', ylabel='Center coordinate (mm)', title=f'Object {i + 1} position')
        axes[i, 0].legend()
        axes[i, 1].plot(t, angle)
        axes[i, 1].set(xlabel='Time (s)', ylabel='Axis angle from initial direction (deg)', title=f'Object {i + 1} orientation')
        summary['objects'].append({'initial_center_mm': center[0].tolist(), 'final_center_mm': center[-1].tolist(), 'net_displacement_mm': float(np.linalg.norm(center[-1] - center[0])), 'final_axis_angle_deg': float(angle[-1]), 'maximum_axis_angle_deg': float(angle.max())})
    for ax in axes.flat:
        ax.grid(alpha=.2)
    fig.savefig(out / 'object_motion.png', dpi=180)
    plt.close(fig)
h = histories[0]
t = np.asarray(h['time'])
k = np.asarray(h['kappa'])
bend = np.linalg.norm(k[:, :2], axis=1)
fig, axes = plt.subplots(1, 2, figsize=(12, 5), constrained_layout=True)
for ax, values, title in zip(axes, [bend, k[:, 2]], ['Bending-curvature magnitude', 'Twist curvature']):
    mesh = ax.pcolormesh(np.linspace(0, 1, values.shape[1]), t, values, shading='auto', cmap='viridis' if ax is axes[0] else 'coolwarm')
    ax.set(xlabel='Normalized material coordinate', ylabel='Time (s)', title=title)
    fig.colorbar(mesh, ax=ax, label='Curvature (1/mm)')
fig.savefig(out / 'curvature_maps.png', dpi=180)
plt.close(fig)
summary['sample_count'] = len(t)
summary['last_sample_time_s'] = float(t[-1])
(out / 'motion_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print('Saved motion and curvature:', out)
