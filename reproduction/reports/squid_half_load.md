# Squid club-load and activation-location experiment

A 2 x 3 design compares club mass (1.8 g versus 0.9 g) and transverse activation (normal, proximal weakness, distal weakness). The three original-load runs already exist; this batch adds only the three half-load runs.

The isolated environment copy is `cases/squid_tentacle/half_load/env.py`. Its three documented source substitutions lower the added club mass, preserve the nominal stalk mass at 2.4 g, and preserve the original club length calculated from 1.8 g. This matters because the original `mass_club` variable also determines stalk densities and rendered club length. The original Cases/Connections/elastica files remain unchanged. Provenance records source and copy hashes.

Setup validation builds original and half-load environments and compares positions,radii,rest lengths,rest areas,density,inertia,shear/bending matrices,and mass arrays. Only the final nodes of the 13 longitudinal rods lose mass, totaling 0.9 g. Measured total model mass changes from 4.19518 to 3.29518 g; club length remains 39.85932 mm. Damping objects are constructed during reset with the modified nodal mass, retaining the original damping law and coefficients rather than stale mass-dependent cached factors.

Normal activation leaves all 96 transverse rings unchanged. Weak treatments scale the original activation factor to 0.5 on proximal indices 0-18 or distal indices 77-95. Rise time 38 ms,exponent 15,80 ms duration,and original integration step are retained. All-ring peak-activation checks restore initial activation before integration. The half-load normal three-step integration and force-ledger readback passed before launch.

Runs: `runs/squid_tentacle/half-load-normal-01/`, `half-load-proximal-01/`, `half-load-distal-01/`. Original controls: baseline-01,weak-proximal-01,weak-distal-01. Independent versioned checkpoints are saved at 40 ms,60 ms,and completion. Batch progress: `reproduction/logs/squid_tentacle/squid-half-load-batch.json`. Each compute process uses one numerical-library thread.

## Additional mechanical records

`force_ledger.pickle-stream` samples all 13 longitudinal rods every approximately 1 ms between 25 and 65 ms. Each independently appended record includes midstep geometry/velocity,internal forces/torques,actual force/torque increments across connection and forcing features,and velocity changes during rate constraints. The latter are also stored as nodal impulses `mass * delta_velocity`, not mislabeled as continuous forces. The source's forcing feature comprises prescribed transverse activation and pressure-force application. The ledger records feature-level aggregate connection contributions, not every individual spring/contact pair. Actual pressure histories are also retained in the standard observations.

## Comparison

On successful completion,the batch runs individual plotting and `compare_half_load.py`. Curves and six-run metrics are saved in `reports/squid_half_load/`. Extension and velocity deficits are normalized to the normal-activation control at the same mass. The proximal-minus-distal deficit gap is reported in percentage points for each load. A changed gap measures a load-by-location interaction; it does not isolate base constraints or damping as separate causes.


## Completed load comparison

![Two-load response curves](squid_half_load/load_comparison.png)

- Load 1.8 g, normal: extension 37.846 mm; velocity 2.2966 m/s; penalties 0.00% extension and 0.00% velocity.
- Load 1.8 g, proximal: extension 33.268 mm; velocity 1.9759 m/s; penalties 12.09% extension and 13.96% velocity.
- Load 1.8 g, distal: extension 36.192 mm; velocity 2.1656 m/s; penalties 4.37% extension and 5.70% velocity.
- Load 0.9 g, normal: extension 41.426 mm; velocity 2.8945 m/s; penalties 0.00% extension and 0.00% velocity.
- Load 0.9 g, proximal: extension 36.306 mm; velocity 2.4676 m/s; penalties 12.36% extension and 14.75% velocity.
- Load 0.9 g, distal: extension 39.917 mm; velocity 2.7686 m/s; penalties 3.64% extension and 4.35% velocity.

Load 1.8 g: proximal-minus-distal penalty gap 7.725 percentage points for extension and 8.264 for velocity.

Load 0.9 g: proximal-minus-distal penalty gap 8.717 percentage points for extension and 10.398 for velocity.

## Interpretation of the completed factorial comparison

All three half-load runs completed with exit code 0 in approximately 7.8 minutes each. The batch including plotting took about 8.1 minutes. With normal activation, reducing club mass raises peak extension from 37.846 to 41.426 mm (+9.46%) and peak velocity from 2.2966 to 2.8945 m/s (+26.04%). Peak length occurs about 5 ms earlier (54.933 versus 59.927 ms). The altered load therefore has a clear effect on overall strike dynamics.

However, the proximal-versus-distal activation sensitivity does not shrink:

| Club mass | Proximal extension deficit | Distal extension deficit | Proximal velocity deficit | Distal velocity deficit |
| --- | ---: | ---: | ---: | ---: |
| 1.8 g | 12.09% | 4.37% | 13.96% | 5.70% |
| 0.9 g | 12.36% | 3.64% | 14.75% | 4.35% |

Every percentage uses the normal-activation control at the same load. The proximal-minus-distal gap increases from 7.725 to 8.717 percentage points for extension and from 8.264 to 10.398 for velocity. Absolute extension deficits also increase their difference: 4.577 versus 1.653 mm at 1.8 g, and 5.121 versus 1.510 mm at 0.9 g.

![Within-load normalized activation penalties](squid_half_load/normalized_penalties.png)

