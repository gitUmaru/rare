"""Does the learned schedule transfer to five components (four common + one rare)?

The shared schedule and the schedule network were trained only on random three-component
layouts (two common blobs, one rare). Here they are used unchanged on Umar's five-component
development data (`data5/`, from `generate_data5.py`) and compared with the hand-made
schedules at the same number of steps. As an upper bound, a schedule is also tuned directly
on each five-component layout.

Exact score, explicit Euler, the 5,000 supplied starting points per case. The rare region is
"closest to the rare mean (index 4)". Errors are against each case's 50,000 reference points.

    PYTHONPATH=src python -m experiments.learned_schedule_five
"""

import json
import math
from pathlib import Path

import numpy as np
import torch
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from models import GaussianMixture
from models.learned_schedule import euler_sample, grid_from_logits, tau_at

from .learned_schedule_experiment import LearnedScheduleExperiment, paired
from .sweep5 import RARE_INDEX, load5, rare_region5

ROOT = Path(__file__).resolve().parent.parent.parent
BUDGETS = [4, 8, 16, 32]
HAND = ["uniform", "quadratic", "power_2", "geometric", "two_piece"]
TRANSFER = ["shared", "network"]
UPPER = "tuned_on_five"
METHODS = HAND + TRANSFER + [UPPER]
SIGMA2, T = 0.35 ** 2, 16.0


def draw5(means, weights, n, gen, extra_variance=0.0):
    comp = torch.searchsorted(torch.cumsum(weights, 0), torch.rand(n, generator=gen, dtype=torch.float64))
    comp = comp.clamp(max=len(weights) - 1)
    return means[comp] + math.sqrt(SIGMA2 + extra_variance) * torch.randn(n, 2, generator=gen, dtype=torch.float64)


def soft_rare5(x, means, tau):
    d2 = ((x[:, None, :] - means[None, :, :]) ** 2).sum(-1)
    common = torch.cat([d2[:, :RARE_INDEX], d2[:, RARE_INDEX + 1:]], dim=1).min(dim=1).values
    return torch.sigmoid((common - d2[:, RARE_INDEX]) / tau)


def tune_on_five(means, weights, separation, steps, *, iters=300, n=8192, lr=0.05, seed=0):
    """Upper bound: tune a schedule directly on one five-component layout.

    The target is the true rare-region rate, estimated once from 2,000,000 clean draws of
    the same recipe (there is no closed form for five components). Training starts are
    fresh draws, never the case files' supplied starting points.
    """
    gen = torch.Generator().manual_seed(seed)
    model = GaussianMixture(means, weights, SIGMA2)
    p = rare_region5(draw5(means, weights, 2_000_000, gen), means).double().mean().item()
    theta = torch.zeros(steps, dtype=torch.float64, requires_grad=True)
    opt = torch.optim.Adam([theta], lr=lr)
    for it in range(iters):
        x = euler_sample(model, draw5(means, weights, n, gen, T), grid_from_logits(theta))
        loss = (soft_rare5(x, means, tau_at(it, iters) * separation ** 2).mean() - p) ** 2
        opt.zero_grad()
        loss.backward()
        opt.step()
    return theta.detach(), p, iters * n * steps


def sliced(a, b, dirs):
    return float(((a @ dirs.T).sort(0).values - (b @ dirs.T).sort(0).values).abs().mean())


