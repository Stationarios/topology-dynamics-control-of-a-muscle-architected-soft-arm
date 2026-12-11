# Figure3a: bend injection and transport

Comparison: published Figure 4A. Run from the repository root:

```powershell
.\.venv\Scripts\python.exe reproduction/cases/figure3a/run_chain.py
```

Inject runs for about 3 s and saves full restart state and sampled observations. After success, Transport loads that state and integrates about 2 additional seconds using absolute simulation time. Outputs and per-stage logs are stored in reproduction/runs/figure3a/baseline-01/. The chain requires a new run directory.

## Local stiffening-wave weakness

`run_local_weakness.py` starts two Transport runs from the existing Inject restart. In the material band s/L=0.35..0.55,traveling LM/TM wave values are scaled to 0.5 or 0. Passive mechanics and other forcing calls retain source settings. Versioned checkpoints and automatic baseline comparison are included. See [experiment log](../../reports/figure3a_local_weakness.md) for exact overwrite/threshold semantics,outputs,and metrics.

## Rotation diagnostics

`compute_dropout_diagnostic.py` continues the zero-wave checkpoint with phase tracing and versioned restart saves. `--half-step` selects the 3.6 s checkpoint and a 5e-6 s step, with the source order-5 filters applied once per two half steps. This retains their original application count per unit physical time. `--smoke-steps 4` performs a short restart check. Each invocation requires a new `--output` directory.

`audit_rotation.py` evaluates isolated angular-update and ring-filter checks from retained checkpoints. See the [rotation audit](../../reports/rotation_audit.md) for the paper equations, source correspondence, numerical findings, and remaining causal questions.

## Gyroscopic midpoint continuation

`compute_dropout_diagnostic.py --gyro-midpoint --stop-time 5.0 --output <new-run-directory>` continues the original valid 3.6 s checkpoint at dt=1e-5. It replaces only the gyroscopic part of the angular-velocity kick with an implicit midpoint solve. Translation, director updates, other angular terms, connections, materials, activation and source filter cadence retain their original algorithms. This is a partially implicit experiment, rather than a fully implicit coupled-rod solver.

The implementation is `local_weakness/angular_midpoint.py`. `test_angular_midpoint.py` checks the discrete equation with frozen non-gyroscopic forcing, isolated gyroscopic energy conservation and unchanged third-axis velocity. The runner checks diagonal axisymmetric inertia on all physical rods, verifies checkpoint arrays, records provenance hashes, and retains versioned checkpoints through completion. Dense stage tracing covers the known failure window through 3.85 s; later full-rod stage scans are spaced by 1000 steps. A checkpoint always receives a full finite-state scan before saving.

`compare_angular_updates.py` compares saved midpoint, half-step and original explicit outputs, alongside completed activation controls. See the [post-processing report](../../reports/figure3a_angular_updates.md) for figures, the interactive centerline, metrics, and the distinction between suppressed transverse instability and persistent axial spin.

`audit_axial_origin.py` reconstructs matched-phase axial torque budgets from retained checkpoints. See the [axial-spin investigation](../../reports/axial_origin.md). Shared `reproduction/common/audit_completed_rotation.py` screens completed cases without integration. Launcher logs are under `reproduction/logs/figure3a/`.

The [geometry-reaction experiment](connection_experiment/README.md) targets direct connection-driven material spin. Use --geometry-reaction with the existing diagnostic runner; source files remain separate from this experimental implementation.

