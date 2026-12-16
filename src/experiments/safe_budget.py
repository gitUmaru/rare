"""#1: a ground-truth-free safe-budget predictor from the model-independent D(N).

The two-axis decomposition says the signed rare-rate error is
    error(score, N) = D(N) + floor(score),
where D(N), the discretization curve, is model-independent (CONFOUND_TWO_AXIS.md,
MNIST_ADDITIVITY.md). A useful consequence: the gap between a sampler's rate at N steps
and its own converged rate is D(N), which does NOT depend on the model or on the true
rare rate. So we can predict the "safe budget" (the smallest N at which the rate has
settled to within a tolerance of the converged answer) using only a reference D(N) curve
and no ground truth.

Protocol, all ground-truth-free:
  * Fit D(N) once on a REFERENCE set of cases (here, half the Gaussian cases), as the
    mean of rate(N) - rate(N_ref) over those cases.
  * For a held-out case (or MNIST), observe rate at a cheap pilot budget and predict the
    safe budget N* = smallest N with |D(N)| <= tol.
  * Validate: compare N* to the ACTUAL smallest N at which |rate(N) - rate(N_ref)| <= tol
    for that held-out case, which uses its own rates only (still no true rare rate).

    PYTHONPATH=src python -m experiments.safe_budget
"""
import json
from pathlib import Path

import numpy as np
import torch

from models import GaussianMixture, load_case, manifest, rare_region
from .sweep5 import load5, rare_region5 as nearest_rare

ROOT = Path(__file__).resolve().parent.parent.parent
STEPS = [4, 8, 16, 32, 64, 128, 256]
N_REF = 256          # converged reference budget
TOL = 0.5            # pp tolerance for "settled"


def quad(T, n):
    u = torch.linspace(1.0, 0.0, n + 1, dtype=torch.float64)
    return float(T) * u ** 2


def rates_three(case):
    d = load_case(case["name"], case["split"], dtype=torch.float64)
    m = GaussianMixture(d["means"], d["weights"], d["base_variance"])
    T = d["terminal_variance"]
    return {n: rare_region(m.sample(d["terminal"], quad(T, n)), d["means"]).double().mean().item() * 100
            for n in STEPS}


def rates_five(case):
    d = load5(case["name"], case["split"])
    means, weights, bv = d["means"], d["weights"], d["base_variance"]
    m = GaussianMixture(means, weights, bv)
    T = d["terminal_variance"]
    return {n: nearest_rare(m.sample(d["terminal"], quad(T, n)), means).double().mean().item() * 100
            for n in STEPS}


def actual_safe_budget(rate_by_n):
    """Smallest N from which |rate(N') - rate(N_ref)| <= TOL for all N' >= N. Ground-truth-free."""
    conv = rate_by_n[N_REF]
    for n in STEPS:
        if all(abs(rate_by_n[k] - conv) <= TOL for k in STEPS if k >= n):
            return n
    return STEPS[-1]


def predicted_safe_budget(D):
    """Smallest N with |D(N)| <= TOL."""
    for n in STEPS:
        if abs(D[n]) <= TOL:
            return n
    return STEPS[-1]


def predicted_safe_budget_scaled(Dshape, rate_by_n, pilot=8):
    """Per-case predictor, ground-truth-free.

    The discretization curve for a case is modelled as scale * Dshape(N), where Dshape is
    the reference curve normalised to Dshape(pilot) = 1. The case's own scale is read from
    one cheap pilot pair: scale = (rate(pilot) - rate(2*pilot)) / (Dshape(pilot) - Dshape(2*pilot)).
    Then predict the smallest N with |scale * Dshape(N)| <= TOL. Uses only the case's own
    rates at `pilot` and `2*pilot`, no true rare rate.
    """
    p2 = 2 * pilot
    denom = Dshape[pilot] - Dshape[p2]
    if abs(denom) < 1e-9:
        return STEPS[-1]
    scale = (rate_by_n[pilot] - rate_by_n[p2]) / denom
    for n in STEPS:
        if abs(scale * Dshape[n]) <= TOL:
            return n
    return STEPS[-1]


def main():
    out_dir = ROOT / "results" / "safe_budget"
    out_dir.mkdir(parents=True, exist_ok=True)

    three = [c for c in manifest() if c["split"] == "development"]
    five = json.loads((ROOT / "data5" / "manifest.json").read_text())["cases"]

    # Measure rates for all cases.
    print("measuring rates (3-component)...")
    rec = [{"case": c["name"], "fam": "3comp", "rates": rates_three(c)} for c in three]
    print("measuring rates (5-component)...")
    rec += [{"case": c["name"], "fam": "5comp", "rates": rates_five(c)} for c in five]

    # Fit D(N) on a reference split: odd-indexed cases. Test on even-indexed (held-out).
    ref = rec[1::2]
    test = rec[0::2]
    D = {n: float(np.mean([r["rates"][n] - r["rates"][N_REF] for r in ref])) for n in STEPS}
    print("\nfitted D(N) on reference cases (pp):", {n: round(D[n], 2) for n in STEPS})
    # Normalised SHAPE of the discretization curve (model- and difficulty-independent).
    PILOT = 8
    Dshape = {n: D[n] / D[PILOT] for n in STEPS}
    print("normalised D-shape (relative to 8 steps):", {n: round(Dshape[n], 3) for n in STEPS})
    N_star_global = predicted_safe_budget(D)
    print(f"global predicted safe budget: N* = {N_star_global}")

    # Validate on held-out cases, both the global and the per-case scaled predictor.
    rows = []
    for r in test:
        actual = actual_safe_budget(r["rates"])
        scaled = predicted_safe_budget_scaled(Dshape, r["rates"], pilot=PILOT)
        rows.append({"case": r["case"], "fam": r["fam"], "actual_safe": actual,
                     "predicted_global": N_star_global, "predicted_scaled": scaled})
    def safe(x, key):
        return x[key] >= x["actual_safe"]
    g_safe = sum(safe(x, "predicted_global") for x in rows)
    s_safe = sum(safe(x, "predicted_scaled") for x in rows)
    s_exact = sum(x["predicted_scaled"] == x["actual_safe"] for x in rows)
    s_within1 = sum(abs(STEPS.index(x["predicted_scaled"]) - STEPS.index(x["actual_safe"])) <= 1 for x in rows)
    print(f"\nheld-out cases: {len(rows)}")
    print(f"  global predictor safe (>= actual):     {g_safe}/{len(rows)}")
    print(f"  per-case scaled predictor safe:        {s_safe}/{len(rows)}")
    print(f"  per-case scaled exact:                 {s_exact}/{len(rows)}")
    print(f"  per-case scaled within one budget tier:{s_within1}/{len(rows)}")
    print(f"  {'case':32s} {'actual':>7s} {'global':>7s} {'scaled':>7s}")
    for x in rows:
        print(f"  {x['case']:32s} {x['actual_safe']:7d} {x['predicted_global']:7d} {x['predicted_scaled']:7d}")

    result = {"D": D, "Dshape": Dshape, "pilot": PILOT, "tol_pp": TOL, "n_ref": N_REF,
              "held_out": rows, "global_safe_fraction": g_safe / len(rows),
              "scaled_safe_fraction": s_safe / len(rows),
              "scaled_exact_fraction": s_exact / len(rows),
              "scaled_within1_fraction": s_within1 / len(rows)}
    (out_dir / "summary.json").write_text(json.dumps(result, indent=2))
    (out_dir / "rates.json").write_text(json.dumps(rec, indent=2))
    print(f"\nsaved to {out_dir}")


if __name__ == "__main__":
    main()
