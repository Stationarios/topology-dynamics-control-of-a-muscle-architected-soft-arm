# figure4f

Run compute.py from the repository root with --output reproduction/runs/figure4f/baseline-01. Duration: 8 s. Periodic checkpoint.pickle saves every 30 minutes of wall time, retaining observations and numerical rod/cylinder state. Resume loading is not yet implemented. Generate plots with reproduction/common/plot_surfaces.py and export_centerline.py --run RUN_DIRECTORY.

## Saved-run post-processing

Run each command from the repository root:

```powershell
.\.venv\Scripts\python.exe reproduction/common/export_centerline.py --run reproduction/runs/figure4f/baseline-01
.\.venv\Scripts\python.exe reproduction/common/plot_surfaces.py --run reproduction/runs/figure4f/baseline-01
.\.venv\Scripts\python.exe reproduction/common/plot_motion.py --run reproduction/runs/figure4f/baseline-01
```

Outputs are stored in the run's `plots/` directory. The experiment log records runtime, comparison panel, and measured object motion.
