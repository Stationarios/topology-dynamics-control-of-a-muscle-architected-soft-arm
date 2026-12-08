# figure4g baseline

Status: running. Source duration: 8 s. Runs: reproduction/runs/figure4g/baseline-01/. Logs: reproduction/figure4g.stdout.log and .stderr.log.

Every 1800 wall-clock seconds and on an invalid-stop signal, checkpoint.pickle is atomically replaced with sampled histories and numerical array/scalar state for rods and cylinders. This supports partial-result recovery; a resume loader is not yet implemented or validated. Final observations and metadata use the existing save pipeline.
