# Figure3a: bend injection and transport

Comparison: published Figure 4A. Run from the repository root:

```powershell
.\.venv\Scripts\python.exe reproduction/cases/figure3a/run_chain.py
```

Inject runs for about 3 s and saves full restart state and sampled observations. After success, Transport loads that state and integrates about 2 additional seconds using absolute simulation time. Outputs and per-stage logs are stored in reproduction/runs/figure3a/baseline-01/. The chain requires a new run directory.
