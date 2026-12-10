# Rotation and angular-velocity audit

## Scope and retained evidence

This audit compares the local copy of Tekinalp et al. (2024), Methods p. 10, Eq. 3, with the bundled solver and SI Appendix pp. 9-10, Eqs. 13-16. The PDF equations were checked in rendered pages as well as extracted text. Numerical checks use the Figure3a zero-wave run's valid 3.6, 3.7, 3.75, and 3.78 s checkpoints. `reproduction/cases/figure3a/audit_rotation.py` reproduces the small checks; results are in `rotation_audit/numerical_checks.json`.

The original `Cases`, `Connections`, and `elastica` implementations are used as evidence. The continuation and audit scripts live under `reproduction`.

## Continuous equation and source correspondence

The paper defines angular velocity as the time derivative of a material cross-section's directors. Its local-frame angular-momentum balance contains bending/twisting couples, a shear/stretch couple, the gyroscopic term `(rho I omega) x omega`, and external couples. The sign of the gyroscopic term in the source agrees with Eq. 3. This angular velocity describes an individual equivalent muscle rod's material cross-section, rather than the rotation rate of the entire arm.

With `J` denoting the discrete reference mass moment of inertia and `e` the stretch, the source evaluates:

```
h = J omega / e
tau_internal = difference(m / E_v^3)
             + average((kappa x m) ds_ref / E_v^3)
             + (Q tangent x n) ds_ref
             + h x omega
             + h * e_dot / e
             - damping_torque
alpha = e J_inverse (tau_internal + tau_external)
```

The stretch-rate contribution accounts for differentiating the stretch-dependent angular inertia. Its presence is consistent with the paper's statement that incompressibility changes the cross-section and inertia. No sign error in the gyroscopic contribution or a missing stretch-rate evaluation was found: `_compute_internal_shear_stretch_stresses_from_model` computes `dilatation_rate` before it is used by the torque kernel.

Source locations:

- `elastica/_elastica_numba/_rod/_muscular_rod.py:1621`: internal torque decomposition.
- Same file, lines 1682-1694: gyroscopic and stretch-rate contributions.
- Same file, lines 1714-1741: angular acceleration.
- `elastica/_elastica_numba/_rod/_data_structures.py:479`: director update.
- Same file, lines 560-594: explicit dynamic-rate kick.
- `elastica/timestepper/symplectic_steppers.py:72`: collection stepping sequence.

## Confirmed numerical amplification mechanism

The source uses Position Verlet's half-kinematic / full-dynamic / half-kinematic sequence. Its dynamic kick nevertheless evaluates the angular acceleration from the current angular velocity and then adds `dt * alpha` once. The velocity-dependent gyroscopic subproblem is not solved exactly or implicitly by this kick. The general Position Verlet label does not establish energy conservation for this subproblem.

For the measured circular-section inertia `J = diag(A, A, 2A)`, freeze stretch and remove loads and damping to isolate that operation. The continuous gyroscopic equations become

```
omega1_dot = -omega2 * omega3
omega2_dot =  omega1 * omega3
omega3_dot = 0
```

They preserve `omega1^2 + omega2^2`. The implemented explicit kick gives instead

```
|omega_perp_next|^2 = (1 + (dt * omega3)^2) |omega_perp|^2.
```

Thus a nonzero transverse perturbation grows under the isolated kick even though the continuous torque does zero work. For fixed axial spin 3405 rad/s over 0.1 s, the exact amplitude ratio is 1; the kick gives approximately 328.21 at `dt=1e-5` and 18.14 at `dt=5e-6`. These are isolated undamped checks, not predictions of the coupled arm trajectory. Halving the time step reduces this error but does not remove its underlying mechanism.

Using the actual retained ring98 inertia, stretch, and angular velocity, an isolated source-style gyroscopic kick increases the summed rotational kinetic energy by a factor 1.004084 at 3.78 s. In the continuous equation, `omega dot (h x omega)` is zero. This identifies a numerical route for energy growth without treating the physical gyroscopic term as an energy source.

At the peak-speed element of the 3.7 s state, the frozen-spin transverse amplification rate is about 57.94 per second; the ring's transverse Rayleigh damping rates are about 59.03-71.10 per second. At the peak-speed element of 3.78 s, the amplification estimate is about 404.13 per second, while damping spans 40.66-76.92 per second. These local frozen-state estimates omit elastic coupling, stretching, changing spin, and filtering; they indicate that the numerical competition changes substantially as spin grows.

## What this does not explain

The gyroscopic term's third component is `(J1-J2) omega1 omega2/e`, which vanishes for the measured `J1=J2`. Direct evaluation confirms negligible third-axis gyroscopic torque at every retained checkpoint. The increase from about 27 to 3405 rad/s between 3.6 and 3.7 s is predominantly third-axis spin, so it cannot be attributed directly to the isolated gyroscopic term. The initial source must be sought in elastic/connection loading, stretch-rate effects, filtering, or their numerical interaction.

At 3.7 s the cached torsional couple-difference contribution is already substantial, while the gyroscopic third-axis contribution remains essentially zero. Checkpoint directors and angular velocities are saved at the end of a step, whereas cached internal couples/stresses were evaluated at its midpoint. A decomposition mixing these phases must not be interpreted as an exact instantaneous torque balance. Further force attribution needs matched-phase states from the early growth interval.

