"""Do the learned schedules transfer to the MNIST latent (ten digit blobs, 7 rare)?

Umar's `latent_diffusion.py` ran the hand-made schedules on the MNIST latent. This script
reuses his saved latents and trained score network unchanged, and adds the learned
schedules (shared and network), which were trained only on three-component Gaussian
layouts with start variance 16. The hand-made schedules are rerun only as same-run
baselines, so every comparison is paired on the same starting points; seed 0 reproduces
Umar's numbers exactly.

Two adaptations, both fixed before looking at any MNIST result:
- Start variance. The MNIST latent starts at v = 64 (sigma 8), not 16 (sigma 4). A learned
  schedule is a list of step sizes in sigma that add to sigma_max, so it is stretched by
  building it with sigma_max = 8. This keeps its shape (the fraction of the sigma range each
  step covers).
- Network input. The network expects (separation, rare weight) of a three-blob layout. Its
  best-guess input here: rare weight = share of 7s in the latent data, clamped to the
  training range [0.005, 0.2]; separation = distance from the 7 centroid to the nearest
  other centroid, halved (the sigma stretch) and divided by sqrt(2) (rare-to-common distance
  in the training layouts is s * sqrt(2)), clamped to [0.4, 4].

Truth follows Umar's convention: the learned model's own 512-step uniform run from the same
starting points. Run on CPU:

    PYTHONPATH=src python -m experiments.learned_schedule_mnist
"""

import json
import math
from pathlib import Path

import numpy as np
import torch
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from models import load_checkpoint
from models.learned_schedule import grid_from_logits
from models.score_net import LearnedScore

from .latent_diffusion import REF_STEPS, TERMINAL_VAR, nearest_rare, two_piece_grid, uniform_grid
from .learned_schedule_experiment import LearnedScheduleExperiment, paired

ROOT = Path(__file__).resolve().parent.parent.parent
BUDGETS = [4, 8, 16, 32]
SEEDS = [0, 1, 2]
N_START = 5000
METHODS = ["uniform", "quadratic", "two_piece", "shared", "network"]


def network_inputs(Z, y, centroids):
    weight = float((y == 7).mean())
    d = (centroids - centroids[7]).norm(dim=1)
    d[7] = float("inf")
    sep = float(d.min()) / (math.sqrt(TERMINAL_VAR) / 4.0) / math.sqrt(2.0)
    return {"raw_rare_weight": weight, "raw_separation": sep,
            "rare_weight": min(max(weight, 0.005), 0.2), "separation": min(max(sep, 0.4), 4.0)}


