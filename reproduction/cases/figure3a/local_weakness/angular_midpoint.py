"""Position Verlet with a midpoint gyroscopic kick; other torques stay explicit."""
import numpy as np
from numba import njit
from elastica._elastica_numba._timestepper._symplectic_steppers import PositionVerlet
from elastica.timestepper import extend_stepper_interface


@njit(cache=True)
def angular_kick(omega, alpha, inertia, inverse_inertia, dt):
    for k in range(omega.shape[1]):
        x, y, z = omega[0,k], omega[1,k], omega[2,k]
        j0, j1, j2 = inertia[0,0,k], inertia[1,1,k], inertia[2,2,k]
        if j0 == 0. or j1 == 0. or j2 == 0.:
            # Unused block-structure separator entries follow the source kick.
            for i in range(3):
                omega[i,k] += dt*alpha[i,k]
            continue
        beta1 = (j2-j1)*inverse_inertia[0,0,k]
        beta2 = (j2-j0)*inverse_inertia[1,1,k]
        # Remove only the explicitly evaluated transverse gyroscopic acceleration.
        bx = alpha[0,k]+beta1*y*z
        by = alpha[1,k]-beta2*x*z
        zn = z+dt*alpha[2,k]  # J0=J1 makes the gyroscopic third component zero.
        zm = .5*(z+zn)
        c1, c2 = .5*dt*beta1*zm, .5*dt*beta2*zm
        u, v = x+dt*bx-c1*y, y+dt*by+c2*x
        denominator = 1.+c1*c2
        omega[0,k] = (u-c1*v)/denominator
        omega[1,k] = (c2*u+v)/denominator
        omega[2,k] = zn


class GyroscopicMidpointVerlet:
    Tag = PositionVerlet.Tag

    def _first_prefactor(self, dt):
        return .5*dt

    def _first_kinematic_step(self, system, time, dt):
        PositionVerlet._first_kinematic_step(self, system, time, dt)

    def _first_dynamic_step(self, system, time, dt):
        system.update_accelerations(time)
        system.velocity_collection[:] += dt*system.acceleration_collection
        angular_kick(system.omega_collection, system.alpha_collection,
                     system.mass_second_moment_of_inertia,
                     system.inv_mass_second_moment_of_inertia, dt)


def install(env):
    for i, rod in enumerate(env.rod_list):
        J = rod.mass_second_moment_of_inertia
        inv = rod.inv_mass_second_moment_of_inertia
        assert np.array_equal(J[0,0],J[1,1]), ('non-axisymmetric rod',i)
        assert np.all(J.diagonal(axis1=0,axis2=1)>0), i
        for a in range(3):
            for b in range(3):
                if a != b:
                    assert np.all(J[a,b]==0) and np.all(inv[a,b]==0), i
    env.StatefulStepper = GyroscopicMidpointVerlet()
    env.do_step, env.stages_and_updates = extend_stepper_interface(env.StatefulStepper,env.simulator)
    return dict(algorithm='Position Verlet kinematics and translation; implicit midpoint of gyroscopic angular term only',
                other_angular_terms='Source explicit values, including elastic, connection, stretch-rate and Rayleigh damping contributions',
                axisymmetric_rods_checked=len(env.rod_list),
                filter_policy='Unmodified source filters, every original time step')
