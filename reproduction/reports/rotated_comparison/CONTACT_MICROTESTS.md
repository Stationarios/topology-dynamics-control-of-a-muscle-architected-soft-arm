# Isolated contact-kernel probes

The tests call the original Numba-compiled `_calculate_contact_forces` and `_find_min_dist` in `Connections/contact_with_rigid_body.py`. The source file SHA-256 is checked before and after execution. No kernel changes or full simulations are involved. Initial rod internal forces and all external force/torque buffers are zero. Contact coefficients match the cross cases: k=100 and nu=1. Force values below use the source unit system.

Run from the repository root:

```powershell
.\.venv\Scripts\python.exe reproduction/cases/figure4e_rotated/test_contact_kernel.py
```

## Results

| Probe | Conditions | Original-kernel result |
| --- | --- | --- |
| Physical node interval | Rod interval x=0..2, cylinder axis at x=0,z=0.5; radius sum 0.75 | Axis distance 0.5; overlap 0.25; repulsive total rod force magnitude 25 |
| Source midpoint interval | Same physical geometry, but detection interval x=1..3 as in the source wrapper | Axis distance 1.11803; overlap -0.36803; zero contact force |
| Stationary overlap control | Axis distance 0.9; radius sum 1; zero velocity | Repulsive rod force +10 along z |
| Separating overlap | Same geometry; rod moving away from cylinder at +20 along z | Attractive rod force -10 along z |
| Zero axis distance | Perpendicular rod/cylinder detection segments intersect | Rod force, cylinder force, and cylinder torque become nonfinite (NaN) |

The first two calls isolate the wrapper's choice of segment origin; both use the unchanged contact kernel. The separating case has zero initial equilibrium-force contribution, so this probe demonstrates an actual attractive total force, rather than merely a negative spring/damping subtotal. The zero-distance case demonstrates that the compiled kernel propagates nonfinite values for this geometry. The finite cases conserve the summed rod/cylinder reaction force to floating-point precision.

These are constructed counterexamples. They establish behaviors of this implementation; they do not establish which behavior caused the rotated-cross failure. The saved late-stage trajectory audit did not observe zero axis distance. The full trajectory contains nonzero connection/internal force buffers, many contacts, and intermediate integration states absent from callbacks.

Assertions check the interval classification change, repulsive stationary control, attractive separating case, nonfinite zero-distance outcome, and unchanged source hash. Passing these diagnostic assertions means the documented behaviors were reproduced, not that the kernel meets a physical correctness specification.

Machine-readable inputs, forces, and source hash: `contact_microtests.json`. Nonfinite numeric results are serialized as null with `finite: false`.
