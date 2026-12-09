# Baseline run plan

Use two concurrent simulation slots. Assign shorter independent cases to daytime and long independent cases to overnight slots. Each case saves observations before plotting.

The repository lists 14 case groups with 18 entry scripts: Figure3a/b/c each have Inject and Transport stages, and Figure4e has two object orientations. Transport requires the corresponding Inject restart state. The separate runner must save full restart state for these chains in addition to sampled observations.

| Case group | Upstream runtime | Local planning range | Assignment |
| --- | --- | --- | --- |
| SquidTentacle | 3 min | Measured 7.2 min | Complete |
| Figure2c | 2 h | Measured 5.94 h | Complete; plots exported |
| Figure4a | 1.5 h | Measured 4.35 h | Complete; grasp plots exported |
| Figure2e | 2 h | 4–6 h | Interrupted at 79.66%; rerun deferred |
| Figure3a | 1 h Inject + 1 h Transport | Measured 3.63 h | Complete; plots exported |
| Figure3b | 1 h Inject + 1 h Transport | 4–6 h total | Complete; both stages |
| Figure3c | 1 h Inject + 1 h Transport | 4–6 h total | Complete; both stages |
| Figure4e | 1.5 h listed for the group | Budget 3–4.5 h per orientation | Cross complete; rotated invalid at 83.47% |
| Figure4f | 2.5 h | 5–7.5 h | Running |
| Figure4g | 2.5 h | 5–7.5 h | Running |
| Figure4i | 3 h | 6–9 h | Complete; 8.63 h |
| SIFigure9 | 3 h | 6–9 h | Complete; 7.96 h; SI S10 |
| SIFigure10b | 2.5 h | 5–7.5 h | Overnight or later batch |
| SIFigure11a | 1.5 h | 3–4.5 h | Daytime or later batch |

Local ranges provisionally use 2–3 times the upstream timings. Update them from measured completion times. Figure4e's upstream timing does not specify whether it covers one or both orientations.

## Dispatch order

1. Overnight slots: Figure4i and SIFigure9, using independent processes and separate stdout/stderr logs.
2. After these finish, check saved trajectories and process their figures.
3. Continue with Figure3b/c chains and Figure4e orientations during daytime.
4. Assign Figure4f/g to the next long window; return to Figure2e after the prioritized baselines.
5. Select additional parameter experiments after inspecting the baseline results.

Each slot receives a new task after its previous run is saved and checked. Figure3a Transport is automatically chained after a successful Inject stage. Other cases are dispatched separately. Published comparison targets are listed in FIGURE_MAP.md.

## Interrupted run

Figure2e baseline-01 stopped at step 557647/700001 with no traceback. Its metadata retains the last recorded integrating status; the process is absent and no observations were saved. The exit cause is undetermined. The rerun is deferred. Overnight runs use new output directories named overnight-01; the initial short-lived launch metadata remains in baseline-01 for diagnosis.



## Active retries

Figure2e retry-03 is integrating with the original 7 s model and corrected checkpoint enumeration. Figure4e rotated half-step-01 is integrating for 5 s with a 5e-6 s integration step (1,000,000 steps). The rotated comparison retains the physical parameters and 30 Hz observation sampling. Both runners save periodic snapshots every 30 wall-clock minutes. Initial throughput is approximately 31 steps/s per process; initial remaining estimates are 6 h and 9 h respectively.

## Revised-contact comparison

Figure4e rotated revised-contact-01 is running at the original 1e-5 s time step for 5 s. The isolated revised contact module is the only model change. It saves 30-minute snapshots and local midstep diagnostics every 0.002 s from 3.8 s.

Revised-contact-01 stopped invalid at 4.181540 s. Saved final observations/checkpoint and 191 local diagnostic records; no new run queued.
