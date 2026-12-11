# Connection-reaction correction experiment

## Mechanical correction

The original geometric orientation torque can do nonzero work over a closed material-roll cycle at fixed centerlines. The experiment retains the source straight-side torque and stiffness, while applying the ring reaction as a zero-resultant four-node force couple. It removes the direct material-roll driver and retains the equal/opposite global reaction moment. It does not introduce additional damping or reset angular velocity.

[Derivation and checks](../cases/figure3a/connection_experiment/README.md). [Validation values](figure3a_connection_reaction/validation.json). Force, moment and rigid virtual-work residuals are approximately 1e-14 or smaller. The straight-side torque formula matches the source exactly in the test. This is a targeted changed connection model; full conservation under arbitrary deformation is not established.

## Short-window result

The 3.600010-3.640010 s continuation completed 4,000 steps in 150.91 wall-clock seconds, with all 9,456 numerical fields in the final checkpoint finite. It retains the previous gyroscopic-midpoint integrator, original dt=1e-5, original material/activation settings and filter cadence. The connection reaction is the sole additional model change relative to that control.

| Ring | Initial mean axial spin (rad/s) | Final mean axial spin (rad/s) | Absolute-mean reduction |
|---|---:|---:|---:|
| 1 | -1182.85 | -365.90 | 69.1% |
| 63 | -2565.26 | -697.95 | 72.8% |
| 64 | -2422.07 | -789.65 | 67.4% |
| 98 | -4.13 | 0.05 | 98.9% |

The spin histories contain elastic oscillations; the decrease is not monotonic. Ring98 ends with mean axial spin 0.047 rad/s and maximum angular-velocity component 21.92 rad/s. This short window precedes the original 3.79656 s failure and does not by itself validate the complete motion.

At the matched callback near 3.63189 s, central-line RMS displacement relative to the stored gyro-midpoint control is 0.00425 mm and tip displacement is 0.00502 mm.

![Short comparison](figure3a_connection_reaction/short_comparison.png)

[Short metrics](figure3a_connection_reaction/short_metrics.json). The raw per-ring record is `runs/figure3a/dropout-geometry-reaction-short-01/rotation_summary.jsonl`.

## Full continuation and validation results

`dropout-geometry-reaction-01` continues the same original 3.6 s checkpoint to 5.0 s with the same corrected connection and gyro-midpoint settings. It is a fresh continuation from the common checkpoint, rather than a restart of the short run. Logs are under `reproduction/logs/figure3a/dropout-geometry-reaction-01.stdout.log` and `.stderr.log`. Checkpoints and anomaly saving remain enabled.

The continuation reached 5.000010 s. All 9,456 checked numerical fields are finite, geometric stretch remains positive, and the persistent high-spin plateau is removed. The four-level time-step comparison does not establish whole-trajectory convergence. Detailed values and all-rod checks are in the full validation report.

The energy comparison panel uses the two stored callbacks in the short window. The normalized spin histories are recorded every 100 integration steps, and endpoint reductions are evaluated from the full final checkpoint.

## Full validation matrix

The main 3.6-5 s continuation is accompanied by matched-phase half-step, quarter-step and eighth-step windows. [Validation plan and progress](geometry_reaction_validation_plan.md) records their scope and automated checks. Refinement -01 runs were superseded for checkpoint/filter alignment; -02 runs are the comparisons in use.



The numerical runs have ended. [Full validation results](geometry_reaction_validation.md) provide actual completion status, residual material spin and refinement differences; completion is not by itself a precision claim.


[Complete validation and limitations](geometry_reaction_validation.md): the continued high-spin state is removed, but full trajectory convergence has not been established.
