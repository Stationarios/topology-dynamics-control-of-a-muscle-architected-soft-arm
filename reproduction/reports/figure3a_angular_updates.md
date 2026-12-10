# Figure3a angular-update comparison

## Outcome

The original-step gyroscopic-midpoint continuation reaches 5.000010 s without a monitored nonfinite state. The arm unfolds and becomes approximately straight. Ring98 no longer develops the extreme transverse rotation and curvature seen before the original failure, but retains a large, nearly uniform axial spin. This run demonstrates suppression of the late transverse instability, rather than a validated correction of the whole trajectory.

The original-step explicit continuation and midpoint continuation start from the same original 3.6 s checkpoint. Midpoint changes only the gyroscopic part of the angular kick; damping, stretch-rate and other torques remain explicit. The half-step run also starts from that checkpoint and preserves the original number of filter applications per unit physical time, with different within-interval splitting. The full-activation and 50% activation runs shown in some plots are physically different controls, not exact reference solutions.

## Ring98 at approximately 3.78 s

These values come from full checkpoints. Original and midpoint times are 3.780010 s; the half-step checkpoint is 3.780005 s, differing by 5 microseconds. Axial spin means the magnitude of the third material-frame angular-velocity component; transverse angular speed is sqrt(omega1^2+omega2^2). Maxima are taken across ring elements.

| Quantity | Original explicit | Half-step explicit | Original-step gyro midpoint |
|---|---:|---:|---:|
| Maximum axial spin, rad/s | 14090.59 | 8.60 | 6225.87 |
| Maximum transverse angular speed, rad/s | 27254.90 | 10.14 | 13.20 |
| Maximum curvature magnitude, 1/mm | 3.1661 | 0.2135 | 0.2192 |
| Ring rotational energy, source units | 316761.78 | 0.07152 | 89058.31 |

Almost all of midpoint ring98's rotational energy at that time is axial: 89058.265 of 89058.315 source units. Its first- and second-axis energy contributions are approximately 0.02235 and 0.02690. The explicit original has large contributions on all three axes.

![Axial and transverse rotation](figure3a_angular_updates/angular_components.png)

## Persistent axial spin

At the final 5.000010 s checkpoint, midpoint ring98 has maximum axial spin 6406.74 rad/s. The mean axial spin across its 40 elements is 6388.52 rad/s and the spatial standard deviation is only 7.08 rad/s. The first- and second-component maxima are 13.42 and 23.07 rad/s. The ring remains close to a planar shape and its maximum curvature is 0.2164 per mm.

The stable, predominantly axial state differs sharply from the half-step continuation, whose ring98 maximum angular-velocity component is 24.45 rad/s at 3.810005 s. This discrepancy demonstrates substantial residual dependence on the numerical treatment. It cannot be classified as a physical effect solely because it remains finite.

The midpoint intervention therefore separates two observed features: the late transverse rotational amplification is suppressed, while the earlier axial-spin growth remains. Its source is not established by this post-processing. Step-size-dependent elastic/connection integration and interaction with the spatial filters remain relevant candidates. No additional simulation was launched during this analysis.

## Global arm motion

The surface snapshots show the initial distal bend progressively unfolding, with the arm approximately straight from about 4.2 s onward. This resembles the broad behavior of the completed activation controls. Their activation differs, so visual agreement does not establish quantitative accuracy of the zero-wave case.

At 3.78 s, the central-rod position RMS difference between the original and midpoint checkpoints is only 0.01031 mm; their tip positions differ by 0.02032 mm. The midpoint/half-step central-rod RMS difference is 0.96765 mm and tip difference 0.68358 mm. Consequently, a plausible central-line trajectory can conceal a serious difference in material-frame rotational dynamics.

![Central-line comparison](figure3a_angular_updates/centerline_comparison.png)

The central-rod curvature centroid reaches approximately s/L=0.882 in the completed midpoint run, compared with 0.882 and 0.881 in full-activation and 50% controls. This is an interior squared-curvature location metric, not a direct measurement of transmission speed or a classification of bend propagation. The midpoint final callback tip position is [1.8720,175.0473,0.3558] mm.

## Saved outputs

- [Interactive centerline viewer](../runs/figure3a/dropout-gyro-midpoint-01/plots/centerline_3d.html)
- [Surface sequence](../runs/figure3a/dropout-gyro-midpoint-01/plots/surface_sequence.png)
- [Centerline three views](../runs/figure3a/dropout-gyro-midpoint-01/plots/centerline_three_views.png)
- [Curvature maps](../runs/figure3a/dropout-gyro-midpoint-01/plots/curvature_maps.png)
- [Ring and rod-energy histories](figure3a_angular_updates/dynamics.png)
- [Central curvature comparisons](figure3a_angular_updates/curvature_comparison.png)
- [Ring spatial-energy and shape comparisons](figure3a_angular_updates/ring_comparison.png)
- [Numerical metrics](figure3a_angular_updates/metrics.json) and [checkpoint geometry comparison](figure3a_angular_updates/geometry_at_3p78.json)

The callback energy sums contain individual rod energies only. They omit connection potential energies and activation work and must not be treated as a conserved energy of the whole active arm. Callback-based comparisons use nearest saved times, which are recorded in the metrics. Angular velocities are evaluated from full checkpoint states, since ring callbacks do not store omega.

`reproduction/cases/figure3a/compare_angular_updates.py` generates the comparison figures, CSVs and main metrics from saved observations and checkpoints. Common plotting tools produce the surface sequence, central-line viewer, three views and curvature maps. The diagnostic observations use the legacy two-field schema; `--rod-counts 9 180 8` supplies their verified topology without rewriting the original data.


Further investigation: [axial-spin source and torque budgets](axial_origin.md), [completed-case rotation screening](completed_rotation.md). Loose diagnostic logs are now under `reproduction/logs/figure3a/`; the [relocation index](../logs/relocation_index.json) records old paths.
