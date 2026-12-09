# sifigure11a

## Saved-run post-processing

Run each command from the repository root:

```powershell
.\.venv\Scripts\python.exe reproduction/common/export_centerline.py --run reproduction/runs/sifigure11a/overnight-02
.\.venv\Scripts\python.exe reproduction/common/plot_surfaces.py --run reproduction/runs/sifigure11a/overnight-02
.\.venv\Scripts\python.exe reproduction/common/plot_motion.py --run reproduction/runs/sifigure11a/overnight-02
```

Outputs are stored in the run's `plots/` directory. The experiment log records runtime, comparison panel, and measured object motion.
