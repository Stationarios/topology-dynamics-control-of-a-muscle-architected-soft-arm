# Minimal rotation experiment

## Model and purpose

The [interactive laboratory](../minimal_models/rotation/index.html) isolates one axisymmetric material cross-section from the angular-momentum equation in Tekinalp et al. (2024), Methods p. 10, Eq. 3. It compares an analytic solution, the source-style explicit angular-velocity kick, and an implicit midpoint update of the same equation. Users can change inertia ratio, axial spin, transverse perturbation, scalar Rayleigh damping, constant axial torque, time step, and duration.

Stretch is fixed and elastic/activation/connection/contact torques and spatial filters are omitted. This tests a numerical amplification mechanism after axial spin exists. It does not identify the first torque that excites spin in the complete zero-wave arm.

## Results

Both undamped examples start with transverse angular speed 1 rad/s and inertia ratio 1:1:2. The exact dynamics preserve transverse amplitude and total energy.

| Example | Source-style final transverse speed | Midpoint final speed | Exact final speed |
|---|---:|---:|---:|
| Axial spin 20 rad/s; dt 0.005 s; duration 2 s | 7.316018 | 1 within roundoff | 1 |
| Axial spin 3405 rad/s; dt 1e-5 s; duration 0.1 s | 328.210299 | 1 within roundoff | 1 |
| Same fast spin, half dt | 18.139398 | 1 within roundoff | 1 |
| Fast spin, equal inertias 1:1:1 | 1 | 1 | 1 |

The fast-spin example borrows a representative ring98 axial spin, not the full measured checkpoint. It demonstrates that the source's angular kick can amplify perturbations without external work. Because axial spin dominates the initial energy, a 328-fold transverse-amplitude increase corresponds to only a 0.4646% increase in total energy here. Plotting only total energy could conceal the importance of the transverse error.

Midpoint's energy conservation does not make its phase exact. At the fast-spin endpoint, its transverse vector differs from the analytic reference by about 0.03289 rad/s despite preserving amplitude.

With scalar damping c/A=1 s^-1 in the teaching example, the exact final transverse speed is 0.135335. The explicit kick gives 0.322160 and midpoint 0.135627. Numerical amplification can therefore partly offset physical damping even when the net trajectory still decays.

## Verification

- Analytic solution versus SciPy DOP853, including damping and applied axial torque: maximum absolute discrepancy 2.26e-12.
- Reduced acceleration versus the original muscular-rod acceleration kernel at fixed unit stretch: maximum discrepancy 8.88e-16.
- Step-halving endpoint-error ratios: 2.0099 for the explicit kick, 3.9998 for midpoint, consistent with first- and second-order convergence respectively in this subproblem.
- Undamped midpoint total energy conserved to floating-point precision in the tested example.
- Browser and Python fast-spin amplitudes agree exactly at reported precision. Presets, half-step control, result export, step-budget guard, and mobile layout passed browser checks with no page errors.

Data: `minimal_rotation/validation.json`, `minimal_rotation/browser_validation.json`. Figure: `minimal_rotation/isolated_spin.png`. Source and derivation: `../minimal_models/rotation/README.md`.

## Interpretation

The continuous gyroscopic term does no work. Its explicit numerical kick does not preserve that property for finite time steps. The minimal example verifies this distinction without the uncertainty of a long coupled-arm run. It supports a late-stage amplification mechanism shared by the diagnosed failures; it does not show that all high-spin events or the original axial-spin trigger arise from this one mechanism.
