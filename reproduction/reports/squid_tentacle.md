# Reproduction experiment log

## 2026-12-06: First SquidTentacle run

### Environment

| Component | Version or setting |
| --- | --- |
| Platform | Windows x86-64 |
| Environment | uv, repository-local .venv |
| Python | 3.10.21 |
| NumPy / SciPy | 1.23.5 / 1.10.1 |
| Numba / Matplotlib | 0.57.1 / 3.7.5 |
| tqdm / imageio-ffmpeg | 4.66.5 / 0.5.1 |
| FFmpeg | 4.2.2 |
| Elastica | Bundled elastica/ directory |

### Procedure and results

1. Checked dependency versions, the Elastica import path, the SquidTentacle environment import, and FFmpeg execution. All checks passed.
2. Executed run_script.py through runpy from Cases/SquidTentacle/. Simulation duration: 0.08 s; time step: approximately 1.25e-6 s; callbacks enabled.
3. The first launch raised FileNotFoundError while writing a Numba cache with a long module and temporary filename. Setting NUMBA_CACHE_DIR=D:\octopus_sim\.cache\numba-a allowed the next launch to proceed. Matplotlib used MPLCONFIGDIR=D:\octopus_sim\.cache\matplotlib.
4. Initialization emitted SciPy OptimizeWarning: Covariance of the parameters could not be estimated.
5. Assembled masses: rings 1.6752063843473883 g; straight rods 2.279975072504609 g; helices 0.24 g; total 4.195181456851997 g. Target: 4.2 g; difference: approximately -0.115%.
6. Integration completed 63,999 steps, reaching 0.07999999999987986 s in 9 min 52 s. The position NaN check did not trigger. Initialization included Numba compilation and was not timed separately.
7. Post-processing raised FileNotFoundError for tentacle_data/tentacle_length_vs_time_exp_Kier.txt. Process exit code: 1.
8. The original entry point saves trajectories after plotting. This run's trajectories remained in memory and were released on exit. The log is Cases/SquidTentacle/baseline_run.log. The second launch overwrote the first cache-error log; its summary is recorded in step 3.

### Post-processing inputs

Post-processing reads four historical reference curves as two-column time/value files: ms and mm for length, ms and m/s for velocity. It plots these coordinates directly.

The repository lacks these four TXT files and their generation script. The .gitignore includes *.txt. Their original preparation procedure is undocumented.

The run was set to export data/squid_tentacle_test.npz, tentacle_length_vs_time_simulation.txt, and tentacle_velocity_vs_time_simulation.txt. Execution stopped at reference loading before these files were saved.

## Literature and parameter sources

### 2024 paper and supplementary material

Local copies are in original_material/.

| Location | Contents |
| --- | --- |
| SI pp. 16–17, Table S6 | Main-text muscle activation sequences |
| SI section 2.5, Table S7 | Geometry and discretization |
| SI pp. 17–19, section 2.6 / Figure S7 | Connection calibration and tapered-beam bending validation |
| SI pp. 19–20, Supplementary Text 1 / Figure S8 | Squid tentacle model, length, and velocity validation |

The squid model allocates 70% to transverse-equivalent muscles, 20% to longitudinal muscles plus the axial structure, and 10% to oblique muscles. Longitudinal and oblique tissues are passive. The club is represented by tip point masses, and passive force response is scaled by 0.5. Activation follows SI Eq. 11: af=1, q=15, ts=0 s, tramp=38 ms.

The paper's Figshare statement lists histology, MRI, and behavioral videos for octopus structure and behavior analysis. Existing cases construct the model from coded parameters and muscle-fit files.

Case-directory names are being mapped to published figures using their activation sequences and tasks.

### 1997 experimental paper

Kier & van Leeuwen, A kinematic analysis of tentacle extension in the squid Loligo pealei, J. Exp. Biol. 200, 41–53.

Kier_VanLeeuwen_1997.pdf, PDF p. 5 / printed p. 45, Figure 2 shows sequence 3: panel B is total tentacle length; the red curve in panel C is tip velocity relative to the base. Methods include high-speed filming, frame-by-frame digitization, and smoothing. Figures 5 and 6 show other sequences.

### 1997 modeling paper

Van Leeuwen & Kier, Functional design of tentacles in squid: linking sarcomere ultrastructure to gross morphological dynamics, Phil. Trans. R. Soc. B 352, 551–571.

vanLeeuwen_Kier_1997.pdf is a scanned copy:

