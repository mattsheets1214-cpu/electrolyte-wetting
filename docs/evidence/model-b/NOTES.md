# Model B notes
- Mode A: closed form t = 4*mu*(tau*X)^2/(r^2*dp) from l*dl/dt = r^2*dp/(8mu).
- Mode B numerics: DOP853 (rtol 1e-12) on dt/dlam = K*lam/dp(lam), K = 8 mu Lp^2/r^2, dp = pL+pc-pg0/(1-lam).
  Using lam as independent variable removes the l=0 singularity (dt/dlam -> 0), so integration starts exactly at lam=0 with no regularisation.
- t95_exact: closed form with a=pL+pc, leq=1-pg0/a, u1=0.05*leq, c=leq(1-leq):
  t = (K/a)[c ln(leq/u1) + (2leq-1)(leq-u1) - (leq^2-u1^2)/2]. Agrees with numeric to 1e-9.
- Assumptions: fills only if strictly pL+pc-pg0>0; pc forced to 0 if |cos|<1e-12; sigma=0 gives pc=0; extra keys pc returned in Mode B and when not filling.
- Tests: 26 pytest, all pass.
