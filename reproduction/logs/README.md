# Compute and launcher logs

Loose logs and batch/launch records are grouped by case. File names retain the original case and run identifiers. `relocation_index.json` maps every old path to its new path and records the original SHA-256 and byte count. Logs already inside an individual run, such as stage `inject.log`, `transport.log` and `compute.log`, remain with that run.

Recent Figure3a diagnostic logs are under `figure3a/`: `dropout-diagnostic-01.*.log`, `dropout-halfstep-01.*.log` and `dropout-gyro-midpoint-01.*.log`. Batch dispatchers write future logs and state JSON to their case folder here.

The historical one-shot handoff script is `../common/overnight_handoff.ps1`; its execution records are under `scheduling/`. Its timestamps describe the recorded overnight run.
