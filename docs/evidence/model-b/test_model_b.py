import math
import pytest
from model_b import solve_mode_a, solve_mode_b

R, S, MU = 1e-6, 0.04, 2e-3


def test_pc_value():
    assert solve_mode_a(R, S, 30, MU, 1e-3)["pc"] == pytest.approx(2 * S * math.cos(math.radians(30)) / R, rel=1e-12)


def test_pc_zero_at_90():
    assert solve_mode_a(R, S, 90, MU, 1e-3)["pc"] == 0.0


def test_pc_negative_obtuse_and_no_fill():
    o = solve_mode_a(R, S, 120, MU, 1e-3)
    assert o["pc"] < 0 and not o["fills"] and o["tTarget"] == float("inf")


def test_applied_pressure_overcomes_negative_pc():
    o = solve_mode_a(R, S, 120, MU, 1e-3, dpApplied=1e5)
    assert o["fills"] and o["tTarget"] > 0 and math.isfinite(o["tTarget"])


def test_washburn_formula():
    o = solve_mode_a(R, S, 0, MU, 1e-3)
    assert o["tTarget"] == pytest.approx(4 * MU * 1e-6 / (R * R * 2 * S / R), rel=1e-12)


def test_scaling_X_squared_and_tau_squared():
    t1 = solve_mode_a(R, S, 20, MU, 1e-3)["tTarget"]
    assert solve_mode_a(R, S, 20, MU, 2e-3)["tTarget"] == pytest.approx(4 * t1, rel=1e-12)
    assert solve_mode_a(R, S, 20, MU, 1e-3, tau=3.0)["tTarget"] == pytest.approx(9 * t1, rel=1e-12)


def test_viscosity_linear():
    t1 = solve_mode_a(R, S, 20, MU, 1e-3)["tTarget"]
    assert solve_mode_a(R, S, 20, 3 * MU, 1e-3)["tTarget"] == pytest.approx(3 * t1, rel=1e-12)


def test_zero_driving_does_not_fill():
    assert not solve_mode_a(R, S, 90, MU, 1e-3)["fills"]


@pytest.mark.parametrize("kw", [dict(r=0), dict(mu=0), dict(sigma=-1), dict(X=0), dict(tau=0.9)])
def test_mode_a_invalid(kw):
    args = dict(r=R, sigma=S, thetaDeg=30, mu=MU, X=1e-3, tau=1.0)
    args.update(kw)
    with pytest.raises(ValueError):
        solve_mode_a(**args)


@pytest.mark.parametrize("kw", [dict(r=-1), dict(mu=0), dict(sigma=-1), dict(Lp=0), dict(pg0=-1)])
def test_mode_b_invalid(kw):
    args = dict(r=R, sigma=S, thetaDeg=30, mu=MU, pg0=1e4, Lp=1e-3)
    args.update(kw)
    with pytest.raises(ValueError):
        solve_mode_b(**args)


def test_b_fillEq_formula():
    o = solve_mode_b(R, S, 30, MU, 1e4, 1e-3)
    a = 101300 + o["pc"]
    assert o["fillEq"] == pytest.approx(1 - 1e4 / a, rel=1e-12)


def test_b_no_fill_when_pg0_too_high():
    assert solve_mode_b(R, S, 30, MU, 5e5, 1e-3) == {"fills": False} or not solve_mode_b(R, S, 30, MU, 5e5, 1e-3)["fills"]


def test_b_boundary_pg0_equals_pressure_no_fill():
    pc = 2 * S * math.cos(math.radians(30)) / R
    assert not solve_mode_b(R, S, 30, MU, 101300 + pc, 1e-3)["fills"]


def test_b_numeric_matches_exact():
    for th in (0, 30, 60, 85):
        for pg0 in (0.0, 1e3, 5e4, 1e5):
            o = solve_mode_b(R, S, th, MU, pg0, 2e-3)
            if o["fills"]:
                assert o["t95"] == pytest.approx(o["t95_exact"], rel=1e-9)


def test_b_pg0_zero_matches_washburn_constant_pressure():
    # pg0=0: dp = pL+pc constant, fillEq=1, l=0.95 Lp -> Washburn with path 0.95 Lp
    o = solve_mode_b(R, S, 30, MU, 0.0, 1e-3)
    assert o["fillEq"] == 1.0
    dp = 101300 + o["pc"]
    assert o["t95"] == pytest.approx(4 * MU * (0.95e-3) ** 2 / (R * R * dp), rel=1e-9)


def test_b_independent_rk_check_in_l_variable():
    # independent check: integrate dl/dt from a series start l0 (tiny) with the original ODE
    from scipy.integrate import solve_ivp
    pg0, Lp = 2e4, 1e-3
    o = solve_mode_b(R, S, 30, MU, pg0, Lp)
    a = 101300 + o["pc"]
    l95 = 0.95 * o["fillEq"] * Lp
    l0 = 1e-9 * Lp
    t0 = 4 * MU * l0 ** 2 / (R * R * (a - pg0))  # initial Washburn start
    f = lambda t, y: [R * R * (a - pg0 / (1 - y[0] / Lp)) / (8 * MU * y[0])]
    ev = lambda t, y: y[0] - l95
    ev.terminal = True
    s = solve_ivp(f, (t0, 1e3), [l0], events=ev, rtol=1e-11, atol=1e-18, method="LSODA")
    assert s.t_events[0][0] == pytest.approx(o["t95"], rel=1e-5)


def test_b_t95_scales_Lp_squared_and_mu():
    o1 = solve_mode_b(R, S, 30, MU, 1e4, 1e-3)["t95"]
    assert solve_mode_b(R, S, 30, MU, 1e4, 2e-3)["t95"] == pytest.approx(4 * o1, rel=1e-9)
    assert solve_mode_b(R, S, 30, 2 * MU, 1e4, 1e-3)["t95"] == pytest.approx(2 * o1, rel=1e-9)


def test_b_more_trapped_gas_less_fill_longer_relative():
    assert solve_mode_b(R, S, 30, MU, 5e4, 1e-3)["fillEq"] < solve_mode_b(R, S, 30, MU, 1e4, 1e-3)["fillEq"]