def main():
    out_dir = ROOT / "results" / "learned_schedule_mnist"
    out_dir.mkdir(parents=True, exist_ok=True)
    trained = LearnedScheduleExperiment({})
    trained.setup()
    trained.train()  # loads the saved shared schedules and networks; trains nothing new

    lat = np.load(ROOT / "results" / "mnist" / "ae" / "latents.npz")
    Z = torch.as_tensor(lat["Z"], dtype=torch.float64)
    centroids = torch.as_tensor(lat["centroids"], dtype=torch.float64)
    net, meta = load_checkpoint(ROOT / "results" / "mnist" / "diffusion" / "score_net.pt")
    model = LearnedScore(net, centroids, v_min=meta["train"]["v_min"])
    data_rate = nearest_rare(Z, centroids).double().mean().item()
    inp = network_inputs(Z, lat["y"], centroids)
    print("network inputs:", inp)

    def grid(method, steps):
        if method == "uniform":
            return uniform_grid(TERMINAL_VAR, steps)
        if method == "quadratic":
            return TERMINAL_VAR * torch.linspace(1.0, 0.0, steps + 1, dtype=torch.float64) ** 2
        if method == "two_piece":
            return two_piece_grid(TERMINAL_VAR, steps)
        with torch.no_grad():
            if method == "shared":
                theta = torch.tensor(trained.params["shared"][str(steps)], dtype=torch.float64)
            else:
                theta = trained.nets[steps](inp["separation"], inp["rare_weight"])
            return grid_from_logits(theta, terminal_variance=TERMINAL_VAR)

    rows = []
    with torch.no_grad():
        for seed in SEEDS:
            gen = torch.Generator().manual_seed(seed)  # same draws as latent_diffusion.py for seed 0
            idx = torch.randint(0, len(Z), (N_START,), generator=gen)
            start = Z[idx] + math.sqrt(TERMINAL_VAR) * torch.randn(N_START, 2, generator=gen, dtype=torch.float64)
            fine = nearest_rare(model.sample(start, uniform_grid(TERMINAL_VAR, REF_STEPS)), centroids)
            p_ref = fine.double().mean().item()
            dirs = torch.randn(32, 2, generator=gen, dtype=torch.float64)
            dirs = dirs / dirs.norm(dim=1, keepdim=True)
            ref = Z[torch.randperm(len(Z), generator=gen)[:N_START]]
            ref_sorted = (ref @ dirs.T).sort(0).values
            for steps in BUDGETS:
                out, hits = {}, {}
                for m in METHODS:
                    out[m] = model.sample(start, grid(m, steps))
                    hits[m] = nearest_rare(out[m], centroids)
                for m in METHODS:
                    rows.append({"seed": seed, "steps": steps, "method": m, "p_ref": p_ref,
                                 "error_pp": 100 * (hits[m].double().mean().item() - p_ref),
                                 "sw": float(((out[m] @ dirs.T).sort(0).values - ref_sorted).abs().mean()),
                                 "vs_two_piece": paired(hits[m], hits["two_piece"]),
                                 "vs_quadratic": paired(hits[m], hits["quadratic"])})
            print(f"seed {seed}: 512-step reference rate {100 * p_ref:.3f}%")

    def sig(r, key):
        lo, hi = r[key]["ci95"]
        return lo > 0 or hi < 0

    idx = {(r["seed"], r["steps"], r["method"]): r for r in rows}
    summary = {"network_inputs": inp, "data_rate_pct": 100 * data_rate,
               "reference_rate_pct_by_seed": {s: 100 * idx[(s, 4, "uniform")]["p_ref"] for s in SEEDS},
               "by_steps": {}}
    for steps in BUDGETS:
        summary["by_steps"][str(steps)] = {}
        for m in METHODS:
            rs = [idx[(s, steps, m)] for s in SEEDS]
            tp = [idx[(s, steps, "two_piece")] for s in SEEDS]
            summary["by_steps"][str(steps)][m] = {
                "mean_signed_error_pp": float(np.mean([r["error_pp"] for r in rs])),
                "mean_abs_error_pp": float(np.mean([abs(r["error_pp"]) for r in rs])),
                "error_pp_by_seed": [r["error_pp"] for r in rs],
                "median_sw": float(np.median([r["sw"] for r in rs])),
                "seeds_better_than_two_piece": sum(abs(r["error_pp"]) < abs(t["error_pp"]) and sig(r, "vs_two_piece")
                                                   for r, t in zip(rs, tp)),
                "seeds_worse_than_two_piece": sum(abs(r["error_pp"]) > abs(t["error_pp"]) and sig(r, "vs_two_piece")
                                                  for r, t in zip(rs, tp))}
    (out_dir / "records.json").write_text(json.dumps(rows, indent=1))
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1))

    fig, ax = plt.subplots(figsize=(6, 4))
    style = {"uniform": ("C0", "--"), "quadratic": ("C1", "--"), "two_piece": ("C2", "--"),
             "shared": ("k", "-"), "network": ("C3", "-")}
    for m, (col, ls) in style.items():
        ax.plot(BUDGETS, [summary["by_steps"][str(b)][m]["mean_signed_error_pp"] for b in BUDGETS],
                color=col, ls=ls, marker="o", ms=3, lw=2 if ls == "-" else 1.2,
                label=m + (" (learned)" if ls == "-" else " (hand-made)"))
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xscale("log", base=2)
    ax.set_xticks(BUDGETS)
    ax.set_xticklabels(BUDGETS)
    ax.set_xlabel("steps")
    ax.set_ylabel("rare (digit 7) region error (pp), mean of 3 seeds")
    ax.set_title("MNIST latent: learned schedules vs hand-made", fontsize=11)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "learned_schedule_mnist.png", dpi=150)
    plt.close(fig)
    print(json.dumps({b: {m: round(v["mean_signed_error_pp"], 3) for m, v in d.items()}
                      for b, d in summary["by_steps"].items()}, indent=1))


if __name__ == "__main__":
    main()