- PDF p. 13 / printed p. 562, Figure 6: experimental kinematics.
- PDF p. 14 / printed p. 563, Table 1: model parameters.
- PDF p. 15 / printed p. 564, Figure 7: experiment/model comparisons; panel b is length and panel c is relative extension velocity.

The historical model uses 51 segments. Some physiological parameters were adjusted manually to match experimental extension velocity. The caption relates differences after 55 ms to film-analysis errors and uncertainty in muscle activation.

Both papers provide plotted curves; a complete numerical time-series table was not found. Experimental Figure 2 and model Figure 7 use different time origins. Recovery uses the coordinates in the 2024 SI Figure S8.

## Figure S8 curve recovery

recover_reference.py uses a high-resolution render of SI p. 20, manual curve anchors, and linear axis calibration. It writes four reference TXT files and a check plot to reference/.

| Coordinate | Pixel calibration |
| --- | --- |
| Time | x=167 → 0 ms; x=704 → 80 ms |
| Length | y=438 → 100 mm; y=73 → 130 mm |
| Velocity | y=970 → 0 m/s; y=647 → 2.5 m/s |

The script records the crop, anchors, and conversion formulas. Recovery follows each curve's visible range and the figure's time coordinates. Overlapping curves near the velocity peak, line width, dashed strokes, and manual selection affect extraction precision.

All four TXT files passed two-column format, finite-value, and increasing-time checks. The check plot was inspected visually. These sparse samples support approximate comparisons; precision assessment awaits denser extraction or original data.

## Separate simulation and plotting

- compute.py reuses the original model settings and saves rod callbacks, pressure histories, and plotting parameters after integration. Metadata includes versions, inputs, source hashes, runtime, termination status, and position/velocity finite-value checks.
- plot.py loads trajectories and recovered references, then exports length and velocity figures and simulation TXT files.
- Files are written through temporary files followed by rename. Samples support post-processing; resuming integration requires a full-state checkpoint.

Syntax and command-line checks passed. A three-frame synthetic trajectory passed loading, plotting, and TXT export checks; outputs are in .cache/plot-smoke-synthetic/. See the [workflow](../cases/squid_tentacle/README.md) for commands.

## 2026-12-06: Baseline rerun with separate plotting

Run directory: `../runs/squid_tentacle/baseline-01/`. Compute log: `../runs/squid_tentacle/baseline-01/compute.log`.

The run was moved into the case-based layout after completion. Existing metadata and log contents retain their original execution paths. Plotting was rerun successfully from the relocated observations using `cases/squid_tentacle/plot.py`; simulation was not repeated.

Executed from the repository root:

```powershell
.\.venv\Scripts\python.exe reproduction/cases/squid_tentacle/compute.py --output reproduction/runs/squid_tentacle/baseline-01
.\.venv\Scripts\python.exe reproduction/cases/squid_tentacle/plot.py --run reproduction/runs/squid_tentacle/baseline-01
```

The launch reused `D:\octopus_sim\.cache\numba-a` and `D:\octopus_sim\.cache\matplotlib` through environment variables. Both commands exited with code 0. The metadata records the source hashes and environment versions for this run.

| Measure | Result |
| --- | --- |
| Initialization | 4.83 s |
| Integration and observation save | 424.27 s |
| Total recorded compute time | 429.10 s |
| Steps completed | 63,999 |
| Final integration time | 0.07999999999987986 s |
| Recorded rods | 117 |
| Samples per rod | 81 |
| Sample time range | 0–79.9025 ms |
| Position and velocity finite-value check | Passed |
| Observation file size | 40,654,631 bytes |
| Initial total tentacle length | 93.0023 mm |
| Peak total tentacle length | 130.8479 mm at 59.9272 ms |
| Last sampled length | 117.4127 mm |
| Peak extension velocity | 2.2966 m/s at 41.9494 ms |
| Minimum extension velocity | -0.9158 m/s |

The integration timer includes observation serialization and the finite-value check. Sampling follows callback intervals, so the final recorded frame precedes the final integration time.

The plotting process independently loaded `observations.pickle` and exported two PNGs, two SVGs, and two simulation TXT files into `plots/`. Both PNGs were inspected. The length rise, velocity peak, and subsequent recoil follow the present-method curves in SI Figure S8. The simulated recoil differs from the historical reference curves, as shown in that figure. Reference curves are the sparse manual digitizations documented above; no error metric was calculated in this run.