This result does not support the proposed directional prediction that reducing club load would narrow the location-sensitivity gap. Club load affects overall performance, but simply attributing greater proximal sensitivity to a heavier club is insufficient. The two-load comparison does not show that inertia is irrelevant; nonlinear interactions with base constraints, passive tissues and the source damping law remain possible. The next useful step is analysis of the saved force ledger and pressure/strain distributions, rather than another unconstrained parameter sweep. No further simulation was launched during this result check.

## Force-ledger analysis: passive end-segment response

The half-load ledgers contain 40 samples per run from 25.001 to 64.002 ms. We audited all 13 longitudinal rods against the source translational update:

`mass * (v_final - v_initial) = dt * (F_internal + F_connections + F_pressure) + J_rate_constraints`.

At the recorded steps the largest absolute residual is below 6.7e-8 in source force units (relative to maximum net force, below 4.3e-13). The ledger therefore closes the actual single-step translational balance. Rate-constraint effects remain impulses; their division by dt in plots is an equivalent force for bookkeeping. This does not redefine them as continuous physical forces.

### Distal load-node impulse budget

The following approximate integrals cover 30.001-41.001 ms, ending near the normal-control velocity peak at 40.949 ms. They sum axial forces on the 13 distal longitudinal nodes carrying the club load (combined nodal mass 0.90250 g). Positive points toward extension. Units: mN*s.

| Term | Normal | Proximal weakness | Distal weakness |
| --- | ---: | ---: | ---: |
| Pressure forcing | +4.049 | +3.533 | +3.435 |
| Longitudinal internal force | -0.177 | -0.213 | +0.235 |
| Direct connection forces at these nodes | -0.0289 | -0.0246 | -0.0279 |
| Rate constraints / damping | -1.383 | -1.204 | -1.280 |
| Sum | +2.460 | +2.091 | +2.362 |

The distal-weakness case has slightly less direct pressure impulse than the proximal-weakness case, yet a larger net impulse and speed. Its advantage in longitudinal internal impulse is about +0.448 mN*s; the pressure difference (-0.097 mN*s) and stronger negative constraint impulse (-0.076 mN*s) partly offset it. Thus greater proximal sensitivity cannot be explained just by the distal endpoint's direct pressure force or larger endpoint damping.

These integrals use approximately 1 ms samples. Comparing integrated net force against measured endpoint momentum change gives errors 0.016,0.0005,0.043 mN*s for normal,proximal,distal (at most about 1.8% of momentum change in this window). Instantaneous force balance is much tighter; the integral discrepancy is a sampling/quadrature limitation. The integration starts with each run's actual, potentially different initial momentum. It is not a direct decomposition of the entire peak-speed difference from t=0.

![Force terms and load-node velocity](squid_half_load/force_balance.png)

### Why does the internal-force sign change?

Near 34.001 ms, the median strain of the last longitudinal element across 13 rods is:

| Treatment | Median terminal strain | Actual summed axial internal force |
| --- | ---: | ---: |
| Normal | +1.92% (extension) | -3.88 mN |
| Proximal weakness | +3.94% (extension) | -7.64 mN |
| Distal weakness | -4.84% (compression) | +40.27 mN |

The source gives these longitudinal rods zero prescribed muscle activation and zero intrinsic translational-force dissipation coefficients. Their recorded internal term is dominated here by passive deformation forces. The passive constitutive law has a linear compression branch and a nonlinear extension branch. Distal weakening produces a temporarily compressed terminal segment whose passive response pushes the load forward; the proximal-weakness run instead has a stretched terminal segment and backward restoring force. The rate filters and exponential damping are accounted for separately in the constraint impulse.

We reconstructed the passive axial endpoint force from saved geometric stretch, rest area,and source constitutive coefficients,assuming directors align with the local tangent. Near 34 ms this predicts -3.90,-7.81,+40.25 mN versus recorded -3.88,-7.64,+40.27 mN. Across 30-41 ms the mean absolute discrepancies are approximately 0.024,0.064,0.035 mN; maximum discrepancies remain below 0.171 mN. This close match supports passive axial compression/tension as the origin of the observed internal-force difference. It is an approximate axial reconstruction,not a full replay of the unsaved material directors.

![Terminal strain and internal force](squid_half_load/terminal_internal_response.png)

### Interpretation and scope

Within the half-load comparison,the location of transverse activation reduction changes how the longitudinal tissue next to the club deforms. That passive tissue can either resist forward motion in tension or contribute forward force in compression. This provides a specific mechanism for why a distal activation deficit can produce a smaller speed penalty even with reduced local pressure. The response is a coupled muscular-hydrostat/load interaction,not an independent sum of local muscle strengths.

Small direct connection forces at the terminal nodes do not imply that connections elsewhere are unimportant: they establish deformation and transmit forces upstream,which then appear in the terminal longitudinal internal force. Likewise the force terms are coupled outcomes,not independently manipulated causal factors. Full-load runs have pressure/geometry histories but no equivalent force ledger; this detailed internal-force attribution has only been directly checked at 0.9 g. It should not yet be treated as a complete explanation of the load-by-location interaction across both masses.

Reproduction scripts: `analyze_half_load_forces.py` and `analyze_passive_tip.py`. Outputs: `squid_half_load/force_balance_metrics.json`, `passive_axial_check.json`,and the figures above. All calculations used existing data; no simulation was launched.
