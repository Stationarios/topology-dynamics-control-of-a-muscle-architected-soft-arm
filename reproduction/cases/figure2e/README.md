# Figure2e baseline

Run from the repository root:

```powershell
.\.venv\Scripts\python.exe reproduction/cases/figure2e/compute.py --output reproduction/runs/figure2e/baseline-01
.\.venv\Scripts\python.exe reproduction/cases/figure2e/plot.py --run reproduction/runs/figure2e/baseline-01
```

The computation uses the original Figure2e environment, activation settings, connection parameters, and 7 s duration. It saves observations before plotting. The plot script exports centerline snapshots and tip coordinates.
