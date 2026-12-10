# Figure3a local activation-weakness experiment

Two transport-only runs test whether a stiffening wave carries an injected bend through a region of reduced activation. The material band is s/L in [0.35,0.55), corresponding to longitudinal elements and transverse ring indices 63-98 (36 of 180). Traveling-wave values are multiplied by 0.5 or 0. The existing baseline is the scale=1 control.

Both runs load the same original Inject state from `runs/figure3a/baseline-01/inject/restart/`, at approximately 3.00001 s, and integrate the source's additional 2 s with time step 1e-5 s and 200,000 steps. Passive material properties, geometry, connections, original preactivation/release forcings, and outside-band wave values are retained. Original Cases/Connections/elastica files are unchanged.

## Activation semantics and validation

`cases/figure3a/local_weakness/wave_mask.py` wraps only the eight traveling longitudinal-wave forcing instances and the 36 affected transverse-wave forcing instances. The source activation functions overwrite entries only above their activation thresholds, rather than adding independent activation contributions. The wrapper preserves that behavior: it scales only entries actually written by the traveling-wave function, leaving other entries untouched. Original preactivation forcing calls are retained; source overwrite precedence still applies when the traveling wave reaches the band.

An isolated scratch-array proxy identifies written entries; temporary sentinel values never enter simulation state. At eight times between 3 and 5 s, checks verify exact scale=1 equivalence and expected in-band scaling while retaining outside-band/background values. A two-step scale=0.5 integration from the saved Inject state passed. Its versioned checkpoint contains all 197 rod restart files and finite numerical arrays. Both production runs repeat their own forcing checks before integration. Metadata records original source hashes matched to the baseline, Inject restart hashes, runner hash, and wrapper hash.

## Runs and retained outputs

- `runs/figure3a/wave-weak50-01/`: scale 0.5.
- `runs/figure3a/wave-dropout-01/`: scale 0.
- `runs/figure3a/baseline-01/transport/`: original control.

Each process saves separate checkpoint directories every 30 wall-clock minutes, at absolute simulated times 3.5,4.0,4.5 s,and on completion/invalid stop. Each checkpoint includes source-format rod restart files, accumulated observations, and a validity/time record. Existing checkpoints are not overwritten. These files retain numerical states; exact arbitrary mid-Transport restart equivalence has not been validated. Original Inject-to-Transport loading follows the already used baseline workflow.

Batch progress: `reproduction/logs/figure3a/figure3a-local-weakness-batch.json`. Independent stdout/stderr logs use `figure3a-wave-weak50-01.*.log` and `figure3a-wave-dropout-01.*.log`. Numerical-library threads are limited to one per process.

## Automatic post-processing

After both computations complete,the batch exports surface sequences,interactive centerlines,and three views. It then creates `reports/figure3a_local_weakness/transport_comparison.png`, `curvature_centroid.png`, sampled CSV files,and `metrics.json`.

The comparison uses absolute transport time,discarding the initial reset callback at time zero. It plots bending-curvature magnitude,not a signed curvature component. The interior squared-curvature centroid is computed over s/L=0.05..0.95 to reduce direct boundary contamination. Maximum band curvature and final residual bending are also recorded. These summaries support later assessment of packet delay,distortion,or stalling; centroid motion alone is not proof of successful packet transmission and is not the paper's bend-speed validation.


## Completed comparison

![Transport comparison](figure3a_local_weakness/transport_comparison.png)

![Curvature location](figure3a_local_weakness/curvature_centroid.png)

- Scale 1, status completed: last valid sampled time 4.99801 s; maximum band curvature 0.06511 per mm; runtime 1.53 h.
- Scale 0.5, status completed: last valid sampled time 4.99801 s; maximum band curvature 0.06075 per mm; runtime 1.80 h.
- Scale 0, status invalid: last valid sampled time 3.78183 s; maximum band curvature 0.06071 per mm; runtime 0.67 h.

## Observed results and numerical failure

The 0.5 run completed 200,000 steps to 5.000010 s in 6,462.34 s (1.80 h). Its curvature-location trajectory and overall reaching/straightening sequence remain close to the original baseline. The maximum band bending curvature is 0.06075 per mm versus 0.06511 per mm in the baseline. Final band mean curvature is 0.000167 versus 0.000187 per mm. These observations support tolerance to this particular 50% wave-activation reduction; they do not establish general robustness or convergence of the distal oscillations visible in both runs.

