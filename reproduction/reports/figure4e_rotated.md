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

Isolated compiled-kernel probes reproduced missed contact under the midpoint interval, attractive force during separation, and nonfinite force at zero axis distance. Conditions and limits are recorded in [CONTACT_MICROTESTS.md](rotated_comparison/CONTACT_MICROTESTS.md). These constructed probes do not identify the trajectory failure cause.

## Isolated revised contact experiment

An independent module and test suite are in `reproduction/cases/figure4e_rotated/contact_experiment/`. Original model imports remain unchanged. Tests verified corrected wrapper contact detection, non-attractive separating contact, finite intersecting-axis force with the documented experimental normal, explicit degenerate-segment rejection, and final-element force weights. Stationary, approaching, no-contact, parallel, and nearly parallel controls retained their original total force. Pair-force balances passed. Inputs, provenance hashes, and results are in `rotated_comparison/contact_revision_tests.json`. No revised full-arm simulation was launched.

## Revised-contact full-model comparison

Run `revised-contact-01` launched with `compute_revised.py`: source duration 5 s, source time step 1e-5 s, 500,000 steps, unchanged physical parameters and activation. Only the contact implementation is replaced in process. Thread counts are limited to one. Logs: `reproduction/figure4e_rotated-revised-contact-01.stdout.log` and `.stderr.log`. The launcher records the process identifier in `.launch.json`.

The two-step `revised-smoke-02` integration passed, and both local diagnostic records were read back with finite contact-force arrays of shape (3,360) for rods 195/196. The initial smoke attempt failed from inconsistent Numba module import names; the runner now uses the same import name as the kernel test. No model-parameter change was needed.

The run saves periodic snapshots every 1800 wall-clock seconds. From 3.8 s onward, it appends midstep rod states and the actual aggregate contact-group force increment every 0.002 s. Cylinder states are included. The force is a nodal vector sum across contacts, not a per-object scalar normal force. Source, revised module, and runner hashes are recorded in metadata. No complete restart loader is implemented.

## Revised-contact result: invalid near 4.182 s

`revised-contact-01` stopped at 4.181540 s after 418,154 steps (11,949.62 s wall time). Rods 195 and 196 had NaN positions. Observations and a terminal checkpoint were saved. The final RuntimeError is the runner's invalid-result marker; the preceding DampingFilterBC subtraction warning does not locate the first nonfinite operation.

The isolated revised contact implementation did not remove the full-model instability. Compared with the original 4.173710 s stop, the delay is only 7.830 ms. The original half-step stop was 4.166955 s.

The diagnostic stream contains 191 finite midstep records from 3.800005 to 4.180005 s, leaving approximately 1.535 ms to the terminal stop. Summaries and curves are in `runs/figure4e_rotated/revised-contact-01/diagnostics/local_summary.json` and `local_summary.png`.

Rod 195 at 4.178005 s: maximum speed 114.23 mm/s; curvature maximum 1.79723 per mm at index 312; all last-ten-node aggregate contact force magnitudes zero. At 4.180005 s: speed maximum 4691.95 mm/s at terminal node 359; curvature maximum 2.52243 per mm at index 357; last-ten-node maximum contact force 8198.38 source units and terminal-node contact force 4099.19. Last-five-element stretch ratios change from approximately [0.985,0.970,1.007,0.973,1.026] to [1.049,0.858,1.094,0.753,1.247].

This narrows the rapid terminal event to 4.178005-4.180005 s and the distal end of helix 195. The records show coincident tip velocity/curvature growth and new tip contact, but do not establish which came first within the 2 ms interval. Contact force includes the equilibrium-force term and can be a response to internal-force growth. No rerun was launched. Next diagnosis should focus on this distal segment, its contact onset, internal constitutive forces, and ring-helical connections rather than assigning the failure to the earlier curvature peak alone.

## Terminal full-state inventory

`audit_terminal_state.py` scanned all 9,107 saved numerical-array fields across 200 systems in the terminal checkpoint. Thirty fields contain NaN/Inf, distributed over systems 178, 179, 195, 196, 197, 198, and 199. The affected arm states include directors on systems 178/179 and broad translational/angular/internal-force states on helices 195/196. All three fixed cylinders have nonfinite angular acceleration and external torque fields. A position-only NaN stop test therefore reports fewer affected systems than a complete numerical-state scan.

The complete field inventory, finite ranges, counts, and sample bad indices are in `runs/figure4e_rotated/revised-contact-01/diagnostics/terminal_state_audit.json`. A terminal snapshot cannot establish the temporal order of these failures. Parameter arrays being finite does not establish that their values are appropriate. No short restart or full simulation was launched during this audit; a validated complete restart loader and a pre-failure valid checkpoint are not currently available.
