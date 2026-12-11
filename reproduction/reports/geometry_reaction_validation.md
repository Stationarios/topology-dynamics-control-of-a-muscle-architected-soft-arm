# Geometry-reaction validation

## Full interval

| Run | Numerical status | Reached time (s) | Wall time (min) |
|---|---|---:|---:|
| coarse | completed | 5.00001000 | 128.92 |
| half | completed | 3.81001000 | 87.83 |
| quarter | completed | 3.64001000 | 40.30 |
| eighth | completed | 3.64001000 | 21.88 |

Final saved fields checked: 9456; nonfinite fields: 0. Stretch range across rods: [0.8066386792317727, 1.0404064822377626]. Maximum director orthogonality error: 2.181e-11. Maximum determinant error: 1.714e-11. Smallest reaction-geometry det(M)/trace(M)^3: 3.122e-02.

## Final material spin

| Ring | Gyro-midpoint control mean omega3 | Geometric-reaction mean omega3 |
|---|---:|---:|
| 1 | -1162.8042 | -0.0005 |
| 63 | -2560.8036 | 0.0479 |
| 64 | -2531.3124 | -0.0654 |
| 97 | 1.4221 | 0.1122 |
| 98 | 6388.5213 | 0.0038 |
| 99 | 0.3932 | -0.0126 |

![Spin histories](figure3a_connection_reaction/full_validation/spin_histories.png)

## Time-step refinement

The 0.04 s comparison uses dt=1e-5, 5e-6, 2.5e-6 and 1.25e-6 with common start state and matched end time/filter-application phase. The half-step run additionally covers the original failure window. Filter counts per physical time are retained; within-interval filter/force splitting differs. These are continuation checks from a stored state, not a convergence proof from the original undeformed initial condition.

| Quantity | Coarse-half difference | Half-quarter difference | Ratio |
|---|---:|---:|---:|
| all_node_position_rms_mm | 0.141622 | 0.128932 | 1.0984268307759497 |
| central_position_rms_mm | 0.12664 | 0.105606 | 1.1991775842886647 |
| world_angular_velocity_rms_difference | 71.3469 | 71.0745 | 1.0038332344332177 |
| director_angle_rms_rad | 0.283537 | 0.218331 | 1.2986572262770901 |
| rod_rotational_energy_relative_difference | 0.218609 | 0.170596 | 1.2814392688832703 |

Additional quarter-eighth differences: {"all_node_position_rms_mm": 0.14358512448132787, "central_position_rms_mm": 0.13194405181157084, "world_angular_velocity_rms_difference": 14.770559030138088, "director_angle_rms_rad": 0.1358810718135049, "rod_rotational_energy_relative_difference": 0.13080398902877408}

Half-quarter / quarter-eighth ratios: {"all_node_position_rms_mm": 0.8979476295737615, "central_position_rms_mm": 0.800382237354018, "world_angular_velocity_rms_difference": 4.811900919831826, "director_angle_rms_rad": 1.606780489386938, "rod_rotational_energy_relative_difference": 1.3042143414710363}

## Interpretation and scope

The source torque law on the straight side is retained. The ring reaction is applied through a zero-resultant nodal force couple; no additional damping or initial-velocity reset is used. Algebraic force/moment and rigid virtual-work checks are in the experiment record. The fixed-centerline material-roll cycle no longer receives direct reaction work.

A completed, finite, step-refined continuation supports this targeted correction. It does not establish a conservative potential for arbitrary reference-node deformation, or validate every case against physical experiments. Rod-energy sums are not a conserved system energy because activation, damping, constraints and connection potentials contribute. A failed refinement trend or residual high-spin state should be reported rather than concealed by numerical completion.

[Complete numerical records](figure3a_connection_reaction/full_validation/metrics.json). [Implementation and assumptions](../cases/figure3a/connection_experiment/README.md).

[Interactive central line](../runs/figure3a/dropout-geometry-reaction-01/plots/centerline_3d.html). [Surface sequence](../runs/figure3a/dropout-geometry-reaction-01/plots/surface_sequence.png).

## Final interpretation

All four validation runs completed. The fixed-centerline connection contribution to material-roll work is removed by construction and the force/moment/virtual-work checks pass. The complete continuation no longer sustains the original high-spin state. This supports the targeted reaction correction.

Across all 197 rods at the final checkpoint, the largest absolute mean spin projected onto the actual endpoint centerline tangent is 5.78151 rad/s, and the largest within-rod RMS tangent spin is 68.362 rad/s. This check includes straight and helical rods, not just the previously problematic rings. [Full all-rod audit](figure3a_connection_reaction/full_validation/all_rods_final.json).

The minimum third-director / actual-tangent cosine across all rods is 0.97604874; the cached constitutive material-stretch range is [0.8062889575991831, 1.0403940838447063], and maximum shear-strain magnitude is 0.205093. These checks complement positive geometric stretch and director orthogonality.

At the final stored callback, the central line differs from the old gyro-only control by RMS 0.813811 mm; maximum sampled RMS difference is 1.19846 mm. That control is not a physical ground-truth trajectory.

The complete trajectory precision check is not passed: the central-position differences for successive step pairs are 0.12664, 0.105606, 0.131944 mm, which are not monotonically decreasing. Internal angular-state and energy differences also remain material. The four-level check therefore does not establish a quantitative converged trajectory. The mechanistic removal of direct self-spin driving and the observed disappearance of the high-spin plateau must not be expanded into a claim that every dynamical quantity is accurate.

![Validation summary](figure3a_connection_reaction/full_validation/validation_summary.png)

The next use of these results is as an isolated, reproducible correction experiment and diagnosis of the source connection, with precision limits stated. Further quantitative biological or force-contribution conclusions require additional numerical/model validation.
