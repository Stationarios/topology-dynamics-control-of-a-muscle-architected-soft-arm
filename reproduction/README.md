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

