# sifigure11a experiment log


## Completed run and post-processing

Run: `runs/sifigure11a/overnight-02/`. Published comparison: SI Fig. S12. Completed 500,000 steps to 5.00000000 s in 4.10 h. Saved position and velocity values are finite.

`plots/surface_sequence.png` shows eight saved times with a fixed camera and scale, including the arm and every target callback. `centerline_three_views.png` provides XY/XZ/YZ projections; `centerline_3d.html` provides the offline orbit viewer and time slider. `object_motion.png` plots target-center coordinates and the directed cylinder-axis angle relative to its initial direction. This angle ranges from 0 to 180 degrees and measures axis reorientation. `curvature_maps.png` plots central-rod bending-curvature magnitude and signed third material curvature component along normalized material coordinate. Curvature units are 1/mm. `motion_summary.json` contains numerical measurements.

Object 1: center net displacement 0.320 mm; final axis angle 0.097 degrees. Last sampled time: 4.99951000 s (151 frames).

This source control sets both friction and contact velocity damping to zero relative to Figure4a.