Ring63 also reaches angular-velocity components near 6000 rad/s while ring98 is still below that value. A large component alone does not identify the eventual failing ring. The ring98 growth history and its localized late bending/rotational divergence provide the stronger evidence.

## Two filter discrepancies

### Printed sign versus implementation

SI Eq. 16 defines `L(q) = (q[i-1] - 2q[i] + q[i+1])/4`, while Eq. 14 subtracts `L^n(q)` and the text specifies order 5. For the ideal alternating mode, that printed combination doubles its amplitude instead of damping it. The source uses the opposite sign, `(2q[i] - q[i-1] - q[i+1])/4`, before subtracting the fifth iterate. That sign produces the intended damping in the ideal periodic case. This is a confirmed paper/source discrepancy; changing the source to match the printed sign would be counterproductive.

### Periodic ghost handling in the ring filter

`DampingFilterBCRingRod` initializes one periodic ghost value on each side. The shared `nb_compute_filter_term` then sets the outer entries of every intermediate Laplacian result to zero. For order greater than one, it therefore does not refresh the intermediate periodic ghosts. Its operator differs from applying the same periodic Laplacian five times, and introduces a distinguished seam in a closed ring.

Building the 40-element operator by calling the actual source filter on basis vectors gives:

| Property | Actual source filter |
|---|---:|
| Maximum singular value | 1.001482365 |
| Maximum unweighted squared-norm ratio in one call | 1.002966928 |
| Eigenvalue range | 0.007155534 to approximately 1 |
| Maximum column-sum deviation from 1 | 0.046875 |
| Constant-field error | 0 |
| Maximum entrywise difference from fully periodic order-5 filter | 0.1640625 |

The implemented filter is therefore not a contraction for every unweighted velocity vector and does not preserve the arithmetic mean. Its eigenvalues do not establish an exponentially unstable filter by itself. The squared norm is also not the full stretched rod's kinetic-energy metric. These checks establish a boundary-handling issue, not proof that this issue triggers ring98's failure.

Source: `Cases/arm_function.py:170` and `:224`. The filter is applied directly to local angular-velocity components; it is not a time-step-scaled continuous damping torque.

## Late failure mechanism and relation to rotated-cross

The phase diagnostic stops at 3.796560 s, with only ring98's director array nonfinite across the saved rod arrays. Its preceding angular-velocity components reach 1.25496e169. Replaying the actual source order `_get_rotation_matrix(1, 0.5*dt*omega)` reproduces the same 24 nonfinite elements, indices 6-29. Squaring the enormous finite rotation-axis components overflows the norm calculation, leading to invalid trigonometric inputs.

This shares the late gyroscopic growth / rotation-norm overflow mechanism observed in rotated-cross. It does not establish a common early trigger. The rotated-cross evidence additionally contains a passive longitudinal/helical polynomial extrapolation problem; that particular large-stretch sign reversal was not found for the transverse-ring material here. A robust norm implementation could postpone the NaN but would not make the already divergent angular trajectory valid.

## Half-step continuation

`dropout-halfstep-01` starts from the valid 3.600010 s checkpoint, uses `dt=5e-6`, and stops at 3.81 s or the first monitored nonfinite value. All 9,259 saved numerical fields match after loading. A four-step smoke continuation passed. The original filter order is retained, with one application per two half steps, preserving its original physical-time application count. The within-interval splitting differs from the original integration. This is a matched-filter-cadence step-size comparison, not a claim that every operation except `dt` is identical.

Versioned checkpoints, phase scans, and anomaly-state saving are enabled. Its `.stdout.log` under `reproduction/logs/figure3a/` records progress every 1000 steps. The run completed to 3.810005 s without a monitored nonfinite state; ring98's final maximum angular-velocity component is 24.44845 rad/s. It has passed the original failure time, but this short test does not establish stability through the entire Transport interval.

## Interpretation and next discriminating checks

The continuous angular-momentum equation contains the expected gyroscopic term. A demonstrable issue lies in the numerical treatment of that term at high spin, and a separate periodic-boundary issue exists in the ring filter. Neither finding yet explains why the zero-wave boundary excites the initial axial spin. The next analysis should compare the original and half-step trajectories at common times, then inspect matched-phase torque contributions in the 3.6-3.7 s interval if the early axial-spin growth persists. Testing a corrected periodic filter or a rotation integrator should be isolated from that step-size comparison.

`dropout-gyro-midpoint-01` tested the angular-integrator change separately at the original step size, continuing the original 3.6 s checkpoint to 5.000010 s successfully. It uses midpoint only for the gyroscopic contribution and leaves other angular accelerations explicit. Source filters are unmodified. Post-processing confirms suppression of the transverse rotational/curvature explosion but persistent axial spin near 6400 rad/s, inconsistent with the much lower spin in the half-step short continuation. See [the comparison](figure3a_angular_updates.md) for the separation of these two features, plots and metrics, and [the case log](figure3a_local_weakness.md) for the equation and validation.


Further investigation: [axial-spin source and torque budgets](axial_origin.md), [completed-case rotation screening](completed_rotation.md). Loose diagnostic logs are now under `reproduction/logs/figure3a/`; the [relocation index](../logs/relocation_index.json) records old paths.
