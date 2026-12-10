# figure4i experiment log

Status: completed. Run: reproduction/runs/figure4i/overnight-01/.

{
  "reached_time": 9.000006400407475,
  "completed_steps": 918368,
  "position_velocity_finite": true,
  "total_seconds": 31063.143014199974
}

Post-processing: offline centerline viewer, orthographic views, and fixed-view surface snapshots.

## Task-level comparison against Fig. 6A

Numerical completion does not establish successful object retrieval. The final saved target center is displaced only 2.71967 mm from its initial center. At the last callback (8.999046 s), the minimum physical node-segment/cylinder-axis distance minus target radius and local helical-rod radius is +58.28799 mm across all eight helices. The target is the final cylinder callback, consistent with the source cylinder append order (two fixed obstacles, then target). The target is released at 4 s in the source. The final scene is therefore separated and does not reproduce the published extraction outcome. The earlier obstacle-reaching sequence is still available for qualitative comparison.

This static check uses a capsule-style segment/radius gap on the actual node intervals; it is a geometric separation measure, not reconstructed contact force or grasp strength. Companion measurements for Figure4f and Figure4g have final gaps -0.43617 and -0.41492 mm and center displacements 67.0020 and 62.5872 mm. Results are stored in `comparison/target_motion_checks.json`; see page 5 of the illustrated comparison report.
