# Figure4a experiment log

## Baseline 01

Started on 2026-12-06 (America/Denver), alongside Figure2c. Uses the original Figure4a connection parameters, activation sequence, and 5 s duration (500,000 steps). No restart input is required.

The launch sets OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, and NUMBA_NUM_THREADS to 1. Numba and Matplotlib caches use D:\octopus_sim\.cache\numba-a and D:\octopus_sim\.cache\matplotlib.

At the initial parallel check, Figure2c advanced at approximately 41 steps/s and Figure4a at 44 steps/s. Available memory was approximately 9.8 GiB. The Figure2c process ID remained 55732 after browser cleanup, and its log continued advancing.

Status: completed. Compute log: reproduction/figure4a-baseline-01.log. Outputs: reproduction/runs/figure4a/baseline-01/.

## Results

Completed 500,000 steps and reached 4.999999999895295 s. Initialization took 6.43 s; integration, serialization, and checks took 15,656.12 s (about 4 h 21 min). Position and velocity finite-value checks passed. Observations were saved and independently loaded by plot.py, which exported centerline snapshots, tip-position curves, and tip coordinates. The centerline plot shows the initially straight arm bending into a looped three-dimensional configuration. Published-figure mapping and quantitative comparison are the next analysis steps.
