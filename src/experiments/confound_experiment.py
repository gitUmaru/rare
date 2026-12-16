"""Two-axis confound study: discretization vs model bias.

The rare-region error has two independent causes, and this study turns each on and off
on its own axis:

  * discretization error (sampler-side, pushes mass INTO the rare wedge): set by the
    step count. Many steps off, few steps on.
  * model bias (model-side, majority pull): set by the score. Exact score off, then a
    strong (M5), mid, and weak network turn it up.

For every (score, steps, schedule) cell it reports the SIGNED rare-rate error against the
exact-score 1,024-step run, so the two axes can be read on one ruler and we can see
whether they cancel or compound. It also reports, at a fixed checkpoint, the AUROC of two
detectors that target opposite axes:

  * point-side sensitivity (nudge the point): targets discretization.
  * minority score (double-Tweedie): targets model bias.

so we can show where each detector is informative and where it misleads.

    PYTHONPATH=src python -m experiments.confound_experiment
"""
import argparse
import json
import math
from pathlib import Path

import torch

from models import GaussianMixture, ROOT, load_case, manifest, uniform_grid
from models.score_net import LearnedScore, load_checkpoint
from .sensitivity_experiment import auroc, make_grid

SCORES = {
    "exact": None,
    "m5": "results/learned_score/checkpoints",
    "mid": "results/learned_score_mid/checkpoints",
    "weak": "results/learned_score_weak/checkpoints",
}
STEPS = [4, 8, 16, 32, 128]
SCHEDULES = ["uniform", "two_piece"]
REF_STEPS = 1024
CHECKPOINT_FRAC = 0.5   # detector checkpoint: half-way through the fast walk
K = 4
REL = 0.2


def build_for(score_key, d, name):
    if score_key == "exact":
        return GaussianMixture(d["means"], d["weights"], d["base_variance"])
    net, meta = load_checkpoint(ROOT / SCORES[score_key] / f"{name}.pt")
    return LearnedScore(net, d["means"], v_min=meta["train"]["v_min"])


def tweedie(model, x, v):
    return x + v * model.score(x, v)


def point_sensitivity(model, means, x0, v0, var, schedule, gen):
    from models import rare_region
    grid = make_grid(schedule, v0, 16)
    base = rare_region(model.sample(x0, grid), means)
    z = torch.randn(K * x0.shape[0], x0.shape[1], dtype=x0.dtype, generator=gen)
    kicked = x0.repeat(K, 1) + z * REL * var ** 0.5
    labels = rare_region(model.sample(kicked, grid), means).reshape(K, -1)
    return (labels != base[None]).double().mean(0)


def minority_score(model, x0, v0, gen):
    xhat0 = tweedie(model, x0, v0)
    s = max(v0 * 0.25, 1e-3)
    noise = torch.randn(x0.shape, dtype=x0.dtype, generator=gen)
    return (xhat0 - tweedie(model, xhat0 + math.sqrt(s) * noise, s)).norm(dim=1)


