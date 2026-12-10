# Completed-case rotation screening

All results use saved final states or saved rotational energies. No simulation time steps were taken. For energy-only cases, the original environment was reset to recover reference inertia after checking source hashes.

| Case | Top ring | RMS speed interval (rad/s) | Direct mean omega3, if available | Rings with RMS lower bound >1000 |
|---|---:|---:|---:|---:|
| figure2c | 21 | 524.48 to 784.13 | not stored | 0 |
| figure2e | 31 | 534.15 to 801.79 | not stored | 0 |
| figure3a | 1 | 1222.29 to 1754.16 | -1228.50 | 2 |
| figure3b | 3 | 411.17 to 600.78 | -419.17 | 0 |
| figure3c | 179 | 1.46 to 2.12 | -1.40 | 0 |
| figure4a | 33 | 706.99 to 1065.16 | not stored | 0 |
| figure4e_cross | 14 | 1154.81 to 1725.32 | not stored | 18 |
| figure4f | 36 | 536.35 to 798.40 | not stored | 0 |
| figure4g | 176 | 12.02 to 17.46 | not stored | 0 |
| figure4i | 1 | 1086.21 to 1576.23 | not stored | 1 |
| sifigure9 | 19 | 356.20 to 525.15 | not stored | 0 |
| sifigure10b | 9 | 1367.86 to 2045.82 | not stored | 12 |
| sifigure11a | 48 | 723.60 to 1091.74 | not stored | 0 |

![Screening](completed_rotation/screening.png)

Intervals follow E=0.5 sum(omega dot (J omega/e)). If a_min and a_max are the smallest and largest eigenvalues across ring elements of J/e, then sqrt(2E/(N*a_max)) <= RMS(|omega|) <= sqrt(2E/(N*a_min)). These bounds are independent of unknown rotation direction.

Direct mean omega3 describes coherent material-axis spin; RMS includes all angular components. Ring indices refer to the transverse-muscle ring list. The fixed base and muscle-activation boundaries should be inspected individually before assigning a mechanism. Comparisons span different physical tasks and durations.

The energy-only evidence supports hidden fast material rotation, but cannot prove that its mechanism matches ring98. For direction-resolved comparisons, future runs should retain omega and directors for every ring. An apparently plausible central-line trajectory does not establish reliable material rotation.

Complete records: [metrics](completed_rotation/metrics.json). Script: `reproduction/common/audit_completed_rotation.py`.

For figure3a ring 1, direct mean omega3 is -1228.50 rad/s; external axial torque divided by the summed rotational damping coefficient gives -1223.74 rad/s. This is an approximate drive/damping check, not a complete torque balance; elastic terms remain relevant.

For figure3b ring 3, direct mean omega3 is -419.17 rad/s; external axial torque divided by the summed rotational damping coefficient gives -375.53 rad/s. This is an approximate drive/damping check, not a complete torque balance; elastic terms remain relevant.

For figure3c ring 179, direct mean omega3 is -1.40 rad/s; external axial torque divided by the summed rotational damping coefficient gives 253.78 rad/s. This is an approximate drive/damping check, not a complete torque balance; elastic terms remain relevant.


Data availability: squid baseline callbacks store neither angular velocity nor rotational energy, so the saved run cannot be screened.

Original-source provenance: all 144 source-file hashes match the recorded values for each of the 14 selected runs. [Integrity records](completed_rotation/source_integrity.json). The checks use the source matching each saved run; the original simulation source files are unchanged.

The 3a baseline torque/damping prediction agrees with its direct mean spin within about 0.4%, independently supporting the connection-driven mechanism outside the failed zero-wave experiment. The 3c estimate disagrees with its small measured spin, illustrating that elastic and other restoring contributions cannot generally be neglected.
