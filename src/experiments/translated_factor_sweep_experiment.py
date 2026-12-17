"""Repeat factor sweep Figures 1 and 2 by translating posterior-labeled samples."""

import csv

import numpy as np
import torch
from scipy.special import softmax

from models import ROOT, GaussianMixture, rare_region
from models.learned_schedule import SIGMA, draw_starts
from .factor_sweep_experiment import (
    COMPARISON_BUDGETS, FactorSweepExperiment, build_mixture, exact_region_probability,
)


SOURCE = 4.0


def posterior(points, means, weights):
    """Component probabilities under the clean mixture, at noise variance zero."""
    distance2 = ((points[:, None, :] - means) ** 2).sum(axis=2)
    return softmax(np.log(weights) - distance2 / (2 * SIGMA ** 2), axis=1)


def translated_records(sweep):
    i = sweep.separations.index(SOURCE)
    for j, weight in enumerate(sweep.weights):
        means, weights = build_mixture(SOURCE, weight)
        model = GaussianMixture(means, weights, sweep.sigma ** 2)
        # Match the original factor sweep's starting draws at s = 4.
        gen = torch.Generator().manual_seed(sweep.seed + 1000 * i + j)
        start = draw_starts(means, weights, sweep.n, gen, sweep.terminal_variance, sweep.sigma)
        # Pair the categorical draws across schedules and budgets within each weight.
        uniforms = torch.rand(sweep.n, generator=gen, dtype=torch.float64)
        for schedule in [*sweep.schedules, *sweep.learned_schedules]:
            for steps in sweep.comparison_budgets:
                grid = sweep._grid(schedule, steps, SOURCE, weight)
                points = model.sample(start, grid)
                probs = posterior(points.numpy(), means.numpy(), weights.numpy())
                cdf = torch.from_numpy(np.cumsum(probs, axis=1)[:, :-1])
                labels = (uniforms[:, None] >= cdf).sum(dim=1)
                counts = torch.bincount(labels, minlength=3).tolist()
                for s in sweep.separations:
                    target, _ = build_mixture(s, weight)
                    shifted = points + (target - means)[labels]
                    hits = rare_region(shifted, target)
                    p = exact_region_probability(s, weight, sweep.sigma)
                    q = int(hits.sum()) / sweep.n
                    yield dict(separation=s, weight=weight, schedule=schedule, steps=steps,
                               n=sweep.n, left=counts[0], right=counts[1], rare=counts[2],
                               hits=int(hits.sum()), hits_from_rare=int((hits & (labels == 2)).sum()),
                               p=p, q=q, error_pp=100 * (q - p), ratio=q / p)
        print(f"Finished weight {weight:g}", flush=True)


def main():
    sweep = FactorSweepExperiment({
        "schedules": ["uniform"], "extra_schedules": [], "budgets": COMPARISON_BUDGETS,
        "out_dir": ROOT / "results" / "translated_factor_sweep",
        "fig_dir": ROOT / "figures" / "translated_factor_sweep",
    })
    sweep.setup()
    sweep.train()
    records = list(translated_records(sweep))
    with (sweep.out_dir / "records.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    sweep.figure_heatmaps(records)
    sweep.figure_heatmaps(records, relative=True)
    sweep.figure_curves(records)
    sweep.figure_curves(records, ratio=True)


if __name__ == "__main__":
    main()