def analyze_case(c, out_dir):
    from models import rare_region
    d = load_case(c["name"], c["split"], dtype=torch.float64)
    means = d["means"]
    T = float(d["terminal_variance"])
    base = float(d["base_variance"])
    terminal = d["terminal"]
    exact = GaussianMixture(d["means"], d["weights"], d["base_variance"])
    # Exact truth: the real rare rate from the 1,024-step exact-score run.
    fine = rare_region(exact.sample(terminal, uniform_grid(T, REF_STEPS)), means)
    true_rate = fine.double().mean().item()
    gen = torch.Generator().manual_seed(1000 * c["seed"] + 7)

    cells = []
    for score_key in SCORES:
        model = build_for(score_key, d, c["name"])
        for schedule in SCHEDULES:
            for steps in STEPS:
                grid = make_grid(schedule, T, steps)
                out = model.sample(terminal, grid)
                lab = rare_region(out, means)
                signed = (lab.double().mean().item() - true_rate) * 100
                cell = {
                    "score": score_key, "schedule": schedule, "steps": steps,
                    "rate_pct": lab.double().mean().item() * 100,
                    "signed_error_pct": signed,
                    "fast_rare": int(lab.sum()), "spurious": int((lab & ~fine).sum()),
                }
                # Detectors at a mid checkpoint, only for the fast budgets where the
                # fast-rare group is large enough and only for learned scores (minority
                # needs a network). Point sensitivity works for any model.
                if steps in (4, 8):
                    xs = terminal
                    kck = max(1, int(round(CHECKPOINT_FRAC * steps)))
                    for k in range(kck):
                        xs = model.sample(xs, grid[k:k + 2])
                    v0 = float(grid[kck])
                    grp = rare_region(model.sample(xs, make_grid(schedule, v0, steps - kck)), means)
                    spur = (grp & ~fine)
                    if int(grp.sum()) > 30 and int(spur.sum()) > 5:
                        ps = point_sensitivity(model, means, xs, v0, base + v0, schedule, gen)
                        cell["auroc_point"] = auroc(ps[grp], spur[grp].double())
                        if score_key != "exact":
                            ms = minority_score(model, xs, v0, gen)
                            cell["auroc_minority"] = auroc(ms[grp], spur[grp].double())
                cells.append(cell)

    result = {"case": c["name"], "true_rate_pct": true_rate * 100, "cells": cells}
    (out_dir / f"{c['name']}.json").write_text(json.dumps(result, indent=2))
    print(f"  {c['name']}: true rare {true_rate*100:.2f}%")
    return result


def aggregate(results):
    """Mean each cell metric over cases, keyed by (score, schedule, steps)."""
    from collections import defaultdict
    buckets = defaultdict(list)
    for r in results:
        for cell in r["cells"]:
            buckets[(cell["score"], cell["schedule"], cell["steps"])].append(cell)
    summary = []
    for key, cells in buckets.items():
        score, schedule, steps = key
        row = {"score": score, "schedule": schedule, "steps": steps}
        for m in ("signed_error_pct", "rate_pct", "auroc_point", "auroc_minority"):
            vals = [cell[m] for cell in cells if m in cell and cell[m] is not None
                    and not (isinstance(cell[m], float) and math.isnan(cell[m]))]
            row[m] = sum(vals) / len(vals) if vals else None
        summary.append(row)
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cases", nargs="+")
    p.add_argument("--out-dir", default=str(ROOT / "results" / "confound"))
    a = p.parse_args()
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cases = [c for c in manifest() if c["split"] == "development"]
    if a.cases:
        cases = [c for c in cases if c["name"] in a.cases]

    results = [analyze_case(c, out_dir) for c in cases]
    summary = aggregate(results)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))

    # Print the signed-error surface.
    print("\nSigned rare-rate error (pp) vs exact truth, mean over cases:")
    for schedule in SCHEDULES:
        print(f"\n  schedule = {schedule}")
        header = "    " + f"{'score':>6s}" + "".join(f"{f'{s}st':>9s}" for s in STEPS)
        print(header)
        for score in SCORES:
            cells = {r["steps"]: r["signed_error_pct"] for r in summary
                     if r["score"] == score and r["schedule"] == schedule}
            print("    " + f"{score:>6s}" + "".join(f"{cells.get(s, float('nan')):9.2f}" for s in STEPS))

    # Print detector AUROC at the fast budgets.
    print("\nDetector AUROC within fast-rare group (vs exact truth), mean over cases:")
    print("  point-side (targets discretization) / minority (targets bias):")
    for schedule in SCHEDULES:
        for steps in (4, 8):
            print(f"\n  schedule = {schedule}, {steps} steps")
            for score in SCORES:
                row = next((r for r in summary if r["score"] == score
                            and r["schedule"] == schedule and r["steps"] == steps), None)
                if not row:
                    continue
                pt = row.get("auroc_point")
                mn = row.get("auroc_minority")
                pt_s = f"{pt:.3f}" if pt is not None else "  -  "
                mn_s = f"{mn:.3f}" if mn is not None else "  -  "
                print(f"    {score:>6s}:  point {pt_s}   minority {mn_s}")


if __name__ == "__main__":
    main()
