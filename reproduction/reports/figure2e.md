# Figure2e experiment log

Baseline 01 started after Figure4a completed, while Figure2c continued. The run uses the original Figure2e parameters and 7 s duration. The launcher limits numerical-library threads to one and reuses D:\octopus_sim\.cache\numba-a.

Status: interrupted at 79.66%; rerun deferred. Log: reproduction/figure2e-baseline-01.log. Run metadata: reproduction/runs/figure2e/baseline-01/.
Process disappeared at step 557647/700001 (79.66%). The log contains no Python traceback. Metadata remains integrating; no observation file was saved. Cause undetermined. Rerun deferred in favor of overnight cases.

Overnight-02 failed after 56311 integration steps at the first 30-minute checkpoint. Cause: the reproduction runner assumed Environment.cylinder_list exists; Figure2e has no such attribute. This is a wrapper error, not a numerical instability. No trajectory checkpoint was saved. Checkpoint enumeration now treats absent cylinder lists as empty. The previous baseline-01 process disappearance remains a separate unresolved event. No new simulation was launched during this repair.
Retry-03 launched with the corrected optional-cylinder checkpoint enumeration and 30-minute periodic saves. Original 7 s model and integration step retained.
