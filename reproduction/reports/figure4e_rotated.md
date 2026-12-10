# figure4e_rotated experiment log

Status: invalid, numerical NaN detected at 4.17371 s (417,371 / 500,000 steps). Source case: Cases/Figure4e/GraspRotatedCross/. Comparison: published Figure 5E. Original 5 s duration and activation settings. Outputs: reproduction/runs/figure4e_rotated/baseline-01/. Standard output/error: reproduction/logs/figure4e_rotated/figure4e_rotated.stdout.log and .stderr.log. Numerical-library threads limited to one.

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

Run `revised-contact-01` launched with `compute_revised.py`: source duration 5 s, source time step 1e-5 s, 500,000 steps, unchanged physical parameters and activation. Only the contact implementation is replaced in process. Thread counts are limited to one. Logs: `reproduction/logs/figure4e_rotated/figure4e_rotated-revised-contact-01.stdout.log` and `.stderr.log`. The launcher records the process identifier in `.launch.json`.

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

## Stage-diagnostic-01 launch

Started a new 5 s revised-contact run using the original step and physical parameters. Monitoring begins at 2.5 s with full numerical-array scans every 1 ms at computation-stage boundaries; after 4.1 s, seven previously affected systems are additionally scanned every step. A 50-step recent-state buffer is retained after 4.1 s. First observed NaN/Inf stops the run and saves the stage event, full numerical state, preceding buffer, and observations. Stage summaries and the existing 2 ms local contact-force stream are retained.

Versioned checkpoint files are saved every 30 minutes and at simulated times 2.5,3.8,4.1 s; each valid checkpoint is checked for finite numerical arrays first. They are no longer overwritten by subsequent checkpoints or terminal failures. The normal three-step retention test and injected-NaN integration test both passed before launch. See the contact_experiment README for exact scope and output format. Logs: reproduction/logs/figure4e_rotated/figure4e_rotated-stage-diagnostic-01.stdout.log and .stderr.log. Output: runs/figure4e_rotated/stage-diagnostic-01/.

## Stage-diagnostic-01: first nonfinite event localized

The monitor stopped as designed at step 418,153,time 4.181530 s,after 14,582.85 s wall time. Stage: `after_kinematic_and_value_constraints`,specifically the final half-step position/director update of PositionVerlet. The first observed nonfinite field is rod 195's `director_collection`,90 entries across elements 348-357. An offline scan of all 200 systems in the saved event snapshot finds this is the only nonfinite numerical-array field there. The previous position-only stop occurred one step later at 4.181540 s,after contamination spread.

The 50 preceding full-step states span 4.181030-4.181520 s. Position,velocity,stress,and angular-velocity arrays are still finite before the event,but their magnitudes have already diverged. Maximum angular-velocity component rises to 5.48e33 in the last complete preceding state and 1.10e189 in the event state. The rotation kernel forms `sqrt(w0*w0+w1*w1+w2*w2)` on the half-step scaled angular velocity; these squares overflow at the event state. Calling the original compiled `_get_rotation_matrix(1,dt/2*omega)` on the saved event angular velocity reproduces nonfinite rotation matrices at exactly elements 348-357,matching the observed director failure. This identifies the direct NaN-generating operation; it does not make the already divergent motion physically valid.

### Passive-law extrapolation amplifies the final divergence

The source passive constitutive curve for this helix is an eighth-degree polynomial loaded from the longitudinal muscle coefficient file. At positive material axial stretch approximately 2.825158 its high-stretch branch crosses zero and becomes negative. The implementation does not constrain or replace this large-stretch continuation. The source comments describing lower polynomial degrees do not describe the actual nine-coefficient runtime expression.

At distal element 358,active muscle activation is zero. Using the cached material stretch `sigma_z-rest_sigma_z+1` and source passive coefficients reproduces the recorded axial internal-force resultant:

| Step | Material axial stretch | Passive-law resultant from coefficients | Recorded resultant |
| --- | ---: | ---: | ---: |
| 418149 | 3.14051 | -2.55788e5 | -2.55788e5 |
| 418151 | 4.87674 | -3.79488e8 | -3.79488e8 |
| 418152 | 1207.47 | -2.13758e29 | -2.13758e29 |

Values use source force units. The field is named internal_stress in the code but includes rest area,so these are force resultants. The fitted curve's empirical validity interval is not encoded in the coefficient NPZ. We have established negative large-stretch extrapolation,not the original fitting domain.

This extrapolation supplies a concrete late-stage amplification mechanism. It is not yet the initial trigger: strong finite rotational oscillations and distorted material stretch are present before the polynomial's large-tension sign reversal. Earlier contact loading,connection response,rotational dynamics,and integration stability remain candidates for that trigger. Altering only the rotation norm would avoid this particular overflow but would not repair the unphysical pre-overflow state. No new kernel edit or simulation was performed.

Analysis script: `reproduction/cases/figure4e_rotated/analyze_stage_stop.py`. Figure and machine-readable results: `runs/figure4e_rotated/stage-diagnostic-01/diagnostics/stage_stop_analysis.png` and `.json`. Versioned pre-failure checkpoints and the first-nonfinite snapshot remain separate.
