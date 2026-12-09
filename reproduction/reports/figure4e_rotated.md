# figure4e_rotated experiment log

Status: invalid, numerical NaN detected at 4.17371 s (417,371 / 500,000 steps). Source case: Cases/Figure4e/GraspRotatedCross/. Comparison: published Figure 5E. Original 5 s duration and activation settings. Outputs: reproduction/runs/figure4e_rotated/baseline-01/. Standard output/error: reproduction/figure4e_rotated.stdout.log and .stderr.log. Numerical-library threads limited to one.

The environment reported NaN positions for rod indices 195 and 196. The compute wrapper then saved observations and raised RuntimeError to mark the run invalid. Recorded runtime was 17,630.81 s. observations.pickle contains 403,076,769 bytes, covering sampled times through 4.16626 s. Sampled position/velocity checks passed because the terminal NaN state occurred between callbacks. The full terminal state was not saved. This failure is distinct from Figure2e's unexplained process disappearance. No rerun or model modification was performed during diagnosis.

Source audit: all recorded Cases/Connections/elastica file hashes match the launch snapshot. No model-source edits occurred during the run. The separate compute entry point uses the source Environment, 5 s duration, and original connection scales. NaN-triggered observation saving belongs to the reproduction wrapper.

Late-stage samples show persistent high-frequency velocity changes rather than a single final spike. At 4.16626 s, helical rod 195 reaches stretch ratio 1.57764 and curvature component magnitude 1.70949 per mm; its curvature magnitude rises from 0.806 at 3.99961 s. Rod 196 remains near maximum stretch 1.133 but shows strong velocity fluctuations. Contact between helical rods and objects uses ExternalContactForMemoryBlock with k=100, nu=1. No friction force is enabled in that block. These observations suggest a localized mechanical/numerical instability; they do not isolate contact, constitutive response, or timestep as its cause. Diagnostic samples and plot are stored alongside this report.

## Spatial diagnosis from saved samples
At 4.16626 s, curvature-norm maxima occur at Voronoi indices 312 (rod 195, 1.87092/mm) and 318 (rod 196, 1.33037/mm). Their locations are near one another and near object callback 197. Ideal finite-cylinder signed distances of these rod centerline nodes are -1.01687 mm and +0.19455 mm, respectively; axial fractions are 0.690 and 0.663. Negative distance means the sampled centerline point lies inside the reconstructed cylinder. These are geometric diagnostics, not the contact solver's gap (rod radii and discrete segment contact differ). Peak stretch is elsewhere: rod 195 element 127, rod 196 element 5. Thus stretch and sharp bending are spatially distinct. The observations make local rod-object contact/bending a priority for later diagnosis; they do not establish the cause of NaN. Local heatmaps and three-view peak locations are in baseline-01/diagnostics. No simulation was rerun.
Half-step-01 launched with compute_half_step.py: step reduced from 1e-5 to 5e-6 s before reset, step count recalculated to 1000000 and callback stride recalculated to retain 30 Hz sampling. All physical parameters retained. Periodic trajectory and numerical-state snapshots saved every 30 wall-clock minutes. Original baseline kept for comparison; source Environment unchanged.


## half-step-01 result and post-processing

Status: invalid. Reached 4.16695500 s in 833,391 steps; wall time 7.85 h.

Plots are in `runs/figure4e_rotated/half-step-01/plots/`: surface snapshots including all object components, offline interactive centerline, orthographic views, object motion, and bending/twist curvature maps. Numerical motion measurements are in `motion_summary.json`.

The 5e-6 s time-step run stopped at 4.166955 s, versus 4.173710 s at 1e-5 s: a 6.755 ms difference. Halving the time step did not remove the instability. This comparison alone does not establish its cause. Plots show saved pre-failure samples only. Late helical-rod curvature/stretch maps and peak locations are in this run's `diagnostics/` directory.

## Source-level contact audit

The source workflow and formula-level pseudocode are documented in [SOURCE_WORKFLOW.md](rotated_comparison/SOURCE_WORKFLOW.md). The offline audit evaluated rods 195/196 against all three objects at ten late-stage frames per run. Changing the contact segment from the source midpoint-start interval to the physical node interval changed 82 classifications in baseline-01 and 86 in half-step-01; maximum overlap-depth differences were approximately 0.629 mm. Minimum sampled source distances were 1.429 and 1.594 mm, so no zero-distance event was observed in those frames. Negative spring-plus-damping subtotals occurred, but the complete force also contains a buffer-dependent equilibrium term that cannot be recovered exactly from final callbacks. These findings identify implementation sensitivities without establishing the failure mechanism. No model or contact-kernel changes were made.
