# Geometry-coupled ring reaction

## Targeted defect

The source straight-ring orientation torque depends on centerline geometry. Its equal and opposite ring reaction is applied directly to a material cross-section. At fixed centerlines, a pure material roll about the third director leaves that geometric torque unchanged. A complete 2*pi roll returns the configuration to its initial state while the source connection can perform nonzero net work. This closed-path test rules out interpreting that term alone as an ordinary conservative elastic restoring torque for the material-roll degree of freedom.

This experiment preserves the source torque law and its straight-rod torque. Only the ring reaction is rerouted to the geometric degrees of freedom that define the ring orientation. It is a changed connection model, not a claim of reproducing the original source exactly.

## Force-couple construction

For each connection, select its ring connection node, opposite node and the two hinge-reference nodes. Subtract their mean position to obtain four vectors r_j. For desired global reaction torque T, solve

```
M = sum_j (|r_j|^2 I - r_j r_j^T)
a = inverse(M) T
F_j = a cross r_j
```

The new forces satisfy sum(F_j)=0 and sum(r_j cross F_j)=T. For rigid ring translation and rotation, their power equals T dot Omega. For material roll at fixed node positions, this reaction does zero work and adds no ring material torque. A degenerate reference-node geometry is rejected instead of dividing by a near-zero determinant.

The source spring/contact/pressure force calculation remains unchanged. Its cached geometric connection vector, including the sign reversal in `_apply_forces`' return value, is used exactly as in the original torque kernel. The new node forces are additional orientation-reaction forces; pressure accumulators retain their source definition.

This construction verifies force/moment balance and rigid-ring virtual work. It does not establish that the complete coupled connection, including deformation of the reference-node shape, derives from a scalar conservative potential. The choice of the minimum-norm four-node reaction is a modeling assumption to validate through trajectories and controls.

## Implementation and checks

`geometry_reaction.py` subclasses the source joint only inside the reproduction experiment. After environment reset it replaces the finalized straight-ring joint groups; original source files remain unchanged. The Figure3a environment contains one such group with 1440 connections.

`test_geometry_reaction.py` checks:

- Exact agreement with the source global torque formula and straight-side applied torque.
- Zero resultant ring reaction force and equal/opposite global reaction moment.
- Virtual work for arbitrary rigid translation and rotation of the four-node group.
- A source closed material-roll cycle with nonzero net work, compared with zero material-roll work from the geometric reaction.

Measured maximum residuals are approximately 1.8e-15 for force, 7.1e-15 for moment, and 2.1e-14 for rigid virtual work. Source torque-law discrepancy is zero in the test. Results: `reproduction/reports/figure3a_connection_reaction/validation.json`.

## Complete-environment test

The four-step smoke run completed after restoring all 9,259 numerical checkpoint fields identically. `dropout-geometry-reaction-short-01` runs the original 3.6 s checkpoint to 3.64 s, retaining the previous gyroscopic-midpoint update. Its sole additional change relative to `dropout-gyro-midpoint-01` is the connection reaction. Initial spin is preserved rather than zeroed, so its subsequent decay is a test of removal of the driver.

```
.venv\Scripts\python.exe reproduction/cases/figure3a/compute_dropout_diagnostic.py --gyro-midpoint --geometry-reaction --stop-time 3.64 --output reproduction/runs/figure3a/dropout-geometry-reaction-short-01
```

The run retains checkpoints and anomaly states. `rotation_summary.jsonl` records ring1/63/64/97/98/99 angular statistics every 100 steps. Logs are under `reproduction/logs/figure3a/`. A longer continuation should first demonstrate reduced pre-existing spin without collapsing the ring geometry; crossing the original failure time is then the next check.

## Short-run completion and full comparison

The short run completed to 3.640010 s. Rings1/63/64 reduced absolute mean axial spin by 69.1%/72.8%/67.4%, without changing initial velocities or damping. Ring98 ends at mean axial spin 0.047 rad/s and maximum component 21.92 rad/s. Histories contain oscillations. The full continuation from the common 3.6 s seed to 5 s completed as `dropout-geometry-reaction-01`, together with three refinement controls. Ring98 final mean axial spin is 0.0038 rad/s versus 6388.52 rad/s in the gyro-only control. Whole-trajectory step convergence is not established. See [full validation](../../../reports/geometry_reaction_validation.md). See the [experiment record](../../../reports/figure3a_connection_reaction.md) for metrics and the plot.

The general virtual-work test also uses arbitrary deforming node velocities. With geometric angular rate M^-1 sum(r_j cross v_j), the nodal force power equals T dot that rate. The check is distinct from claiming a global conservative potential. Shared audit_material_spin.py checks the actual endpoint centerline-tangent spin of all rods, so a reduction on ring98 is not mistaken for transferring the same issue into other rod types.
