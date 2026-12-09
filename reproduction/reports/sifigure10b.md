# sifigure10b experiment log


## Completed run and post-processing

Run: `runs/sifigure10b/overnight-02/`. Published comparison: SI Fig. S11b. Completed 700,001 steps to 7.00001000 s in 5.72 h. Saved position and velocity values are finite.

`plots/surface_sequence.png` shows eight saved times with a fixed camera and scale, including the arm and every target callback. `centerline_three_views.png` provides XY/XZ/YZ projections; `centerline_3d.html` provides the offline orbit viewer and time slider. `object_motion.png` plots target-center coordinates and the directed cylinder-axis angle relative to its initial direction. This angle ranges from 0 to 180 degrees and measures axis reorientation. `curvature_maps.png` plots central-rod bending-curvature magnitude and signed third material curvature component along normalized material coordinate. Curvature units are 1/mm. `motion_summary.json` contains numerical measurements.

Object 1: center net displacement 0.818 mm; final axis angle 0.273 degrees. Last sampled time: 6.99931000 s (211 frames).

This case uses a global LM ramp and provides the grasping control comparison against Figure4a's traveling activation front.
