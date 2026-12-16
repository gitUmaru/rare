"""Option B: does our rare-rate over-production show up on Zhang et al.'s TID metric?

For each development case (3-component and 5-component), sample at several step counts
with the exact score and measure two things per run:
  * our signed rare-rate error (generated rare share minus the reference rare share), and
  * TID(eps) against the reference set (Zhang et al.'s collapse-error metric).
If the effect is real on their metric too, TID should rise in the same runs where our
rare-rate error is large (few steps), and fall as steps grow.

    PYTHONPATH=src python -m utils.tid_crosscheck
"""
import json
from pathlib import Path

import numpy as np
import torch

from models import GaussianMixture, load_case, manifest, rare_region, uniform_grid
from .tid import tid, auto_eps

ROOT = Path(__file__).resolve().parent.parent.parent
STEPS = [4, 8, 16, 32, 128]


def quadratic_grid(T, n):
    u = torch.linspace(1.0, 0.0, n + 1, dtype=torch.float64)
    return float(T) * u ** 2


def run_three_component():
    rows = []
    cases = [c for c in manifest() if c["split"] == "development"]
    for c in cases:
        d = load_case(c["name"], c["split"], dtype=torch.float64)
        model = GaussianMixture(d["means"], d["weights"], d["base_variance"])
        T = d["terminal_variance"]
        ref = d["reference"]
        ref_np = ref.numpy()
        true_rate = rare_region(ref, d["means"]).double().mean().item()
        eps = auto_eps(ref_np, 0.05)
        for n in STEPS:
            out = model.sample(d["terminal"], quadratic_grid(T, n))
            rate = rare_region(out, d["means"]).double().mean().item()
            # TID on a shared subsample size for comparability
            gen_np = out.numpy()
            m = min(5000, len(gen_np), len(ref_np))
            t, a_ref, a_gen = tid(ref_np[:m], gen_np[:m], eps)
            rows.append({"family": "3comp", "case": c["name"], "steps": n,
                         "rare_err_pp": (rate - true_rate) * 100, "tid": t,
                         "alpha_ref": a_ref, "alpha_gen": a_gen, "eps": eps})
        print(f"  {c['name']}: done")
    return rows


def run_five_component():
    rows = []
    cases = json.loads((ROOT / "data5" / "manifest.json").read_text())["cases"]
    for c in cases:
        dd = np.load(ROOT / "data5" / c["split"] / f"{c['name']}.npz")
        means = torch.as_tensor(dd["means"], dtype=torch.float64)
        model = GaussianMixture(means, torch.as_tensor(dd["weights"], dtype=torch.float64),
                                float(dd["base_variance"]))
        T = float(dd["terminal_variance"])
        ref = torch.as_tensor(dd["reference"], dtype=torch.float64)
        terminal = torch.as_tensor(dd["terminal"], dtype=torch.float64)
        ref_np = ref.numpy()

        def rr(x):
            d2 = ((x[:, None, :] - means[None]) ** 2).sum(2)
            return (d2.argmin(1) == 4)
        true_rate = rr(ref).double().mean().item()
        eps = auto_eps(ref_np, 0.05)
        for n in STEPS:
            out = model.sample(terminal, quadratic_grid(T, n))
            rate = rr(out).double().mean().item()
            gen_np = out.numpy()
            m = min(5000, len(gen_np), len(ref_np))
            t, a_ref, a_gen = tid(ref_np[:m], gen_np[:m], eps)
            rows.append({"family": "5comp", "case": c["name"], "steps": n,
                         "rare_err_pp": (rate - true_rate) * 100, "tid": t,
                         "alpha_ref": a_ref, "alpha_gen": a_gen, "eps": eps})
        print(f"  {c['name']}: done")
    return rows


def main():
    out_dir = ROOT / "results" / "tid"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = run_three_component() + run_five_component()
    (out_dir / "tid_rows.json").write_text(json.dumps(rows, indent=2))

    # Aggregate: mean rare-error and mean TID per (family, steps).
    import statistics
    print("\nMean rare-rate error (pp) and mean TID by step count:")
    print(f"  {'family':7s} {'steps':>6s} {'rare_err_pp':>12s} {'TID':>8s}")
    agg = {}
    for fam in ["3comp", "5comp"]:
        for n in STEPS:
            sub = [r for r in rows if r["family"] == fam and r["steps"] == n]
            err = statistics.mean(r["rare_err_pp"] for r in sub)
            tids = [r["tid"] for r in sub if not np.isnan(r["tid"])]
            tt = statistics.mean(tids) if tids else float("nan")
            agg[(fam, n)] = {"rare_err_pp": err, "tid": tt}
            print(f"  {fam:7s} {n:6d} {err:12.2f} {tt:8.3f}")
    # Correlation across all runs (do TID and rare-error move together?)
    xs = np.array([r["rare_err_pp"] for r in rows])
    ys = np.array([r["tid"] for r in rows])
    ok = ~np.isnan(ys)
    corr = float(np.corrcoef(xs[ok], ys[ok])[0, 1])
    print(f"\nPearson correlation(rare-rate error, TID) over all {ok.sum()} runs: {corr:.3f}")
    (out_dir / "tid_summary.json").write_text(json.dumps(
        {"by_steps": {f"{k[0]}_{k[1]}": v for k, v in agg.items()}, "corr_err_tid": corr}, indent=2))


if __name__ == "__main__":
    main()
