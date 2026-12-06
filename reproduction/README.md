# Reproduction workflows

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

Run commands from the repository root. Add new cases under `cases/CASE_NAME/` and store their outputs under `runs/CASE_NAME/RUN_NAME/`. Shared utilities can be added when multiple cases need them.

Paper PDFs are in `original_material/`. Extracted text and page images are in `.cache/materials/`.
