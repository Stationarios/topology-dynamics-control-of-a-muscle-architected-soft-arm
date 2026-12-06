# Topology, dynamics, and control of a muscle-architected soft arm

[![DOI](https://zenodo.org/badge/616745369.svg)](https://zenodo.org/doi/10.5281/zenodo.13689163)

This repo aims to reproduce the work published as *Topology, dynamics and control of a muscle architected soft arm (2024)* with scripts cloned from the original repo of the authors. This project models longitudinal, transverse, and oblique muscles as Cosserat rods, coupled through connections, contact, and pressure forces.

- [Paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11474103/)
- [Cases and reference runtimes](Cases/README.md)
- [SquidTentacle workflow](reproduction/README.md)
- [Experiment log and data sources](reproduction/BASELINE_REPORT.md)

## Repository structure

| Path | Purpose |
| --- | --- |
| `Cases/*/run_script.py` | Set experiment parameters, integrate, and run post-processing |
| `Cases/*/set_environment.py` | Assemble geometry, material properties, connections, activation, and constraints |
| `Cases/arm_function.py` | Activation templates, drag, damping, boundary conditions, and callbacks |
| `Cases/post_processing.py` | Plotting and video export |
| `Connections/` | Rod connections, contact, and pressure |
| `elastica/` | Simulation engine used by the cases |
| `KnotTheory/` | Twist, writhe, and link calculations |
| `reproduction/` | Separate simulation and plotting scripts, curve recovery, and experiment records |
| `original_material/` | Local copies of papers and supplementary material |

## Environment

The original repo used `conda` for environment management, but this repo uses `uv` instead.  

Run in terminal from the repository root:

~~~powershell
uv venv --python 3.10 .venv
uv pip install --python .venv\Scripts\python.exe "numpy==1.23.5" "scipy==1.10.1" "numba==0.57.1" "matplotlib==3.7.5" "tqdm==4.66.5" "imageio-ffmpeg==0.5.1"
~~~

The environment uses the bundled Elastica engine and CPU/Numba kernels. NumPy 1.23.5 supplies the np.int and np.float aliases used by the code. The first run compiles numerical kernels.

For video export, set Matplotlib's animation.ffmpeg_path to the path returned by imageio_ffmpeg.get_ffmpeg_exe().

## Run SquidTentacle

Run these commands from the repository root:

~~~powershell
.\.venv\Scripts\python.exe reproduction/compute_squid.py --output reproduction/runs/squid-baseline-01
.\.venv\Scripts\python.exe reproduction/plot_squid.py --run reproduction/runs/squid-baseline-01
~~~

The simulation script creates a new run directory and saves sampled trajectories, pressure histories, parameters, and metadata after integration. The plotting script loads these files and produces length and velocity comparisons and curve TXT files. Run the second command again to regenerate plots.

Reference curves are manually digitized from supplementary Figure S8 and stored in reproduction/recovered_reference_s8/. Plot legends identify their source.

## Run other cases

Change to the case directory and execute run_script.py with the virtual environment's Python interpreter. Case scripts use relative data paths. Some Figure3 cases run in the order Inject → Transport.

Figure mappings are tracked in the [experiment log](reproduction/BASELINE_REPORT.md).

## Outputs

- observations.pickle: sampled trajectories for post-processing.
- metadata.json: versions, parameters, source hashes, final time, and runtime.
- plots/: figures and exported curves within each run directory.
- .cache/numba and .cache/matplotlib: local caches.

The repository's .gitignore includes NPZ, image, and log patterns. Include these outputs when archiving an experiment. As some of the scripts need txt as data input, this repo has excluded *.txt files from .gitignore.

## Current status & progress

Currently doing baseline tests to make sure the scripts work and to add and fix stuff to make things go smoothly.  
The first SquidTentacle integration completed 63,999 steps over 0.08 s in about 9 min 52 s. The original entry point then stopped while reading a missing reference TXT. Simulation and plotting now have separate entry points. Synthetic plotting checks passed; a baseline rerun with the new scripts is pending.  
Docs are also updated for more clarity.