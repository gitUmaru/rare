"""Error-vs-steps sweep on the five-component data, with exact and learned score.

Tests whether the three-component findings generalize to a non-bimodal layout (four
common Gaussians plus one rare). For each case it runs the exact-score sampler across
step counts and both schedules, and reports the signed rare-region error against the
closed-form-free truth (the 1,024-step exact run), plus the point-side sensitivity AUROC
for predicting spurious rares. No network is trained here; the exact score is enough to
test the sampler-side findings.

    PYTHONPATH=src python -m experiments.sweep5
"""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from models import GaussianMixture, uniform_grid
from .sensitivity_experiment import auroc, make_grid

ROOT = Path(__file__).resolve().parent.parent.parent
STEPS = [4, 8, 16, 32, 128]
SCHEDULES = ["uniform", "two_piece"]
REF_STEPS = 1024
RARE_INDEX = 4


def rare_region5(x, means):
    d2 = ((x[:, None, :] - means[None, :, :]) ** 2).sum(dim=2)
    return d2.argmin(dim=1) == RARE_INDEX


def load5(name, split):
    d = np.load(ROOT / "data5" / split / f"{name}.npz")
    return {
        "means": torch.as_tensor(d["means"], dtype=torch.float64),
        "weights": torch.as_tensor(d["weights"], dtype=torch.float64),
        "base_variance": float(d["base_variance"]),
        "terminal_variance": float(d["terminal_variance"]),
        "reference": torch.as_tensor(d["reference"], dtype=torch.float64),
        "terminal": torch.as_tensor(d["terminal"], dtype=torch.float64),
    }


def analyze(case, out_dir):
    d = load5(case["name"], case["split"])
    means = d["means"]
    model = GaussianMixture(d["means"], d["weights"], d["base_variance"])
    T = d["terminal_variance"]
    terminal = d["terminal"]
    # Truth: the rare-region rate from the 1,024-step exact run (and the reference set,
    # which agree up to sampling noise). We report against the reference rate.
    true_rate = rare_region5(d["reference"], means).double().mean().item()
    gen = torch.Generator().manual_seed(1000 * case["seed"] + 7)

    cells = []
    for schedule in SCHEDULES:
        for steps in STEPS:
            out = model.sample(terminal, make_grid(schedule, T, steps))
            lab = rare_region5(out, means)
            cell = {"schedule": schedule, "steps": steps,
                    "rate_pct": lab.double().mean().item() * 100,
                    "signed_error_pct": (lab.double().mean().item() - true_rate) * 100,
                    "fast_rare": int(lab.sum()), "spurious": None, "auroc_point": None}
            if steps in (4, 8):
                # point-side sensitivity at a mid checkpoint, graded vs the 1,024-step truth
                fine = rare_region5(model.sample(terminal, uniform_grid(T, REF_STEPS)), means)
                xs = terminal
                kck = max(1, steps // 2)
                grid = make_grid(schedule, T, steps)
                for k in range(kck):
                    xs = model.sample(xs, grid[k:k + 2])
                v0 = float(grid[kck]); var = d["base_variance"] + v0
                grp = rare_region5(model.sample(xs, make_grid(schedule, v0, steps - kck)), means)
                spur = grp & ~fine
                if int(grp.sum()) > 30 and int(spur.sum()) > 5:
                    z = torch.randn(4 * len(xs), 2, dtype=xs.dtype, generator=gen)
                    kicked = xs.repeat(4, 1) + z * 0.2 * var ** 0.5
                    base = rare_region5(model.sample(xs, make_grid(schedule, v0, 16)), means)
                    pl = rare_region5(model.sample(kicked, make_grid(schedule, v0, 16)), means).reshape(4, -1)
                    ps = (pl != base[None]).double().mean(0)
                    cell["spurious"] = int(spur.sum())
                    cell["auroc_point"] = auroc(ps[grp], spur[grp].double())
            cells.append(cell)
    result = {"case": case["name"], "separation": case["separation"],
              "rare_weight": case["rare_weight"], "true_rate_pct": true_rate * 100, "cells": cells}
    (out_dir / f"{case['name']}.json").write_text(json.dumps(result, indent=2))
    print(f"  {case['name']}: true rare {true_rate*100:.2f}%")
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out-dir", default=str(ROOT / "results" / "sweep5"))
    a = p.parse_args()
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cases = json.loads((ROOT / "data5" / "manifest.json").read_text())["cases"]
    results = [analyze(c, out_dir) for c in cases]

    # Aggregate by (separation, schedule, steps): mean signed error and point AUROC.
    from collections import defaultdict
    agg = defaultdict(list)
    for r in results:
        for c in r["cells"]:
            agg[(r["separation"], c["schedule"], c["steps"])].append(c)
    summary = []
    for (sep, sch, st), cs in agg.items():
        row = {"separation": sep, "schedule": sch, "steps": st,
               "signed_error_pct": float(np.mean([c["signed_error_pct"] for c in cs]))}
        pts = [c["auroc_point"] for c in cs if c["auroc_point"] is not None]
        row["auroc_point"] = float(np.mean(pts)) if pts else None
        summary.append(row)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))

    print("\nSigned rare-region error (pp) vs exact truth, mean over the 3 seeds:")
    for sep in [0.8, 2.0]:
        for sch in SCHEDULES:
            cells = {r["steps"]: r["signed_error_pct"] for r in summary
                     if r["separation"] == sep and r["schedule"] == sch}
            label = f"sep {sep} ({'overlap' if sep < 1.5 else 'separated'}), {sch}"
            print(f"  {label:28s}" + "".join(f"{cells.get(s, float('nan')):8.2f}" for s in STEPS))
    print("  " + " " * 28 + "".join(f"{str(s)+'st':>8s}" for s in STEPS))
    print("\nPoint-side sensitivity AUROC (spurious rares) at fast budgets:")
    for sep in [0.8, 2.0]:
        for sch in SCHEDULES:
            cells = {r["steps"]: r["auroc_point"] for r in summary
                     if r["separation"] == sep and r["schedule"] == sch and r["steps"] in (4, 8)}
            label = f"sep {sep}, {sch}"
            print(f"  {label:28s}" + "".join(f"{(cells.get(s) or float('nan')):8.3f}" for s in [4, 8]))


if __name__ == "__main__":
    main()