def main():
    out_dir = ROOT / "results" / "learned_schedule_five"
    out_dir.mkdir(parents=True, exist_ok=True)
    trained = LearnedScheduleExperiment({})
    trained.setup()
    trained.train()  # loads the saved shared schedules and networks; trains nothing new

    cases = json.loads((ROOT / "data5" / "manifest.json").read_text())["cases"]
    geoms = sorted({(c["separation"], c["rare_weight"]) for c in cases})

    tuned, tuning = {}, {}
    for gi, (s, w) in enumerate(geoms):
        d = load5(next(c["name"] for c in cases if (c["separation"], c["rare_weight"]) == (s, w)), "development")
        for steps in BUDGETS:
            print(f"tuning on five-component layout sep {s}, rare {w:.0%}, {steps} steps")
            theta, p, cost = tune_on_five(d["means"], d["weights"], s, steps, seed=100 * gi + steps)
            tuned[(s, w, steps)] = theta
            tuning[f"{s}|{w}|{steps}"] = {"logits": theta.tolist(), "target_p": p, "score_evaluations": cost}
    (out_dir / "tuned_schedules.json").write_text(json.dumps(tuning, indent=1))

    rows = []
    with torch.no_grad():
        for c in cases:
            d = load5(c["name"], c["split"])
            s, w = c["separation"], c["rare_weight"]
            model = GaussianMixture(d["means"], d["weights"], d["base_variance"])
            p_ref = rare_region5(d["reference"], d["means"]).double().mean().item()
            gen = torch.Generator().manual_seed(c["seed"])
            dirs = torch.randn(32, 2, generator=gen, dtype=torch.float64)
            dirs = dirs / dirs.norm(dim=1, keepdim=True)
            ref = d["reference"][torch.randperm(len(d["reference"]), generator=gen)[:len(d["terminal"])]]
            for steps in BUDGETS:
                out, hits = {}, {}
                for m in METHODS:
                    grid = (grid_from_logits(tuned[(s, w, steps)]) if m == UPPER
                            else trained.grid(m, steps, s, w))
                    out[m] = model.sample(d["terminal"], grid)
                    hits[m] = rare_region5(out[m], d["means"])
                for m in METHODS:
                    rows.append({"case": c["name"], "separation": s, "weight": w, "seed": c["seed"],
                                 "steps": steps, "method": m, "p_ref": p_ref,
                                 "error_pp": 100 * (hits[m].double().mean().item() - p_ref),
                                 "sw": sliced(out[m], ref, dirs),
                                 "vs_quadratic": paired(hits[m], hits["quadratic"]),
                                 "vs_two_piece": paired(hits[m], hits["two_piece"])})
    (out_dir / "records.json").write_text(json.dumps(rows, indent=1))

    def sig_better(r, key, base):
        lo, hi = r[key]["ci95"]
        return abs(r["error_pp"]) < abs(base["error_pp"]) and (lo > 0 or hi < 0)

    def sig_worse(r, key, base):
        lo, hi = r[key]["ci95"]
        return abs(r["error_pp"]) > abs(base["error_pp"]) and (lo > 0 or hi < 0)

    idx = {(r["case"], r["steps"], r["method"]): r for r in rows}
    summary = {"overall": {}, "by_geometry": {}}
    for steps in BUDGETS:
        summary["overall"][str(steps)] = {}
        for m in METHODS:
            rs = [r for r in rows if r["steps"] == steps and r["method"] == m]
            q = [idx[(r["case"], steps, "quadratic")] for r in rs]
            tp = [idx[(r["case"], steps, "two_piece")] for r in rs]
            summary["overall"][str(steps)][m] = {
                "mean_abs_error_pp": float(np.mean([abs(r["error_pp"]) for r in rs])),
                "median_sw": float(np.median([r["sw"] for r in rs])),
                "better_than_quadratic": sum(sig_better(r, "vs_quadratic", b) for r, b in zip(rs, q)),
                "worse_than_quadratic": sum(sig_worse(r, "vs_quadratic", b) for r, b in zip(rs, q)),
                "better_than_two_piece": sum(sig_better(r, "vs_two_piece", b) for r, b in zip(rs, tp)),
                "worse_than_two_piece": sum(sig_worse(r, "vs_two_piece", b) for r, b in zip(rs, tp)),
                "n_cases": len(rs)}
        for s, w in geoms:
            key = f"sep {s}, rare {w:.0%}"
            summary["by_geometry"].setdefault(key, {})[str(steps)] = {
                m: float(np.mean([r["error_pp"] for r in rows if r["steps"] == steps and r["method"] == m
                                  and r["separation"] == s and r["weight"] == w])) for m in METHODS}
    summary["tuning_cost_score_evaluations"] = {k: v["score_evaluations"] for k, v in tuning.items()}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1))

    fig, axes = plt.subplots(1, len(geoms), figsize=(4.2 * len(geoms), 3.6))
    style = {"uniform": ("C0", "--"), "quadratic": ("C1", "--"), "two_piece": ("C2", "--"),
             "shared": ("k", "-"), "network": ("C3", "-"), UPPER: ("C4", ":")}
    for ax, (s, w) in zip(axes, geoms):
        g = summary["by_geometry"][f"sep {s}, rare {w:.0%}"]
        for m, (col, ls) in style.items():
            ax.plot(BUDGETS, [g[str(b)][m] for b in BUDGETS], color=col, ls=ls, marker="o", ms=3,
                    lw=2 if ls == "-" else 1.2, label=m)
        ax.axhline(0, color="k", lw=0.5)
        ax.set_xscale("log", base=2)
        ax.set_xticks(BUDGETS)
        ax.set_xticklabels(BUDGETS)
        ax.set_title(f"five blobs: sep {s}, rare {w:.0%}", fontsize=10)
        ax.set_xlabel("steps")
    axes[0].set_ylabel("rare-region error (pp), mean of 3 seeds")
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "learned_schedule_five.png", dpi=150)
    plt.close(fig)
    print(json.dumps(summary["overall"], indent=1))


if __name__ == "__main__":
    main()
