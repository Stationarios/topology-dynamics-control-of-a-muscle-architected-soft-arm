# Squid local transverse-activation weakness

Two controlled extensions of the 80 ms SquidTentacle baseline compare the location of reduced activation. The same 19 of 96 transverse rings (19.79% by count) are affected in each treatment: proximal indices 0-18 or distal indices 77-95. Their prescribed activation factor is 0.5 instead of 1.0. The 38 ms activation rise, exponent 15, material parameters, original integrator step, and other forcings remain unchanged. Location refers to the modeled stalk, excluding the club.

The runner loads the original Environment, identifies the original transverse activation forcing objects, and changes only their amplitude attributes after reset. Before integration it verifies the expected activation on all 96 rings and restores the initial activation arrays. Original Cases/Connections/elastica source files are unchanged. Runtime metadata records source hashes, selected ring indices, and the experiment runner hash.

Runs: `runs/squid_tentacle/weak-proximal-01/` and `weak-distal-01/`. Each stores observations, metadata, and separate checkpoints at 40 ms,60 ms, and completion. Baseline: `runs/squid_tentacle/baseline-01/`. These snapshots preserve numerical arrays and observations; a validated resume loader is not provided.

The batch starts both compute processes with numerical-library thread counts limited to one. On success it runs the standard squid plots and then overlays all three runs in `reports/squid_local_weakness/comparison.png` and `.svg`. Numerical outcomes are in `metrics.json`, with sampled curves in CSV files. There is no raw experimental-data fit in this comparison. Measures: peak total length, peak extension velocity, their times, final sampled length, and minimum extension velocity. This is an activation perturbation, not a tissue-damage model. The final total-length percentage includes the unchanged club contribution.

A proximal three-step smoke integration and an all-ring peak-activation check passed before launch. Batch progress: `reproduction/logs/squid_tentacle/squid-local-weakness-batch.json`. Individual stdout/stderr logs: `reproduction/logs/squid_tentacle/squid-weak-proximal-01.*.log` and `squid-weak-distal-01.*.log`.


## Completed comparison

![Length and velocity](squid_local_weakness/comparison.png)

- Baseline: peak length 130.848 mm; peak velocity 2.2966 m/s; runtime 7.15 min.
- Proximal 19 rings x 0.5: peak length 126.271 mm; peak velocity 1.9759 m/s; runtime 8.34 min.
- Distal 19 rings x 0.5: peak length 129.194 mm; peak velocity 2.1656 m/s; runtime 8.32 min.

Metrics and sampled curves are stored with the comparison figure.

## Interpretation

Both treatments completed successfully in about 8.3 minutes each; the concurrent batch plus plotting finished in about 8.6 minutes. The initial total length is 93.0023 mm in all three runs. Subtracting initial length avoids diluting the extension response with the unchanged club length.

| Treatment | Peak total length (mm) | Peak extension above initial length (mm) | Extension change | Peak velocity (m/s) | Velocity change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 130.848 | 37.846 | 0% | 2.2966 | 0% |
| Proximal weakness | 126.271 | 33.268 | -12.09% | 1.9759 | -13.96% |
| Distal weakness | 129.194 | 36.192 | -4.37% | 2.1656 | -5.70% |

The location of an equal-count, equal-amplitude activation deficit affects whole-tentacle extension: proximal reduction has the larger effect in this configuration. At the available callback resolution (about 1 ms), all groups retain the same sampled peak-length time (59.927 ms) and peak-velocity time (41.949 ms). The main observed difference is response magnitude, rather than a resolved shift in peak time. Recoil is also weaker, with minimum velocities -0.9158,-0.7563,-0.8207 m/s for baseline,proximal,distal respectively.

This is a controlled model result under the source boundary conditions and club loading. It does not establish that proximal activation is universally more important in biological squid, or identify the mechanical pathway responsible. The next analysis can use saved local strain and pressure histories without another simulation. No replicates or significance tests are claimed for these deterministic comparisons.

## Mechanical interpretation from saved trajectories

The response combines a local reduction in transverse contraction with a spatially asymmetric, coupled axial response. In the source, transverse rings transmit radial contact loads to longitudinal rods; PressureForce converts the accumulated loads into pressure and axial forces. The stalk has uniform prescribed geometry/activation but asymmetric boundary conditions: axial motion is constrained at the base, while a 1.8 g club mass is distributed over longitudinal distal nodes. This is about 43% of the nominal 4.2 g total mass. The club is not a separately simulated deformable rod. The two end regions are therefore not mechanically interchangeable.

### Pressure and local contraction