The zero-wave run stopped invalid at 3.796570 s after 79,656 steps (2,424.69 s,0.67 h). The source reported NaN positions on rod 98. In this environment rod indices 0-179 are transverse rings; ring 98 is the final ring inside the weakened band,adjacent to ring 99 outside it. The terminal audit finds NaN/Inf fields on ring 98 while rings 97/99 remain finite. Their terminal activation values are 0,0,and approximately 0.1. This localizes the observed failure near an activation discontinuity,but does not establish its cause. Numerical failure must not be labeled a physiological propagation block.

A valid checkpoint at 3.500010 s remains in `wave-dropout-01/checkpoints/checkpoint-step-0050000/`; the failed terminal snapshot is in a separate directory. The 0.5 run retains checkpoints at 3.5,4,4.5,and5 s. No checkpoint was overwritten by the terminal state.

The batch's all-success gate originally skipped plots because one child failed. Post-processing has now been run for both saved outputs. The comparison explicitly marks the zero-wave trajectory as partial and shades the unavailable time interval. Partial-run final residual metrics are null,not compared as 5 s endpoints. The zero-wave curvature centroid has already passed the band before its numerical stop; centroid motion alone cannot establish packet transmission or biological task success. No rerun was started.

## Existing-state diagnosis of the zero-wave run

The saved data identify a localized bending/rotational instability at the distal edge of the zero-wave band. At the common callback time 3.781830 s,ring 98 has rotational energy 415332.60 source units,versus 4.682 in baseline and 0.283 in the 50% run. Its total bending energy is 56753.66 versus 101.52 and 182.96. Maximum curvature magnitude is 3.447 per mm versus 0.319 and 0.370. Ring 98 is the highest-rotational-energy ring in the zero-wave snapshot; it is not the maximum in either completed control. The ring also develops more out-of-plane deformation (smallest/largest singular-value ratio 0.0211 versus approximately 0.0008-0.0010),although its overall outline need not look catastrophically collapsed.

The last recorded ring98 curvature component grows from 0.668 at 3.748510 s to 1.690 at 3.765170 s and 2.803 at 3.781830 s. These component maxima differ from the full curvature-magnitude values reported above. The terminal checkpoint has finite angular-velocity components as large as 1.31e284 and internal-torque components as large as 8.63e296,alongside NaNs. Neighboring rings97/99 remain finite,with angular-velocity components of order 1e3-1e4. Terminal external force/torque buffers are zero after the normal end-step reset; they cannot be interpreted as absence of forces during the failed step.

### Comparison with rotated-cross failure

The transverse ring uses different passive coefficients from the longitudinal/helical tissue in rotated-cross. Its passive polynomial is positive at material stretches 1.5,2,2.5,3,and4,and has no large positive real zero beyond the small toe-region root near 1.0267. We therefore do not observe the same large-tension negative-extrapolation mechanism established for rotated-cross. The terminal ring98 cached geometric stretch spans 0.261-1.920,not the extreme large-stretch values in the late rotated-cross explosion. Negative force resultants in compressed portions are not themselves evidence of a faulty tension branch.

The observations are consistent with a local rotational/bending instability associated with an abrupt active-prestress change at the zero-wave boundary. This is a candidate trigger,not an established causal mechanism. Genuine local buckling,connection loading,time-step resolution,and rotation/curvature kernel behavior cannot be separated from terminal snapshots alone. The 60 Hz history leaves approximately 14.74 ms between the last callback and the stop,without phase-resolved angular state. It cannot identify the first nonfinite operation.

Figure: `figure3a_local_weakness/dropout_ring_dynamics.png`. Measurements: `dropout_ring_dynamics.json`. Script: `reproduction/cases/figure3a/analyze_dropout.py`. These measurements use the existing trajectories.

### Short-window stage diagnostic

`compute_dropout_diagnostic.py` continues the valid 3.500010 s checkpoint of `wave-dropout-01` to 3.81 s or the first detected nonfinite state. Loading restores the saved arrays and synchronizes periodic ghost entries. It does not reapply the source loader's rate constraints. All 9,259 saved numerical fields match exactly after restoration and are finite; a three-step smoke continuation completed successfully. This validates restored physical arrays, rather than proving uninterrupted-trajectory equivalence for every auxiliary connection buffer.

