# SquidTentacle simulation and plotting

Run the following commands from the repository root using the .venv environment.

## Compute

~~~powershell
.\.venv\Scripts\python.exe reproduction/cases/squid_tentacle/compute.py --output reproduction/runs/squid_tentacle/baseline-01
~~~

--output specifies a new run directory. The script simulates 0.08 s using the original case's connection parameters and activation settings, then saves:

| File | Contents |
| --- | --- |
| observations.pickle | Sampled callbacks for all rods, pressure histories, and plotting parameters |
| metadata.json | Python and package versions, inputs, source SHA256 hashes, status, final time, and runtime |

Trajectory data is written to a temporary file and renamed after writing. These samples support repeated post-processing; resuming integration requires a separate full-state checkpoint.

## Plot

~~~powershell
.\.venv\Scripts\python.exe reproduction/cases/squid_tentacle/plot.py --run reproduction/runs/squid_tentacle/baseline-01
~~~

The script loads saved trajectories and reference curves, then exports length and velocity comparisons and two-column simulation TXT files to the run's plots/ directory.

- --output PATH selects a plotting output directory.
- --reference PATH selects the reference directory. The current script checks for the APPROXIMATE provenance marker.
- Saved callbacks can also be used to generate videos.

## Reference curves

recover_reference.py converts manual pixel anchors from supplementary Figure S8 on page 20 into data coordinates and writes reference/:

~~~powershell
.\.venv\Scripts\python.exe reproduction/cases/squid_tentacle/recover_reference.py
~~~

Each file contains two whitespace-separated columns:

| File | First column | Second column |
| --- | --- | --- |
| tentacle_length_vs_time_exp_Kier.txt | Time, ms | Experimental total tentacle length, mm |
| tentacle_length_vs_time_sim_Kier.txt | Time, ms | Historical model total tentacle length, mm |
| tentacle_velocity_vs_time_exp_Kier.txt | Time, ms | Experimental extension velocity relative to the base, m/s |
| tentacle_velocity_vs_time_sim_Kier.txt | Time, ms | Historical model extension velocity relative to the base, m/s |

The recovered curves use the figure's time coordinates and sparse manual anchors for approximate comparison. The script stores axis calibration and all anchors. recovery_check.png shows the extracted curves.

## Execution record

Syntax, command-line help, and plotting with a three-frame synthetic trajectory have been checked. Synthetic outputs are in .cache/plot-smoke-synthetic/. The baseline in ../../runs/squid_tentacle/baseline-01 completed integration, trajectory saving, and independent plotting. Recorded compute time was 429.10 s.

See the [experiment log](../../reports/squid_tentacle.md) for parameters, errors, and literature sources.


## Local activation-weakness experiment

Run `run_local_weakness.py` to dispatch independent proximal/distal treatments and create comparison plots after both finish. `compute_local_weakness.py --region proximal|distal --output RUN` changes only the original ring activation amplitudes: 19 of 96 rings are scaled by 0.5. Versioned numerical/trajectory snapshots are saved at 40 ms,60 ms,and completion. See [experiment log](../../reports/squid_local_weakness.md) for definitions and outputs. `compare_local_weakness.py` compares both treatments with baseline-01.

## Club-load control

`run_half_load.py` dispatches normal/proximal/distal activation runs with a 0.9 g club load. The isolated environment copy preserves stalk mass,geometry,and the original 39.8593 mm club length. Results and comparison definitions are in [half-load experiment log](../../reports/squid_half_load.md). `compare_half_load.py` compares these three runs with their existing 1.8 g counterparts. A feature-level force/impulse ledger supplements the standard observations.


## Activation dose and spatial allocation

`run_activation_profiles.py` runs five original-load (1.8 g) profiles, at most two concurrently, then exports comparison plots, sampled curves and pressure-force work. `--smoke` checks each profile with three steps. `compute_activation_profiles.py --profile PROFILE --output RUN` runs one profile. Profiles `proximal75` and `distal75` set the corresponding 19-ring block to 75% and keep the remaining rings at 100%. `uniform75` sets all rings to 75%. `favor_proximal` and `favor_distal` use 75% in the middle 58 rings and 100%/50% or 50%/100% in the 19-ring end blocks. The last three profiles each sum to 72 activation-amplitude units. Original physics, activation timing and numerical updates are retained. Snapshots are saved at 40 ms, 60 ms and completion. Logs and batch progress are in `reproduction/logs/squid_tentacle/activation-profiles-batch.json`.
