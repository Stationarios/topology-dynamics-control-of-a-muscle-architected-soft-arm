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

Current computing slots: Figure3b and Figure3c (Inject followed by Transport). Figure4i and SIFigure9 overnight baselines are complete; their plots are stored under each run's plots directory.

Current slots: Figure4e GraspCross and GraspRotatedCross. Figure3b and Figure3c completed both stages; plots are available in each baseline-01/plots and baseline-01/transport/plots directory.

Current slots: Figure4f and Figure4g. Their runners save checkpoint.pickle every 30 minutes for partial-output recovery. Figure4e cross is complete with plots; the rotated case stopped with numerical NaNs. Remaining unattempted baselines: SIFigure10b and SIFigure11a.
