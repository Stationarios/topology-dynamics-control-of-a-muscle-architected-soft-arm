"""Verify the reduced equation, source correspondence, invariants and convergence."""
import json
from dataclasses import replace, asdict
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import solve_ivp
from model import Parameters, rhs, exact, source_kick, midpoint, energy, simulate

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))


def main():
    result = {}
    # Independent high-order integration checks the closed form with damping and load.
    p = Parameters(inertia_ratio=1.7, omega3=5., damping=.8, axial_torque=3., duration=1.)
    t = np.linspace(0, p.duration, 101)
    sol = solve_ivp(lambda t,w: rhs(w,p), [0,p.duration], exact(0,p),
                    method='DOP853', t_eval=t, rtol=2e-12, atol=2e-13)
    err = float(np.max(abs(sol.y.T-exact(t,p))))
    assert sol.success and err < 1e-9
    result['exact_vs_DOP853_max_abs_error'] = err
    # The torque-to-angular-acceleration kernel from the original repository.
    from elastica._elastica_numba._rod._muscular_rod import _update_accelerations
    w = np.array([.7,-.4,5.])
    A, r = 5.827385973894645e-5, p.inertia_ratio
    J = np.diag([A,A,r*A]); inv = np.linalg.inv(J)[:,:,None]
    tau = np.cross(J@w,w)-p.damping*A*w+np.array([0,0,p.axial_torque*A])
    acc, alpha = np.zeros((3,2)), np.zeros((3,1))
    _update_accelerations(acc,np.zeros((3,2)),np.zeros((3,2)),np.ones(2),
                         alpha,inv,tau[:,None],np.zeros((3,1)),np.ones(1))
    source_error = float(np.max(abs(alpha[:,0]-rhs(w,p))))
    assert source_error < 1e-12
    result['original_acceleration_kernel_max_abs_error'] = source_error
    p = Parameters(omega3=2.,dt=.01,duration=1.)
    convergence = {}
    for name, method, expected in [('source_kick',source_kick,2.),('midpoint',midpoint,4.)]:
        errors = []
        for h in [.01,.005]:
            pp = replace(p,dt=h)
            ts, ws, status = simulate(pp,method)
            assert status == 'completed'
            errors.append(float(np.linalg.norm(ws[-1]-exact(ts[-1],pp))))
        ratio = errors[0]/errors[1]
        assert abs(ratio-expected) < .06
        convergence[name] = dict(errors=errors,coarse_to_fine_error_ratio=ratio)
    result['convergence'] = convergence
    ts, ws, _ = simulate(Parameters(),midpoint)
    max_energy_drift = float(np.max(abs(energy(ws,Parameters())/energy(ws[0],Parameters())-1)))
    assert max_energy_drift < 1e-12
    result['midpoint_undamped_energy_max_relative_drift'] = max_energy_drift
    presets = {'teaching':Parameters(),
               'ring98_spin':Parameters(omega3=3405.,dt=1e-5,duration=.1),
               'spherical_control':Parameters(inertia_ratio=1.,omega3=3405.,dt=1e-5,duration=.1),
               'damped':Parameters(omega3=20.,damping=1.,dt=.005,duration=2.)}
    comparison = {}
    out = ROOT/'reproduction/reports/minimal_rotation'
    out.mkdir(exist_ok=True)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1,2,figsize=(10,3.7))
    for preset, pp in presets.items():
        metrics = {}
        for name, method in [('source_kick',source_kick),('midpoint',midpoint)]:
            ts, ws, status = simulate(pp,method)
            amp = np.linalg.norm(ws[:,:2],axis=1)
            metrics[name] = dict(status=status, final_transverse_amplitude=float(amp[-1]),
                                 exact_final_transverse_amplitude=float(np.linalg.norm(exact(ts[-1],pp)[:2])),
                                 final_energy_over_initial=float(energy(ws[-1],pp)/energy(ws[0],pp)))
            if preset == 'ring98_spin':
                axes[0].semilogy(ts,amp,label=name)
                axes[1].plot(ws[:,0],ws[:,1],label=name)
        comparison[preset] = dict(parameters=asdict(pp),results=metrics)
    axes[0].plot([0,.1],[1,1],'k--',label='exact')
    theta = np.linspace(0,2*np.pi,300)
    axes[1].plot(np.cos(theta),np.sin(theta),'k--',label='exact orbit')
    axes[0].set(xlabel='Time (s)',ylabel='Transverse angular speed (rad/s)',title='Undamped isolated spin: 3405 rad/s')
    axes[1].set(xlabel='omega1 (rad/s)',ylabel='omega2 (rad/s)',title='Material-frame angular-velocity plane')
    axes[1].set_aspect('equal',adjustable='box')
    for ax in axes: ax.legend(fontsize=8); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(out/'isolated_spin.png',dpi=170); plt.close(fig)
    result['presets'] = comparison
    result['scope'] = 'Fixed stretch, axisymmetric inertia, scalar Rayleigh torque, axial constant load. No elastic rod coupling or spatial filtering.'
    (out/'validation.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
