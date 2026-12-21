"""Measure plain two-piece budgets for the sensitivity report.

Uses only the development cases and the same starts and exact-score reference as
sensitivity_experiment. Does not run or tune the gate or touch the final split.

Run from the repository root:
    PYTHONPATH=src python -m experiments.sensitivity_budget_sweep
"""

import argparse
import json
from pathlib import Path
from statistics import mean

import torch

from models import GaussianMixture, ROOT, load_case, manifest, uniform_grid

from .sensitivity_experiment import make_grid

BUDGETS = (4, 8, 16, 32, 128)
REFERENCE_STEPS = 1024
OUTPUT = ROOT / "results" / "sensitivity_twopiece" / "plain_budgets_development.json"


@torch.no_grad()
def measure_case(case):
    data = load_case(case["name"], "development", dtype=torch.float64)
    model = GaussianMixture(data["means"], data["weights"], data["base_variance"])
    starts = data["terminal"]
    variance = data["terminal_variance"]
    fine = model.rare_region(model.sample(starts, uniform_grid(variance, REFERENCE_STEPS)))
    disagreements = {}
    for steps in BUDGETS:
        labels = model.rare_region(model.sample(starts, make_grid("two_piece", variance, steps)))
        disagreements[str(steps)] = int((labels != fine).sum().item())
    return {
        "case": case["name"],
        "n": starts.shape[0],
        "fine_rare": int(fine.sum().item()),
        "disagreements": disagreements,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    torch.set_num_threads(1)

    cases = [measure_case(case) for case in manifest() if case["split"] == "development"]
    averages = {str(n): mean(row["disagreements"][str(n)] for row in cases) for n in BUDGETS}
    result = {
        "split": "development",
        "score": "exact",
        "schedule": "two_piece",
        "reference": {"score": "exact", "schedule": "uniform", "steps": REFERENCE_STEPS},
        "mean_disagreements": averages,
        "cases": cases,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    for budget, count in averages.items():
        print(f"{budget:>3} steps: {count:.2f} disagreements per case")


if __name__ == "__main__":
    main()
