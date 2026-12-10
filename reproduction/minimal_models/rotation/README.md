# Minimal rotation laboratory

Open [index.html](index.html) in a browser. It runs offline and recalculates locally when parameters change. No simulation server or GPU is used. The numerical runs have a 200,000-step budget; plotted points are downsampled after calculation. The export button saves parameters, sampled trajectories, final errors, and completion status as JSON.

## Question

Can the angular-velocity update used by the source solver create transverse rotational growth even when the continuous gyroscopic term does zero work?

This model isolates a single axisymmetric material cross-section from the angular-momentum balance in Tekinalp et al. (2024), Methods p. 10, Eq. 3. Stretch is fixed at one. Rod elasticity, activation, connections, contact, and spatial velocity filters are removed. The model tests the angular update mechanism, rather than the initial source of axial spin in the full arm.

## Equation and units

Let `J = A diag(1,1,r)`, with positive reference mass moment `A`, and apply scalar Rayleigh torque `-c omega` and constant axial torque `tau3`. Define `gamma=c/A` and `q=tau3/A`. Then

```
omega1_dot = -(r-1) omega2 omega3 - gamma omega1
omega2_dot =  (r-1) omega1 omega3 - gamma omega2
omega3_dot = (q - gamma omega3)/r
```

The initial condition is `(perturbation,0,omega3_initial)`. Angular velocities are in rad/s, time in s, `gamma` in s^-1, and `q` in s^-2. Displayed energy ratios do not depend on A. Unnormalized energy in the Python model is energy divided by A.

For `gamma=0`, axial spin is `omega3_initial+q*t/r`; its integral is `omega3_initial*t+q*t^2/(2r)`. For positive gamma, axial spin exponentially approaches `q/gamma` at rate `gamma/r`. The transverse complex velocity has the exact solution

```
omega1 + i omega2
    = perturbation * exp(-gamma*t)
      * exp(i*(r-1)*integral(omega3,0,t)).
```

The reference curve is analytic for every parameter combination offered in the page. It is not a reference numerical integrator with a hidden step size.

## Three solutions

- **Exact:** the closed form above.
- **Source-style explicit kick:** `omega_next=omega+dt*rhs(omega)`. This reproduces the source's angular-velocity kick for the isolated equation. The full rod solver also updates position and directors and evaluates spatial forces; those operations are absent here.
- **Implicit midpoint:** evaluate the same right-hand side at the midpoint of the old and new states. In this axisymmetric model with constant axial torque, the axial equation and transverse 2x2 system can be solved directly, without iterative tolerances.

With no damping or applied torque, the exact solution conserves energy and transverse amplitude. Midpoint also conserves energy in this reduced problem, but introduces phase error. The explicit kick multiplies transverse squared amplitude by `1+((r-1)*dt*omega3)^2` each step. For `r=1`, the gyroscopic coupling disappears.

## Suggested exploration

1. Start with the teaching preset: r=2, axial spin 20 rad/s, perturbation 1 rad/s, dt=0.005 s, duration 2 s. Exact and midpoint transverse amplitude stay at 1; the explicit kick reaches about 7.316.
2. Halve dt. The explicit amplitude error decreases. Midpoint's phase error also decreases even though its amplitude already looks correct.
3. Set r=1. With zero damping and torque, all angular components stay constant under every method.
4. Select the ring98-inspired preset: spin 3405 rad/s, dt=1e-5 s, duration 0.1 s. The exact amplitude is 1; the explicit result is about 328.21. Halving dt gives about 18.139, rather than eliminating the error.
5. Add damping. Exact transverse amplitude decays as exp(-gamma*t), while numerical amplification can oppose that decay. Damping represents physical dissipation; a smaller time step represents improved numerical resolution.

The ring98 preset uses the measured inertia ratio and a representative axial spin. Its initial transverse perturbation is illustrative; it does not reproduce the entire checkpoint state. A single cross-section has no spatial Laplacian filter. Adding one would change the question and require a separate multi-section model.

## Reproduce validation

From the repository root:

```powershell
$env:NUMBA_CACHE_DIR='D:\octopus_sim\.cache\numba-a'
$env:MPLCONFIGDIR='D:\octopus_sim\.cache\matplotlib'
.\.venv\Scripts\python.exe reproduction/minimal_models/rotation/validate.py
```

Outputs are saved under `reproduction/reports/minimal_rotation/`. Validation includes:

- Closed form versus independent SciPy DOP853 integration with damping and axial torque.
- Reduced right-hand side versus the original muscular-rod angular-acceleration kernel at fixed unit stretch.
- First-order explicit-kick and second-order midpoint convergence.
- Undamped midpoint energy conservation and an equal-inertia control.
- Python and browser-kernel agreement for the fast-spin example, browser controls, export, step-budget handling, and mobile layout.

The browser checks use `verify_browser.cjs`, the installed Edge browser, and Playwright from the bundled Node runtime; `CODEX_NODE_MODULES` selects that runtime's packages. `model.py` and `model.js` implement the same equations. `viewer.js` handles plots and controls.
