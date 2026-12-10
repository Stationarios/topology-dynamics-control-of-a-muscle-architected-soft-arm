"""Audit rotation updates and the actual ring filter using retained states."""
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from Cases.arm_function import DampingFilterBCRingRod


def main():
    base = ROOT / 'reproduction/runs/figure3a/dropout-diagnostic-01/checkpoints'
    result = dict(checkpoints=[])
    for folder in sorted(base.iterdir()):
        with np.load(folder / 'restart/rod_98.npz', allow_pickle=True) as s:
            w = s['omega_collection']
            J = s['mass_second_moment_of_inertia']
            e = s['dilatation']
            jw = np.einsum('ijk,jk->ik', J, w) / e
            gyro = np.cross(jw.T, w.T).T
            k = int(np.argmax(np.linalg.norm(w, axis=0)))
            # Isolate precisely the source's gyro acceleration and explicit kick.
            alpha = np.einsum('ijk,jk->ik', s['inv_mass_second_moment_of_inertia'], gyro) * e
            K = .5 * np.sum(w * jw)
            next_w = w + 1e-5 * alpha
            next_K = .5 * np.sum(next_w * np.einsum('ijk,jk->ik', J, next_w) / e)
            theta = 1e-5 * w[2, k]
            damping_rate = e * s['dissipation_constant_for_torques'] * s['lengths'] / J[0, 0]
            result['checkpoints'].append(dict(
                time=float(s['time']), peak_element=k, peak_omega=w[:, k].tolist(),
                max_abs_omega=float(abs(w).max()),
                inertia_diagonal=J[:, :, k].diagonal().tolist(),
                max_gyro_axis3=float(abs(gyro[2]).max()),
                isolated_gyro_kick_energy_ratio=float(next_K / K),
                axisymmetric_transverse_amplification=float(np.sqrt(1 + theta**2)),
                frozen_spin_growth_rate_per_second=float(np.log1p(theta**2) / (2e-5)),
                transverse_damping_rate_range=[float(damping_rate.min()), float(damping_rate.max())]))
    n = w.shape[1]
    A = np.empty((n, n))
    for j in range(n):
        velocity = np.zeros((3, n))
        omega = np.zeros((3, n))
        omega[0, j] = 1.
        DampingFilterBCRingRod._apply_dissipation(velocity, omega, 5)
        A[:, j] = omega[0]
    singular = np.linalg.svd(A, compute_uv=False)
    eig = np.linalg.eigvals(A)
    # A truly periodic order-5 filter updates ghosts on every Laplacian pass.
    identity = np.eye(n)
    L = (2*identity - np.roll(identity, 1, axis=0) - np.roll(identity, -1, axis=0))/4
    periodic = identity - np.linalg.matrix_power(L, 5)
    result['actual_source_ring_filter'] = dict(
        n_elements=n, order=5, max_singular_value=float(singular[0]),
        max_unweighted_squared_norm_ratio=float(singular[0]**2),
        eigenvalue_real_range=[float(eig.real.min()), float(eig.real.max())],
        column_sum_error=float(abs(A.sum(axis=0)-1).max()),
        constant_field_error=float(abs(A.sum(axis=1)-1).max()),
        asymmetry=float(abs(A-A.T).max()),
        difference_from_fully_periodic=float(abs(A-periodic).max()))
    # Closed-form isolated axisymmetric top: exact dynamics conserve |w_perp|.
    result['isolated_spin_example'] = dict(
        omega3=3405., duration=.1,
        exact_transverse_amplitude_ratio=1.,
        forward_kick_amplitude_ratio_dt_1e5=float((1+(1e-5*3405.)**2)**(.1/(2e-5))),
        forward_kick_amplitude_ratio_dt_5e6=float((1+(5e-6*3405.)**2)**(.1/(1e-5))),
        scope='Fixed inertia and axial spin; no damping, loads, or rod coupling; mechanism test, not full-case prediction')
    output = ROOT / 'reproduction/reports/rotation_audit/numerical_checks.json'
    output.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
