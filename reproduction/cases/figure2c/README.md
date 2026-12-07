# Figure2c baseline

This case uses the original Figure2c geometry and activation sequence over 7 s with a time step of 1e-5 s. It assembles longitudinal, transverse-equivalent, and opposing helical muscle groups.

Run from the repository root:

```powershell
.\.venv\Scripts\python.exe reproduction/cases/figure2c/compute.py --output reproduction/runs/figure2c/baseline-01
.\.venv\Scripts\python.exe reproduction/cases/figure2c/plot.py --run reproduction/runs/figure2c/baseline-01
```

Computation saves rod and pressure callbacks plus run metadata before plotting. Plotting exports centerline snapshots and tip coordinates. Source directory names are used as case identifiers; the final paper figure mapping is tracked in the report.
