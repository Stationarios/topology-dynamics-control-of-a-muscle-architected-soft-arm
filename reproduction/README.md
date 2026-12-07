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

Run commands from the repository root. Add new cases under `cases/CASE_NAME/` and store their outputs under `runs/CASE_NAME/RUN_NAME/`. Shared utilities can be added when multiple cases need them.

Paper PDFs are in `original_material/`. Extracted text and page images are in `.cache/materials/`.