The production run is `reproduction/runs/figure3a/dropout-diagnostic-01`. Physical parameters and the zero-wave mask are unchanged. All rods are scanned every 100 steps; after 3.65 s, rings 62-64 and 96-100 plus rods 180-196 are scanned at each instrumented stage. The last 150 phase snapshots retain rings 97-99. A detected nonfinite value saves all rod states, the recent phase snapshots, and the event stage before stopping. Versioned restart checkpoints are scheduled at 3.6, 3.7, 3.75, 3.78, and 3.8 s. Run status and progress are recorded in its metadata and stdout/stderr logs in `reproduction/logs/figure3a/`.

The diagnostic stopped at 3.796560 s, after the kinematic/value-constraint stage. Only ring98's director array was nonfinite across the saved rod arrays. Replaying the source rotation update from the preceding finite state reproduces all 24 affected elements. The immediately preceding angular-velocity peak is 1.25496e169. Matched-phase late snapshots identify the gyroscopic contribution as the dominant internal torque during the final growth, while its third-axis component is negligible for the axisymmetric inertia. This separates late numerical amplification from the earlier axial-spin trigger.

The [rotation audit](rotation_audit.md) compares the paper and source equations, derives the isolated explicit-kick amplification, and checks the ring filter's periodic boundary handling. `dropout-halfstep-01` continued from 3.600010 s at dt=5e-6, with the original filter application frequency retained. It completed to 3.810005 s in 2891.73 s of wall time without a monitored nonfinite state. At its final checkpoint ring98's maximum angular-velocity component is 24.44845 rad/s. This establishes survival beyond the original failure time, rather than completion of the full Transport interval.

### Original-step gyroscopic midpoint experiment

`dropout-gyro-midpoint-01` starts from the same original 3.600010 s checkpoint and targets 5.0 s at the original dt=1e-5. Only the gyroscopic angular contribution changes from the explicit kick to implicit midpoint. All non-gyroscopic angular accelerations, including damping and stretch-rate terms, remain explicitly evaluated at the source force stage. Source translation, director updates, order-5 filters, and force/connection kernels retain their original algorithms. It is not the fully implicit midpoint method for the complete coupled arm.

For frozen non-gyroscopic acceleration b, the new kick solves `w_new-w_old = dt * (b + G((w_old+w_new)/2))`. Diagonal inertia with J1=J2 makes G3=0; the third-axis kick is explicit, and the two transverse components follow a direct 2x2 solve. The runner validates those inertia conditions for all 197 rods. Unused memory-block separators follow the source update.

Validation with nonzero frozen forcing gives maximum discrete-equation residual 4.44e-13. Isolated gyroscopic energy drift is 4.44e-16 and the third component remains unchanged. A four-step complete-environment smoke run passed with 9,259 checkpoint numerical fields restored identically. Validation data: `figure3a_local_weakness/angular_midpoint_validation.json`.

The production continuation completed to 5.000010 s in 5301.08 s (88.35 min), with all saved final numerical fields finite. Checkpoints are retained at 3.7, 3.75, 3.78, 3.8, 3.85, 4.0, 4.5 and 5.0 s, at completion, and every 30 wall-clock minutes. Stage tracing is dense through 3.85 s and uses full-rod scans every 1000 steps thereafter. Source and restart hashes are recorded in metadata.

Post-processing is complete: [angular-update comparison](figure3a_angular_updates.md). At 3.78 s the gyroscopic-midpoint intervention reduces ring98's maximum transverse angular speed from 27254.90 to 13.20 rad/s and maximum curvature from 3.1661 to 0.2192 per mm, while retaining maximum axial spin 6225.87 rad/s. The half-step counterpart has axial spin only 8.60 rad/s. Midpoint survives and unfolds the arm, but persistent axial spin and disagreement with the half-step run prevent a claim of quantitative accuracy. The central-line viewer, three views, surface sequence, energy/curvature histories and numerical metrics are linked in the comparison report.


Further investigation: [axial-spin source and torque budgets](axial_origin.md), [completed-case rotation screening](completed_rotation.md). Loose diagnostic logs are now under `reproduction/logs/figure3a/`; the [relocation index](../logs/relocation_index.json) records old paths.
