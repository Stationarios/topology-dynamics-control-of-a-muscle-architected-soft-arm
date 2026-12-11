# Squid activation dose and spatial allocation

Five new 80 ms runs retain the original 1.8 g club, source mechanics and numerical update. No angular or connection correction is applied. Proximal/distal blocks contain 19 rings each.

## Design

The dose runs set one end block to 75% and all other rings to 100%. They are compared with the existing normal and 50% groups. The allocation runs use a 75% background, with equal-sized end blocks at 100%/50% or 50%/100%; the uniform 75% group has the same sum of activation amplitudes (72 across 96 rings). Equal activation sum does not imply equal muscle work.

## Results

| Group | Peak extension (mm) | Peak velocity (m/s) | Length peak (ms) | Pressure work to own velocity peak (mJ) |
|---|---:|---:|---:|---:|
| Normal 100% | 37.8456 | 2.2966 | 59.927 | 12.4996 |
| Proximal 50% | 33.2685 | 1.9759 | 59.927 | 9.2823 |
| Distal 50% | 36.1921 | 2.1656 | 59.927 | 11.2263 |
| Proximal 75% | 35.7489 | 2.1474 | 59.927 | 10.8358 |
| Distal 75% | 36.9834 | 2.2329 | 59.927 | 11.8331 |
| Uniform 75% | 29.5981 | 1.7596 | 60.926 | 6.8931 |
| Favor proximal | 31.1365 | 1.8494 | 60.926 | 8.0419 |
| Favor distal | 28.1416 | 1.6390 | 60.926 | 6.8125 |

![Comparison](squid_activation_profiles/comparison.png)

Pressure-force work uses the applied-force sign, interpolated node velocities, and trapezoidal integration of saved samples. It covers the first saved pressure frame through the nearest saved pressure frame to each run鈥檚 own velocity peak. A common <=42 ms sampled-window integral is also in metrics.json. These are pressure-force contributions, not total active-muscle or metabolic energy.

[Metrics](squid_activation_profiles/metrics.json). CSV files store time, length and velocity for each group.
