# Baseline run plan

Use two concurrent simulation slots. Assign shorter independent cases to daytime and long independent cases to overnight slots. Each case saves observations before plotting.

The repository lists 14 case groups with 18 entry scripts: Figure3a/b/c each have Inject and Transport stages, and Figure4e has two object orientations. Transport requires the corresponding Inject restart state. The separate runner must save full restart state for these chains in addition to sampled observations.

| Case group | Upstream runtime | Local planning range | Assignment |
| --- | --- | --- | --- |
| SquidTentacle | 3 min | Measured 7.2 min | Complete |
| Figure2c | 2 h | Measured 5.94 h | Complete; plots exported |
| Figure4a | 1.5 h | Measured 4.35 h | Complete; grasp plots exported |
| Figure2e | 2 h | 4–6 h | Complete via retry-03; first attempt interrupted |
| Figure3a | 1 h Inject + 1 h Transport | Measured 3.63 h | Complete; plots exported |
| Figure3b | 1 h Inject + 1 h Transport | 4–6 h total | Complete; both stages |
| Figure3c | 1 h Inject + 1 h Transport | 4–6 h total | Complete; both stages |
| Figure4e | 1.5 h listed for the group | Budget 3–4.5 h per orientation | Cross complete; rotated variants unstable |
| Figure4f | 2.5 h | 5–7.5 h | Complete; plots exported |
| Figure4g | 2.5 h | 5–7.5 h | Complete; plots exported |
| Figure4i | 3 h | 6–9 h | Complete; 8.63 h |
| SIFigure9 | 3 h | 6–9 h | Complete; 7.96 h; SI S10 |
| SIFigure10b | 2.5 h | 5–7.5 h | Complete via overnight-02 |
| SIFigure11a | 1.5 h | 3–4.5 h | Complete via overnight-02 |

Local ranges provisionally use 2–3 times the upstream timings. Update them from measured completion times. Figure4e's upstream timing does not specify whether it covers one or both orientations.

## Original dispatch order (historical)

1. Overnight slots: Figure4i and SIFigure9, using independent processes and separate stdout/stderr logs.
2. After these finish, check saved trajectories and process their figures.
3. Continue with Figure3b/c chains and Figure4e orientations during daytime.
4. Assign Figure4f/g to the next long window; return to Figure2e after the prioritized baselines.
5. Select additional parameter experiments after inspecting the baseline results.

Each slot receives a new task after its previous run is saved and checked. Figure3a Transport is automatically chained after a successful Inject stage. Other cases are dispatched separately. Published comparison targets are listed in FIGURE_MAP.md.

## Interrupted run

Figure2e baseline-01 stopped at step 557647/700001 with no traceback. Its metadata retains the last recorded integrating status; the process is absent and no observations were saved. The exit cause is undetermined. The later retry-03 completed. Overnight runs use new output directories named overnight-01; the initial short-lived launch metadata remains in baseline-01 for diagnosis.



## Retry and extension history

Figure2e retry-03 completed the original 7 s model with corrected checkpoint enumeration. Figure4e rotated half-step-01 stopped invalid near 4.167 s at dt=5e-6. The rotated comparison retains the physical parameters and 30 Hz observation sampling. Both runners retain periodic snapshots every 30 wall-clock minutes. The initial launch estimates were 6 h and 9 h respectively.

## Revised-contact comparison

Figure4e rotated revised-contact-01 used the original 1e-5 s time step and a 5 s target. The isolated revised contact module is the only model change. It saves 30-minute snapshots and local midstep diagnostics every 0.002 s from 3.8 s.

Revised-contact-01 stopped invalid at 4.181540 s. Saved final observations/checkpoint and 191 local diagnostic records; no new run queued.

Previous overnight run: Figure4e rotated stage-diagnostic-01. Versioned checkpoints; full-system stage scans from 2.5 s, per-step suspect-system stage scans from 4.1 s. Stops on first observed nonfinite field.

Previous short extensions: squid weak-proximal-01 and weak-distal-01, 19/96 transverse rings at 50% activation, original 80 ms duration and original time step. Batch performs post-processing automatically when both complete.

Squid weak-proximal-01 and weak-distal-01 completed, with automatic plots and baseline comparison. Proximal/distal peak extension decreased 12.09%/4.37%; peak velocity decreased 13.96%/5.70%. No additional squid run queued.

Previous short batch: squid half-load-normal-01,half-load-proximal-01,half-load-distal-01 running concurrently. Automatic six-run load comparison follows. All use 80 ms duration and single numerical threads.

All three squid half-load runs completed; automatic six-run comparison is available. Reduced load increases strike performance but does not narrow proximal/distal sensitivity gaps. No further squid run queued.

Previous overnight batch: figure3a wave-weak50-01 and wave-dropout-01. Both run source Transport for 2 additional simulated seconds at 1e-5 s,from the common Inject state. Separate checkpoint directories retained every 30 wall minutes and at 3.5/4/4.5 s. Squid follow-ups deferred until the user returns.

Figure3a weakness batch finished: scale 0.5 completed to 5 s; scale 0 stopped invalid at 3.79657 s on ring98 (band boundary). Valid 3.5 s checkpoint retained. Both full/partial trajectories have post-processing and a labeled baseline comparison; no rerun queued.

Stage-diagnostic-01 stopped as designed at 4.181530 s on rod195 directors,one step before the earlier position-only stop. Offline replay localizes NaN generation to rotation-norm overflow; negative large-stretch passive-law extrapolation is confirmed as a late amplifier. Earlier trigger remains open. No rotated job is currently queued.

## Current diagnostic status

All simulation launches listed above have ended. The Figure3a zero-wave half-step continuation completed to 3.810005 s; the original-step gyroscopic-midpoint continuation completed to 5.000010 s. Post-processing shows suppressed transverse instability but persistent axial spin in the midpoint run. The subsequent geometry-reaction continuation is listed below.

[Axial-spin investigation](reports/axial_origin.md) localizes the sustained connection torque. [Completed-case screening](reports/completed_rotation.md) checks thirteen original completed branches without advancing any simulation; squid's older callbacks do not store rotational energy. [Logs](logs/README.md) are grouped by case, including the historical scheduling records.


Figure3a connection-reaction experiment: the four-node geometric reaction passed algebraic checks and a 40 ms complete-model test with reduced pre-existing spin. The full 3.6-5 s continuation and three time-step controls completed. The source-driven high-spin plateau is removed; quantitative whole-trajectory convergence is not established. [Validation results](reports/geometry_reaction_validation.md). [Experiment record](reports/figure3a_connection_reaction.md).
