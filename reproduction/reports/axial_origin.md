# Axial-spin source investigation

## Identified torque source

The eight straight-ring connections at ring98 elements 0, 5, 10, 15, 20, 25, 30 and 35 supply the persistent same-signed axial torque in the original-step gyroscopic-midpoint trajectory. At 5.000010 s, their third-component torques sum to 978.0243 source torque units. This is external torque relative to one ring, but internal interaction within the assembled arm; it is not an added motor or imposed whole-arm torque.

The ring's summed Rayleigh rotational damping coefficient is 0.1524432 in the source units. Ignoring oscillatory elastic torque, a nearly uniform spin would approach drive/damping = 6415.66 rad/s. The measured mean is 6388.52 rad/s, differing by about 0.4%. The late spin plateau is therefore consistent with sustained connection driving opposed by damping.

Source: `Connections/connect_ring_straight_rods.py`, class `OrthogonalRodsSideBySideJoint`, `_apply_forces` and `_apply_torques`, especially lines 713-778. The connection computes its global restoring torque from rod positions and geometric directions, then projects equal and opposite torques into the two material frames. With centerlines fixed, a ring element's pure roll about its third director does not change the geometry used to calculate that torque, nor its third-axis projection. Consequently that roll does not directly eliminate the geometric driving error. The physical consistency of applying this reaction through the ring's material rotational degree of freedom requires further analysis.

## Matched-phase reconstruction

End-step external torque arrays are reset and cannot be read as applied torque. We reconstruct the actual force-stage external torque from `J alpha/e - internal_torque`. The saved alpha remains the source force-stage acceleration in both tested integrators.

To reconstruct the other terms consistently, the source ring-filter matrix is inverted to recover the prefilter velocity. The dynamic kick is then inverted to recover the force-stage angular velocity. The final director rotation is inverted to recover force-stage directors. Internal couple, curvature, tangents and stretch caches already belong to that force stage. For the half-step run, odd local steps do not apply the matched-cadence filter.

The complete internal torque is reassembled from couple differences, curvature-cross-couple, shear/stretch, gyroscopic, stretch-rate and Rayleigh contributions. Across the selected checkpoints the absolute reconstruction residual is below 1e-8 source torque units, typically around 1e-13 in the midpoint trajectory. The mean third-component step increment is reproduced including the filter increment. This avoids mixing end-step angular velocity with midpoint stress caches.

At midpoint time 3.700010 s, the mean axial increment per original time step is 2.40684 rad/s. Contributions include external connections +1.98953, curvature-cross-couple +1.41483, Rayleigh damping -1.02115, with smaller difference/stretch/filter terms. The gyroscopic third component is negligible. These are instantaneous increments, not time-averaged work contributions.

## Frozen-geometry restoring-capacity check

For a uniform material-frame roll at fixed ring centerline, equal transverse bending stiffnesses make the summed elastic axial restoring torque sinusoidal in the roll angle. Its amplitude can be evaluated from the saved curvature, intrinsic curvature, stiffness and Voronoi stretch. Comparing the connection drive with this amplitude gives:

| State | Connection drive / frozen-roll elastic capacity |
|---|---:|
| Original-step midpoint, 3.700010 s | 1.1140 |
| Original-step midpoint, 3.780010 s | 1.0923 |
| Original-step midpoint, 5.000010 s | 1.0893 |
| Half-step explicit, 3.700005 s | 0.8238 |
| Half-step explicit, 3.780005 s | 0.8325 |

Under this local frozen-geometry approximation, the original-step midpoint trajectory has no uniform-roll angle at which this elastic torque alone can balance the drive, whereas the half-step trajectory can admit one. This is a discriminating explanation for the different rotational states, rather than a full coupled-system bifurcation proof. Geometry, loading, filtering and other degrees of freedom evolve in the actual arm.

## Scope and remaining questions

The gyroscopic midpoint intervention suppresses late transverse amplification but leaves the connection-driven axial state. Large local material spin also occurs in some numerically completed controls: Figure3a baseline ring1 has mean omega3 about -1228.50 rad/s at 5 s. The axis is that equivalent muscle rod's local third direction, not the whole arm's axis.

The sustained driver is localized, and the torque/damping balance explains its magnitude. It remains necessary to determine whether this connection reaction is physically appropriate and energy-consistent, and why original-step and half-step trajectories cross different local thresholds. Numerical completion alone is insufficient to answer those questions. No new simulation was integrated for this investigation.

Reproduction: `reproduction/cases/figure3a/audit_axial_origin.py`. [Checkpoint budgets and hashes](figure3a_angular_updates/axial_origin.json). [Angular-update comparison](figure3a_angular_updates.md). [Completed-case rotation screening](completed_rotation.md).

## Completed-control check

The completed Figure3a baseline independently exhibits coherent ring1 axial spin: measured mean -1228.50 rad/s, versus -1223.74 rad/s from connection drive divided by summed damping. The inferred external torque is applied at the same eight ring-element indices. Figure3b also has coherent spin near -419.17 rad/s on ring3, while Figure3c remains slow. This supports examining the shared connection model beyond the originally failing case. The [cross-case screen](completed_rotation.md) separates direct angular-velocity evidence from magnitude-only energy bounds.

## Targeted correction experiment

The closed material-roll work test and geometry-coupled ring-reaction experiment are documented in [the correction record](figure3a_connection_reaction.md). The original source torque law is retained on the straight side; the ring reaction is applied through nodes instead of material torques. Validation and short-run outputs are linked there.



[Complete validation and limitations](geometry_reaction_validation.md): the continued high-spin state is removed, but full trajectory convergence has not been established.
