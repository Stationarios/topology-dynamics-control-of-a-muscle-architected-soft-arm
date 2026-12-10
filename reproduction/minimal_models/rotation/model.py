"""Axisymmetric cross-section: exact dynamics and two angular-velocity kicks."""
from dataclasses import dataclass, asdict
import numpy as np


@dataclass
class Parameters:
    inertia_ratio: float = 2.
    omega3: float = 20.
    perturbation: float = 1.
    damping: float = 0.  # c/A, with torque -c*omega and J=diag(A,A,r*A).
    axial_torque: float = 0.  # Applied torque divided by A.
    dt: float = .005
    duration: float = 2.

    def validate(self):
        assert all(np.isfinite(v) for v in asdict(self).values())
        assert self.inertia_ratio > 0 and self.dt > 0 and self.duration > 0
        assert self.damping >= 0 and self.perturbation > 0


def rhs(w, p):
    x, y, z = w
    b, g = p.inertia_ratio-1., p.damping
    return np.array([-b*y*z-g*x, b*x*z-g*y,
                     (p.axial_torque-g*z)/p.inertia_ratio])


def exact(t, p):
    t = np.asarray(t)
    r, g, q = p.inertia_ratio, p.damping, p.axial_torque
    if g == 0:
        z = p.omega3 + q*t/r
        integral = p.omega3*t + .5*q*t*t/r
    else:
        a = g/r
        one_minus_exp = -np.expm1(-a*t)
        steady = q/g
        z = p.omega3 + (steady-p.omega3)*one_minus_exp
        # Stable also for small g: integral(t*(1-exp(-a*t))) contribution.
        x = a*t
        small = np.abs(x) < 1e-4
        phi = np.where(small, x/2-x*x/6+x*x*x/24-x**4/120,
                       1-one_minus_exp/np.where(x == 0, 1., x))
        integral = p.omega3*t + (steady-p.omega3)*t*phi
    phase = (r-1)*integral
    amplitude = p.perturbation*np.exp(-g*t)
    return np.stack([amplitude*np.cos(phase), amplitude*np.sin(phase), z], axis=-1)


def source_kick(w, h, p):
    return w+h*rhs(w, p)


def midpoint(w, h, p):
    # Constant axial torque and axisymmetric inertia make this implicit solve linear.
    r, g, q = p.inertia_ratio, p.damping, p.axial_torque
    z = ((1-h*g/(2*r))*w[2]+h*q/r)/(1+h*g/(2*r))
    b = (r-1)*(w[2]+z)/2
    a, c = 1+h*g/2, h*b/2
    u = (1-h*g/2)*w[0]-c*w[1]
    v = c*w[0]+(1-h*g/2)*w[1]
    return np.array([(a*u-c*v)/(a*a+c*c), (c*u+a*v)/(a*a+c*c), z])


def energy(w, p):
    """Rotational energy divided by A; s^-2 when omega is in rad/s."""
    return .5*(w[..., 0]**2+w[..., 1]**2+p.inertia_ratio*w[..., 2]**2)


def simulate(p, method, max_steps=200000):
    p.validate()
    n = int(np.ceil(p.duration/p.dt))
    if n > max_steps:
        raise ValueError(f'{n} steps exceeds the {max_steps} step budget')
    times, states = [0.], [np.array([p.perturbation, 0., p.omega3])]
    status = 'completed'
    for i in range(n):
        h = min(p.dt, p.duration-times[-1])
        with np.errstate(over='ignore', invalid='ignore'):
            next_w = method(states[-1], h, p)
        if not np.isfinite(next_w).all() or np.max(np.abs(next_w)) > 1e100:
            status = 'diverged'
            break
        times.append(min((i+1)*p.dt, p.duration))
        states.append(next_w)
    t, w = np.array(times), np.array(states)
    return t, w, status
