# Figure4a baseline

This case runs the original Figure4a model for 5 s and saves sampled trajectories before plotting.

```powershell
.\.venv\Scripts\python.exe reproduction/cases/figure4a/compute.py --output reproduction/runs/figure4a/baseline-01
.\.venv\Scripts\python.exe reproduction/cases/figure4a/plot.py --run reproduction/runs/figure4a/baseline-01
```

Run from the repository root. Plotting exports centerline snapshots and tip coordinates. Case identifiers follow the source directories.
