# Figure3a experiment log

Baseline 01 started after Figure2c completed, alongside Figure2e. Comparison: published Figure 4A, initial bend formation followed by a longitudinal/transverse stiffening wave.

Inject uses the original 3 s duration and saves full restart state. Transport is chained after successful injection and adds about 2 s from the loaded time. Each stage saves observations, metadata, restart files, and a log.

Status: completed, both stages saved and post-processed. Outputs: reproduction/runs/figure3a/baseline-01/. Numerical-library threads were limited to one.
Both stages completed: Inject reached 3.00001 s in 7563.86 s; Transport reached 5.00001 s in 5511.54 s. Post-processing exports x-y bend snapshots, bending-curvature magnitude versus material coordinate and time, and an offline centerline viewer for Transport. The reset-time callback recorded before loading the restart is excluded from the combined stage plots.
