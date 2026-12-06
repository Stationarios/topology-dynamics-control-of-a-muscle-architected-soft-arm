"""Manual approximate digitization of SI p20 Fig S8; NOT original measurements.

Pixel anchors refer to material_figures/si-s8-curves.png, cropped from a
3500-pixel-high render at (1700, 220, 2460, 1430). No fitted time shifts.
Sparse anchors are intentional; do not infer original sample frequency.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'recovered_reference_s8'
OUT.mkdir(exist_ok=True)
# Approximate visible curve centers, selected manually. Overlapping curves
# near the velocity peak are difficult to distinguish and carry extra uncertainty.
anchors = {
 'length_exp': [(175,486),(200,482),(235,482),(270,485),(305,488),(335,491),(365,490),(390,482),(410,462),(425,433),(440,380),(455,311),(470,238),(485,174),(500,126),(515,94),(530,85),(545,92),(560,110),(575,127),(590,137),(605,141),(620,138)],
 'length_sim': [(170,524),(220,524),(270,523),(320,523),(350,522),(370,520),(390,512),(405,495),(420,464),(435,416),(450,353),(465,288),(480,228),(495,176),(510,132),(525,111),(540,108),(555,110),(575,113),(600,117),(625,119),(650,121),(630,120)],
 'velocity_exp': [(175,955),(200,961),(225,969),(250,977),(275,979),(305,978),(330,975),(350,965),(365,946),(380,918),(395,870),(410,805),(425,739),(440,690),(455,666),(465,669),(480,708),(495,773),(510,858),(525,947),(540,1014),(555,1051),(570,1050),(585,1030),(600,998),(615,960),(630,941)],
 'velocity_sim': [(170,970),(220,971),(270,970),(320,970),(345,969),(360,955),(375,930),(390,890),(405,825),(420,756),(435,701),(450,673),(460,665),(470,675),(485,724),(500,794),(515,886),(530,956),(545,980),(560,983),(580,981),(605,979),(630,978)],
}
fig, axes = plt.subplots(2,1,figsize=(8,8), constrained_layout=True)
for key, points in anchors.items():
    p = np.array(sorted(points), dtype=float)
    t = (p[:,0]-167) * 80/(704-167)
    length = key.startswith('length')
    value = 100+(438-p[:,1])*30/(438-73) if length else (970-p[:,1])*2.5/(970-647)
    data = np.column_stack((t,value))
    name = 'tentacle_'+('length' if length else 'velocity')+'_vs_time_'+key.split('_')[1]+'_Kier.txt'
    np.savetxt(OUT/name, data, fmt='%.6f', header='APPROXIMATE manual digitization: 2024 SI Fig S8; not original data\ntime_ms '+('length_mm' if length else 'velocity_m_per_s'))
    ax = axes[0 if length else 1]
    ax.plot(t,value,'o-',markersize=3,label=key)
    ax.set_xlabel('Time (ms)'); ax.set_ylabel('Length (mm)' if length else 'Velocity (m/s)'); ax.legend(); ax.grid(alpha=.2)
fig.suptitle('Approximate manual recovery from SI Fig S8 — not raw data')
fig.savefig(OUT/'recovery_check.png',dpi=160)
print(OUT)
