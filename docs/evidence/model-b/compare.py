"""Run Model B on shared_cases.json and compare both models with the closed-form expected values.

From the repository root:
    node docs/evidence/model-b/run_model_a.mjs
    python docs/evidence/model-b/compare.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model_b  # noqa: E402

TOL = {"pc": 1e-6, "tTarget": 1e-6, "fillEq": 1e-6, "t95": 1e-4}
cases = json.loads((HERE / "shared_cases.json").read_text())
res_a = json.loads((HERE / "model_a_results.json").read_text())


def rel(x, y):
    return 0.0 if x == y else abs(x - y) / abs(y)


summary = {"Model A": [0, 0], "Model B": [0, 0]}
worst = {"Model A": {}, "Model B": {}}
for mode, fn, keys in (("modeA", model_b.solve_mode_a, ["pc", "tTarget"]),
                       ("modeB", model_b.solve_mode_b, ["fillEq", "t95"])):
    for case, a in zip(cases[mode], res_a[mode]):
        b = fn(**case["inputs"])
        exp = case["expected"]
        for label, out in (("Model A", a), ("Model B", b)):
            ok = out["fills"] == exp["fills"]
            if exp["fills"]:
                for k in keys:
                    r = rel(out[k], exp[k])
                    worst[label][k] = max(worst[label].get(k, 0.0), r)
                    ok = ok and r < TOL[k]
            summary[label][0] += ok
            summary[label][1] += 1
            if not ok:
                print("FAIL", label, mode, case["name"])
for label in summary:
    p, n = summary[label]
    print(f"{label}: {p}/{n} cases pass; worst relative error",
          {k: f"{v:.1e}" for k, v in worst[label].items()})
