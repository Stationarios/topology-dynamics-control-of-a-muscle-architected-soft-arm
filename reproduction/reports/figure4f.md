# figure4f baseline

Status: completed. Source duration: 8 s. Runs: reproduction/runs/figure4f/baseline-01/. Logs: reproduction/logs/figure4f/figure4f.stdout.log and .stderr.log.

Every 1800 wall-clock seconds and on an invalid-stop signal, checkpoint.pickle is atomically replaced with sampled histories and numerical array/scalar state for rods and cylinders. This supports partial-result recovery; a resume loader is not yet implemented or validated. Final observations and metadata use the existing save pipeline.


## Completed run and post-processing

Run: `runs/figure4f/baseline-01/`. Published comparison: Main Fig. 5F. Completed 800,000 steps to 8.00000000 s in 8.57 h. Saved position and velocity values are finite.

`plots/surface_sequence.png` shows eight saved times with a fixed camera and scale, including the arm and every target callback. `centerline_three_views.png` provides XY/XZ/YZ projections; `centerline_3d.html` provides the offline orbit viewer and time slider. `object_motion.png` plots target-center coordinates and the directed cylinder-axis angle relative to its initial direction. This angle ranges from 0 to 180 degrees and measures axis reorientation. `curvature_maps.png` plots central-rod bending-curvature magnitude and signed third material curvature component along normalized material coordinate. Curvature units are 1/mm. `motion_summary.json` contains numerical measurements.

Object 1: center net displacement 67.002 mm; final axis angle 157.672 degrees. Last sampled time: 7.99681000 s (961 frames).

The source run covers 8 s of the manipulation sequence. SI Table S6 contains later activation intervals extending to 14 s.
