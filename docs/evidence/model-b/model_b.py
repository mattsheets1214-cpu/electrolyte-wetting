"""Model B: capillary penetration of electrolyte into a single pore (independent implementation)."""
import math
import numpy as np
from scipy.integrate import solve_ivp

_FRAC = 0.95


def _pc(r, sigma, thetaDeg):
    if sigma == 0:
        return 0.0
    c = math.cos(math.radians(thetaDeg))
    if abs(c) < 1e-12:  # theta = 90 deg (or equivalent): exactly zero
        return 0.0
    return 2.0 * sigma * c / r


def _num(x, name):
    x = float(x)
    if math.isnan(x):
        raise ValueError(f"{name} is NaN")
    return x


def solve_mode_a(r, sigma, thetaDeg, mu, X, dpApplied=0.0, tau=1.0):
    r, sigma, thetaDeg, mu, X, dpApplied, tau = (
        _num(v, n) for v, n in zip((r, sigma, thetaDeg, mu, X, dpApplied, tau),
                                   ("r", "sigma", "thetaDeg", "mu", "X", "dpApplied", "tau")))
    if r <= 0 or mu <= 0 or sigma < 0 or X <= 0 or tau < 1:
        raise ValueError("invalid physical input")
    pc = _pc(r, sigma, thetaDeg)
    dp = pc + dpApplied
    fills = dp > 0
    if not fills:
        return {"fills": False, "pc": pc, "tTarget": float("inf")}
    L = tau * X
    # l dl/dt = r^2 dp / (8 mu)  ->  l^2 = r^2 dp t / (4 mu)
    t = 4.0 * mu * L * L / (r * r * dp)
    return {"fills": True, "pc": pc, "tTarget": t}


def _t_exact(K_over_a, leq, lam1):
    """Closed form of t = (K/a) * int_0^lam1 lam(1-lam)/(leq-lam) dlam."""
    u1 = leq - lam1
    c = leq * (1.0 - leq)
    I = (c * math.log(leq / u1) if c != 0 else 0.0) \
        + (2.0 * leq - 1.0) * (leq - u1) - 0.5 * (leq * leq - u1 * u1)
    return K_over_a * I


def solve_mode_b(r, sigma, thetaDeg, mu, pg0, Lp, pL=101300.0):
    r, sigma, thetaDeg, mu, pg0, Lp, pL = (
        _num(v, n) for v, n in zip((r, sigma, thetaDeg, mu, pg0, Lp, pL),
                                   ("r", "sigma", "thetaDeg", "mu", "pg0", "Lp", "pL")))
    if r <= 0 or mu <= 0 or sigma < 0 or Lp <= 0 or pg0 < 0:
        raise ValueError("invalid physical input")
    pc = _pc(r, sigma, thetaDeg)
    a = pL + pc
    if not (a - pg0 > 0):
        return {"fills": False, "pc": pc}
    leq = 1.0 - pg0 / a  # root of a(1-lam) = pg0
    K = 8.0 * mu * Lp * Lp / (r * r)
    lam1 = _FRAC * leq

    # Numerical: use lam as independent variable, dt/dlam = K lam / (r-free dp) with
    # dp = a - pg0/(1-lam). In this form the l=0 singularity (dl/dt -> inf) becomes
    # dt/dlam -> 0, so the ODE is regular and starts exactly at lam = 0.
    def rhs(lam, y):
        dp = a - pg0 / (1.0 - lam)
        return [K * lam / dp]

    sol = solve_ivp(rhs, (0.0, lam1), [0.0], method="DOP853", rtol=1e-12, atol=1e-20)
    if not sol.success:
        raise RuntimeError("integration failed")
    t95 = float(sol.y[0, -1])
    t_ex = _t_exact(K / a, leq, lam1)
    return {"fills": True, "pc": pc, "fillEq": leq, "t95": t95, "t95_exact": t_ex}
