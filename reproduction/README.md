# Reproduction workflows

[Baseline run plan](RUN_PLAN.md)

[Source cases and published figures](FIGURE_MAP.md)

Each case keeps its simulation, plotting, and reference tools together. Each run has its own data, metadata, log, and plots.

```text
reproduction/
  cases/
    squid_tentacle/
      compute.py
      plot.py
      recover_reference.py
      reference/
      README.md
  runs/
    squid_tentacle/
      baseline-01/
        observations.pickle
        metadata.json
        compute.log
        plots/
  reports/
    squid_tentacle.md
```

- [SquidTentacle workflow](cases/squid_tentacle/README.md)
- [SquidTentacle experiment log](reports/squid_tentacle.md)
- [Figure2c workflow](cases/figure2c/README.md)
- [Figure2c experiment log](reports/figure2c.md)
- [Figure4a workflow](cases/figure4a/README.md)
- [Figure4a experiment log](reports/figure4a.md)
- [Figure2e workflow](cases/figure2e/README.md)
- [Figure2e experiment log](reports/figure2e.md)
- [Figure3a workflow](cases/figure3a/README.md)
- [Figure3a experiment log](reports/figure3a.md)
- [Figure4i overnight log](reports/figure4i.md)
- [SIFigure9 overnight log](reports/sifigure9.md)

Run commands from the repository root. Add new cases under `cases/CASE_NAME/` and store their outputs under `runs/CASE_NAME/RUN_NAME/`. Shared utilities can be added when multiple cases need them.

Paper PDFs are in `original_material/`. Extracted text and page images are in `.cache/materials/`.

## Interactive centerlines

Export a standalone HTML viewer and XY/XZ/YZ views from a saved run:

```powershell
.\.venv\Scripts\python.exe reproduction/common/export_centerline.py --run reproduction/runs/figure2c/baseline-01
```

Open `plots/centerline_3d.html` in a browser. Drag to rotate, scroll to zoom, and use the time slider to select a saved frame. The overlay option shows seven snapshots. The viewer contains its data and works offline. `plots/centerline_three_views.png` provides static orthographic views. Both outputs display the arm centerline.

## Run status

Figure4f, Figure4g, SIFigure10b, and SIFigure11a have completed. Their run directories contain surface sequences, interactive centerlines, three views, object-motion curves, and curvature maps. Figure2e retry-03 completed; Figure4e rotated half-step-01 stopped with numerical instability near 4.167 s. Both have saved-trajectory plots and updated experiment logs.

- [figure4f: Main Fig. 5F](reports/figure4f.md)
- [figure4g: Main Fig. 5G-H](reports/figure4g.md)
- [sifigure10b: SI Fig. S11b](reports/sifigure10b.md)
- [sifigure11a: SI Fig. S12](reports/sifigure11a.md)

Figure4e rotated revised-contact-01 stopped with NaNs at 4.181540 s using the isolated revised contact module at the original time step. Saved observations and local diagnostics are available. See [experiment log](reports/figure4e_rotated.md) and [revised contact workflow](cases/figure4e_rotated/contact_experiment/README.md).


Figure4e rotated stage-diagnostic-01 stopped at the first observed nonfinite field. Rotation overflow and passive-law extrapolation are documented; checkpoint versions are retained. Details: [experiment log](reports/figure4e_rotated.md).

## Illustrated paper comparison

The cross-case illustrated audit is in [comparison_report.pdf](reports/comparison/comparison_report.pdf) and the self-contained [HTML report](reports/comparison/comparison_report.html). It pairs published main/SI panels with saved reproduction figures and separates numerical completion, qualitative agreement, missing quantitative measures, and task-level mismatches. The final page proposes three small extensions with controls, metrics, and measured-cost estimates. The original proposals are followed by completed extension records below.


Squid local activation-weakness experiment: proximal and distal treatments completed. The three-run comparison with the baseline is available. See [experiment log](reports/squid_local_weakness.md).


Completed squid extension: three half-load runs (normal/proximal/distal activation) at 0.9 g club mass, preserving geometry and stalk mass. Six-run comparison and interpretation are available. [Experiment log](reports/squid_half_load.md).


Half-load force-ledger analysis identifies a passive terminal compression/tension response associated with activation location. Force balance checks and constitutive reconstruction are documented in the [half-load experiment log](reports/squid_half_load.md).

Figure3a local stiffening-wave weakness: scale 0.5 completed; scale 0 stopped invalid near 3.797 s. Full/partial trajectory plots and the baseline comparison are available. [Experiment log](reports/figure3a_local_weakness.md).



## Rotation diagnostics and completed-case screening

- [Angular-update comparison](reports/figure3a_angular_updates.md): original, half-step and gyroscopic-midpoint continuations; figures and interactive centerlines.
- [Axial-spin source](reports/axial_origin.md): matched-phase torque reconstruction, connection drive, damping balance and frozen-geometry restoring capacity.
- [Completed-case rotation screen](reports/completed_rotation.md): thirteen branches inspected using direct final-state angular velocities or rigorous rotational-energy bounds; squid baseline is unavailable because its callbacks omit rotational energy.
- [Minimal rotation laboratory](minimal_models/rotation/index.html): adjustable reduced equation with Chinese explanatory text, analytic solution and two numerical methods.

Loose launcher stdout/stderr logs, batch-state JSON and launch records are stored under `logs/CASE/`. [Log index](logs/README.md) documents the layout and the relocation manifest. Figure3a's recent progress logs are `logs/figure3a/dropout-diagnostic-01.*.log`, `dropout-halfstep-01.*.log` and `dropout-gyro-midpoint-01.*.log`. Existing per-run compute and chain-stage logs remain within their run directories. Shared batch dispatchers write to the case log folder. The historical one-shot handoff script is `common/overnight_handoff.ps1`.


Figure3a connection-reaction experiment: the four-node geometric reaction passed algebraic checks and a 40 ms complete-model test with reduced pre-existing spin. The full 3.6-5 s continuation and three time-step controls completed. The source-driven high-spin plateau is removed; quantitative whole-trajectory convergence is not established. [Validation results](reports/geometry_reaction_validation.md). [Experiment record](reports/figure3a_connection_reaction.md).