At the velocity peak (41.949 ms), baseline area-weighted pressure averages about 90.94 kPa in the proximal 19 elements and 52.11 kPa in the distal 19. The summed axial pressure resultants p*A across the 13 longitudinal rods average 562.51 and 377.52 mN in those regions. Proximal weakness reduces its local pressure to 56.26 kPa and resultant to 416.14 mN; distal weakness reduces its local pressure to 38.18 kPa and resultant to 314.83 mN.

At peak length, ring circumferences relative to initial values change from 0.843 to 0.900 in the proximal treatment region and from 0.898 to 0.942 in the distal treatment region. Both treatments therefore produce the intended local loss of transverse contraction. Activation is halved; contraction and pressure need not be halved because they are dynamic mechanical outputs.

![Spatial mechanics and pressure power](squid_local_weakness/mechanics_profiles.png)

### Pressure-force work explains the unequal magnitude

The pressure-force power was reconstructed on all 13 longitudinal rods using actual applied-force sign and time-interpolated nodal velocities. Integrated from the first saved pressure frame through the saved velocity-peak frame:

| Treatment | Pressure-force work (mJ) | Change from baseline |
| --- | ---: | ---: |
| Baseline | 12.500 | - |
| Proximal weakness | 9.282 | -25.74% |
| Distal weakness | 11.226 | -10.19% |

Even with uniform activation, the baseline proximal 19-element region contributes 3.542 mJ, compared with 1.288 mJ from the equal-count distal region: a 2.75-fold difference. Weakening the proximal region removes 2.110 mJ of local pressure work; weakening the distal region removes 0.793 mJ. Additional changes occur outside the weakened region. This measured work redistribution supports the larger velocity/extension penalty of proximal weakness. It is not a complete muscle-energy budget or a metabolic efficiency estimate.

### The loss is not confined to the weak tissue

Axial extension was decomposed exactly from central-rod node coordinates at the common sampled length peak, 59.927 ms. Positive values below mean less extension than baseline; negative values mean more extension.

| Treatment | Proximal 19 elements | Middle 58 | Distal 19 | Total loss |
| --- | ---: | ---: | ---: | ---: |
| Proximal weakness | 1.181 mm | 2.083 mm | 1.313 mm | 4.577 mm |
| Distal weakness | 0.568 mm | 1.191 mm | -0.106 mm | 1.653 mm |

About 74% of the proximal-treatment extension loss occurs outside its directly weakened region. In the distal treatment, the directly weakened region actually extends slightly more at the sampled peak, despite reduced ring contraction and lower local pressure. Its whole-tentacle loss is generated in other regions. This rules out a purely local independent-segment explanation. Longitudinal force transmission, inertia, passive tissue response and constraints couple the deformation; these data do not isolate their individual causal shares. In particular, positive axial extension in the weakened distal zone does not show active-force recovery.

![Spatial decomposition of extension and velocity deficits](squid_local_weakness/mechanics_decomposition.png)

### Definitions and checks

For central-rod segment i, projected extension is `(y[i+1]-y[i]) - initial_segment_y_length`. Segment losses telescope to the exact measured tip-position loss; the equality is checked in the analysis. Maximum differences between central-rod arc length and axial projected length are below 0.036 mm in all groups, much smaller than the treatment effects.

For each longitudinal rod, the pressure source constructs `T[i]=p[i]*A[i]*tangent[i]` and applies `F_pressure=-difference(T)`. The pressure recorder's field named `external_forces` stores `+difference(T)`, so the analysis negates that recorded field. Power is `sum_nodes(F_pressure dot velocity)`; its elementwise decomposition is `sum_elements(T dot (velocity[i+1]-velocity[i]))`. These two power calculations agree numerically and are asserted in the script. Pressure callbacks occur at the midpoint, while geometry callbacks follow the full step; velocities are interpolated to pressure timestamps. Work is an approximate integral of the approximately 1 ms saved samples.

Source force units are g*mm/s^2; dividing by 1000 gives mN. Source pressure units equal Pa. Pressure-force power and work are converted to mW and mJ. Axial resultants are summed over the 13 longitudinal rods; local pressure is weighted by their instantaneous cross-sectional areas. The reported zone work uses all vector components, not just axial velocity.

Reproduce with `reproduction/cases/squid_tentacle/analyze_local_weakness.py`. Numerical outputs: `squid_local_weakness/mechanics_metrics.json` and `zone_decomposition.csv`. This analysis uses existing observations only; no simulation was launched. A separate load/boundary perturbation would be required to determine how much of the positional sensitivity is specifically caused by club inertia versus base constraints or damping.
