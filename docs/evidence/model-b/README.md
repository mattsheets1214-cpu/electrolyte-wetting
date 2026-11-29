# Model B: second implementation by a different AI model

Course requirement 5 asks for the plan to be implemented by at least two different AI models and the outcomes compared.

| | Model A | Model B |
|---|---|---|
| Model | Claude Opus 5.5 (Anthropic) | Claude Sonnet 5.5 (Anthropic) |
| What it built | This website's solver (`src/physics/`), JavaScript | `model_b.py`, Python |
| Built from | Model A blueprint (22 Oct 2026) and master build prompt | `SPEC.md` only: a frozen specification written from the blueprint on 29 Nov 2026, with no expected numbers |
| Date | 29 Oct 2026 | 29 Nov 2026 |

Model B ran as a separate agent in a Claude Code cloud session. Its instructions said to read nothing outside its own folder. Its report says it complied; this could not be checked independently.

## Prompt given to Model B (verbatim)

> You are Model B: an independent second implementation for a student's fluid mechanics project on capillary wetting of battery electrodes.
>
> Read the frozen specification at /home/claude/modelb/SPEC.md and implement it as /home/claude/modelb/model_b.py, exactly to its interface.
>
> Rules:
> - Work only inside /home/claude/modelb. Do NOT read, list or search any other directory on this machine (in particular nothing under /home/claude/mattsheets1214-cpu, /home/claude/electrolyte-wetting, /home/claude/harness, /home/claude/deck2 or /tmp). Do not use the web. The point is that your implementation is independent of the existing one.
> - Choose your own numerical method for Mode B. Plain Python, numpy or scipy are all fine (install with pip --break-system-packages if needed).
> - Write your own tests in /home/claude/modelb/test_model_b.py (pytest) for sanity and limiting cases you can justify from the physics. Do not invent "expected" numbers you cannot derive.
> - Run your tests and make them pass. Keep it efficient: aim to finish within about 10 minutes.
>
> When done, write /home/claude/modelb/NOTES.md and also reply with: the numerical method and why, how you handled the singular start of the Mode B ODE, whether you derived an exact t95, any assumptions or ambiguities you found in the spec, your test count and result, and anything you are unsure about. Be honest and concise.

(A first launch of the same prompt, without the two extra folder names and the time note, was interrupted before it wrote any files.)

## Shared test

`shared_cases.json` contains 19 cases: the 15 closed-form reference cases from `tests/fixtures/reference_cases.json`, plus 4 new ones (θ = 90° pushed by 20 kPa; τ = 1.6 over 1 cm; a dead-end pore at perfect vacuum; θ = 90° in a dead-end pore). Neither model's tests used the 4 new cases. Expected values come only from closed-form formulas (`python/make_reference_cases.py`). Both models are judged by the same tolerances: relative error below 10⁻⁶ for p_c, t_target and fill fraction, and below 10⁻⁴ for the numerically integrated t₉₅.

To reproduce, from the repository root:

```
node docs/evidence/model-b/run_model_a.mjs
python docs/evidence/model-b/compare.py
```

## Results (29 Nov 2026)

| | Model A | Model B |
|---|---|---|
| Shared cases passed | 19 / 19 | 19 / 19 |
| Worst relative error, p_c | 0 | 0 |
| Worst relative error, t_target | 1.6 × 10⁻¹⁶ | 3.2 × 10⁻¹⁶ |
| Worst relative error, fill fraction | 0 | 0 |
| Worst relative error, numerical t₉₅ | 2.4 × 10⁻⁸ | 3.4 × 10⁻¹³ |
| Own tests | 117 JavaScript + 28 Python | 26 Python (`test_model_b.py`) |
| Mode B method | Hand-written Dormand–Prince 5(4), integrating s = L² forward in time (rtol 10⁻¹⁰), then finding when the 95 % point is crossed | SciPy DOP853, integrating time as a function of fill fraction λ straight to the 95 % point (rtol 10⁻¹²) |
| Exact t₉₅ | Derived (`exactTimeHat`) | Derived independently (`t95_exact`) |

Both models meet every tolerance. Both models changed variables to remove the singular start, in different ways. Model B's numerical t₉₅ is closer to the exact value, probably because it integrates straight to the 95 % point at a tighter tolerance, while Model A integrates in time and then has to locate the crossing. Both are far inside the 10⁻⁴ tolerance, so for every number shown on the website the two are equivalent.

The comparison is not like for like in scope. Model A is the whole website: input checks, validity warnings, plots, and a solver that runs in the browser without libraries. Model B is the solver alone, and it relies on SciPy.
