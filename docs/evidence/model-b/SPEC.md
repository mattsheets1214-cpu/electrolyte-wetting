# Frozen specification — capillary penetration of electrolyte into a single pore

Frozen 2026-11-29. Written from the Model A engineering blueprint (22 Oct 2026). This is the only
description of the problem given to the second implementation (Model B). It does not include any
expected numerical results.

All inputs and outputs are in SI units (m, Pa, Pa·s, N/m, s). Contact angle is in degrees.

## Physics shared by both modes

- Liquid–gas surface tension `sigma` (N/m), static contact angle `thetaDeg`, pore radius `r`.
- Capillary pressure from Young–Laplace for a cylindrical pore with a spherical meniscus:
  `pc = 2 * sigma * cos(theta) / r`. Positive for a wetting liquid (theta < 90°), negative for
  theta > 90°, and exactly 0 at theta = 90° (do not return a tiny round-off value there).
- Flow behind the meniscus is fully developed Hagen–Poiseuille flow in the cylinder. The liquid
  column of length `l` moves at the mean velocity `dl/dt = r^2 * Δp / (8 * mu * l)`, where `Δp`
  is the net pressure pushing the column in. Inertia, gravity and dynamic contact angle are neglected.

## Mode A — open capillary (Lucas–Washburn)

Inputs: `r, sigma, thetaDeg, mu, X, dpApplied, tau`.
- `X` — straight-line depth into the electrode that must be reached.
- `dpApplied` — extra applied pressure pushing the liquid in (Pa, may be 0).
- `tau` — tortuosity, defined as (pore path length) / (straight-line depth), `tau >= 1`.
  The liquid must travel a path length `tau * X` to reach depth `X`.
- The far end of the pore is open, so gas ahead of the liquid stays at the reservoir pressure.
  The net driving pressure is `Δp = pc + dpApplied`, constant in time.

Outputs (a dict):
- `fills` (bool) — true only if `Δp > 0`.
- `pc` (float) — capillary pressure.
- `tTarget` (float) — time for the liquid to reach depth `X` starting from `l = 0` at `t = 0`.
  `float('inf')` when `fills` is false.

## Mode B — dead-end pore with trapped gas

Inputs: `r, sigma, thetaDeg, mu, pg0, Lp, pL`.
- `Lp` — length of a dead-end pore (closed at the far end).
- `pg0` — initial absolute pressure of non-condensable gas sealed in the pore when liquid first
  covers its mouth (e.g. after the cell is evacuated).
- `pL` — absolute pressure of the liquid reservoir at the pore mouth after venting (e.g. 101300 Pa).
- The trapped gas is compressed isothermally (Boyle's law) as liquid enters: with fill fraction
  `λ = l / Lp`, the gas pressure is `pg = pg0 / (1 - λ)`. Gas does not dissolve; no solvent vapour.
- The net driving pressure on the column is `Δp = pL + pc - pg`.

Outputs (a dict):
- `fills` (bool) — true only if liquid enters at all, i.e. `pL + pc - pg0 > 0`.
- `fillEq` (float) — equilibrium fill fraction λ where the net pressure reaches zero.
- `t95` (float) — time from `l = 0` to reach 95 % of `fillEq` (λ = 0.95 · fillEq).
  It must come from numerically integrating the ODE above. You may also return an exact
  closed-form value as `t95_exact` if you derive one; it is optional.
- When `fills` is false, return `{"fills": False}` (other keys optional).

Note the ODE is singular at `l = 0` (infinite velocity); handle the start sensibly and say how.

## Required interface

A single Python 3 module `model_b.py` with:

```python
def solve_mode_a(r, sigma, thetaDeg, mu, X, dpApplied=0.0, tau=1.0) -> dict: ...
def solve_mode_b(r, sigma, thetaDeg, mu, pg0, Lp, pL=101300.0) -> dict: ...
```

Invalid physical inputs (r <= 0, mu <= 0, sigma < 0, X <= 0, Lp <= 0, tau < 1, pg0 < 0) raise `ValueError`.

## Acceptance

The implementations are judged by one shared test harness the author holds, which calls these
functions on a set of cases. Tolerances (relative): `pc`, `tTarget`, `fillEq` within 1e-6;
`t95` within 1e-4.
