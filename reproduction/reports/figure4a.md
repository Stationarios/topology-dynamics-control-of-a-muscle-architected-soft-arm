# Figure4a experiment log

## Baseline 01

Started on 2026-12-06 (America/Denver), alongside Figure2c. Uses the original Figure4a connection parameters, activation sequence, and 5 s duration (500,000 steps). No restart input is required.

The launch sets OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, and NUMBA_NUM_THREADS to 1. Numba and Matplotlib caches use D:\octopus_sim\.cache\numba-a and D:\octopus_sim\.cache\matplotlib.

At the initial parallel check, Figure2c advanced at approximately 41 steps/s and Figure4a at 44 steps/s. Available memory was approximately 9.8 GiB. The Figure2c process ID remained 55732 after browser cleanup, and its log continued advancing.

Status: completed. Compute log: reproduction/logs/figure4a/figure4a-baseline-01.log. Outputs: reproduction/runs/figure4a/baseline-01/.

## Results

Completed 500,000 steps and reached 4.999999999895295 s. Initialization took 6.43 s; integration, serialization, and checks took 15,656.12 s (about 4 h 21 min). Position and velocity finite-value checks passed. Observations were saved and independently loaded by plot.py, which exported centerline snapshots, tip-position curves, and tip coordinates. The centerline plot shows the initially straight arm bending into a looped three-dimensional configuration. Published-figure mapping and quantitative comparison are the next analysis steps.

## Published figure mapping and visualization

The source Figure4a case corresponds to the cylindrical grasping task in published Figure 5A (paper PDF p. 8), rather than published Figure 4A. SI Table S6 associates this task family with proximal R-OM ramp activation (0.2, 0.5 s ramp) followed by LM sigmoid activation (0.3, start 1 s, tau 0.02). The source activates straight rods 4/5/6; Table S6 names LM 1/2/8, so the azimuth/index convention remains to be reconciled. The source creates a target cylinder of radius 14 mm and length 80 mm, with its axis initially along y.

Saved observations contain 197 muscle/structural rods plus the target-cylinder callback as the last history. The initial centerline-only plot omits the target. Comparison plots should include the cylinder and arm thickness, use a fixed oblique view, and show separate frames at 0, 1, 2, 3, 4, and 5 s. These are selected sampling times; published Figure 5A does not label frame times. Add an axial x-z view to inspect wrapping. Published Figure 5B provides link/writhe/twist curves for later quantitative comparison.
Grasp visualization now includes the target cylinder and an arm surface reconstructed from transverse-ring centerlines. Six snapshots use nearest saved times to 0–5 s, a fixed camera, and shared bounds. An additional x-z projection uses a thickness approximation from perimeter longitudinal rods. Outputs: plots/grasp_sequence.png (and SVG), plots/grasp_axial_projection.png.
Rendering update: arm and cylinder triangles now share one opaque Poly3DCollection with face-level depth sorting. The cylinder is subdivided along its axis and capped, so front and rear arm sections occlude the target locally rather than being sorted as separate whole objects.
