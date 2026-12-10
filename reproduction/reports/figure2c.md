# Figure2c experiment log

## Baseline 01

Started on 2026-12-06 (America/Denver). The run uses the source case identifier Figure2c, a 7 s duration, and the original connection and activation parameters. Muscle-fit inputs are Cases/octopus_longitudinal_muscles_fit.npz and Cases/octopus_transverse_muscles_fit.npz.

The separate compute entry point saves sampled rod and pressure histories before plotting. Initialization and integration use the existing Numba cache at D:\octopus_sim\.cache\numba-a. Source hashes and package versions are recorded in runs/figure2c/baseline-01/metadata.json.

Assembly printed ring mass 5.863405141933309 g, straight-rod mass 24.61149041884716 g, and helical mass 7.2504816852198815 g. Total mass is 37.72537724600035 g versus the printed target 34.52610326295182 g (approximately +9.3%). Geometry and density settings require follow-up comparison with the supplementary parameters.

Status: completed. Compute log: reproduction/logs/figure2c/figure2c-baseline-01.log. Comparison target: published Figure 3C, uniform-actuation sequence family.

Completed 700,001 steps, reaching 7.0000099998195795 s. Total recorded compute time: 21,378.19 s (5.94 h). All saved position and velocity values passed finite checks. The observation file contains 197 rods and 211 samples per rod. Independent plotting exported centerline snapshots, tip-position curves, and eight fixed-view surface frames from 0 to 7 s. A perimeter longitudinal-rod marker is included for orientation. The sequence progresses from a straight arm through bending into coiling; comparison target is main Figure 3C.
