"""Learn where the sampler's steps go, and compare against the hand-made schedules.

Three levels, all trained by gradient descent through the Euler sampler with the exact score:
  1. per layout: one schedule tuned for each of the 60 factor-sweep layouts (needs the layout);
  2. shared: one schedule for every layout, trained on random layouts (needs nothing);
  3. network: a small MLP mapping (separation, rare weight) to a schedule.

Evaluation uses fresh starting points that training never saw, on the 60 factor-sweep
layouts, and the 12 development cases with both the exact and the M5 learned score.

Run with `PYTHONPATH=src python -m experiments.learned_schedule_experiment`.
"""

import json
import math
from pathlib import Path

import numpy as np
import torch
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from models import GaussianMixture, ROOT, load_case, manifest, quadratic_grid, rare_region, uniform_grid
from models.learned_schedule import (SIGMA, TERMINAL_VARIANCE, build_mixture, draw_starts, euler_sample,
                                     exact_region_probability, fit_layout, fit_network, fit_shared,
                                     grid_from_logits, ScheduleNet)
from models.score_net import LearnedScore, load_checkpoint

from .experiment_abc import Experiment
from .factor_sweep_experiment import edm_grid, geometric_grid, power_grid, two_piece_grid

HAND = ["uniform", "quadratic", "power_1.5", "power_2", "power_4", "edm_7", "geometric", "two_piece"]
LEARNED = ["shared", "network", "per_layout"]


def hand_grid(name, steps, T=TERMINAL_VARIANCE):
    return {"uniform": lambda: uniform_grid(T, steps), "quadratic": lambda: quadratic_grid(T, steps),
            "power_1.5": lambda: power_grid(T, steps, 1.5), "power_2": lambda: power_grid(T, steps, 2.0),
            "power_4": lambda: power_grid(T, steps, 4.0), "edm_7": lambda: edm_grid(T, steps, 7.0),
            "geometric": lambda: geometric_grid(T, steps, 0.1), "two_piece": lambda: two_piece_grid(T, steps)}[name]()


def paired(a, b):
    d = a.double() - b.double()
    m, se = d.mean().item(), d.std(unbiased=True).item() / math.sqrt(len(d))
    return {"diff": m, "ci95": [m - 1.96 * se, m + 1.96 * se]}


class LearnedScheduleExperiment(Experiment):
    def __init__(self, config=None):
        config = config or {}
        super().__init__(config)
        self.budgets = config.get("budgets", [4, 8, 16, 32])
        self.separations = config.get("separations", [0.4, 0.6, 0.8, 1.0, 1.2, 1.6, 2.0, 2.4, 3.2, 4.0])
        self.weights = config.get("weights", [0.005, 0.01, 0.02, 0.05, 0.1, 0.2])
        self.n_eval = config.get("n_eval", 100_000)
        self.n_sw = config.get("n_sw", 20_000)
        self.n_proj = config.get("n_proj", 32)
        self.retrain = config.get("retrain", False)
        self.frozen = config.get("frozen", False)
        self.out_dir = Path(config.get("out_dir", ROOT / "results" / "learned_schedule"))
        self.fig_dir = Path(config.get("fig_dir", ROOT / "figures"))

    def setup(self):
        (self.out_dir / "networks").mkdir(parents=True, exist_ok=True)
        self.fig_dir.mkdir(parents=True, exist_ok=True)
        self.layouts = [(s, w) for s in self.separations for w in self.weights]

    def train(self):
        path = self.out_dir / "schedules.json"
        if path.exists() and not self.retrain:
            self.params = json.loads(path.read_text())
        else:
            self.params = {"shared": {}, "per_layout": {}, "tuning_cost": {}}
            for steps in self.budgets:
                print(f"steps {steps}: shared")
                theta, cost = fit_shared(steps, seed=steps)
                self.params["shared"][str(steps)] = theta.tolist()
                self.params["tuning_cost"][f"shared_{steps}"] = cost
                print(f"steps {steps}: network")
                net, cost = fit_network(steps, seed=steps)
                torch.save(net.state_dict(), self.out_dir / "networks" / f"schedule_net_{steps}.pt")
                self.params["tuning_cost"][f"network_{steps}"] = cost
                print(f"steps {steps}: per layout ({len(self.layouts)})")
                total = 0
                for i, (s, w) in enumerate(self.layouts):
                    theta, cost = fit_layout(s, w, steps, seed=1000 * steps + i)
                    self.params["per_layout"][f"{steps}|{s}|{w}"] = theta.tolist()
                    total += cost
                self.params["tuning_cost"][f"per_layout_{steps}_each"] = total // len(self.layouts)
            path.write_text(json.dumps(self.params, indent=1))
        self.nets = {}
        for steps in self.budgets:
            net = ScheduleNet(steps)
            net.load_state_dict(torch.load(self.out_dir / "networks" / f"schedule_net_{steps}.pt"))
            self.nets[steps] = net.eval()

    @torch.no_grad()
    def grid(self, method, steps, s=None, w=None):
        if method in HAND:
            return hand_grid(method, steps)
        if method == "shared":
            return grid_from_logits(torch.tensor(self.params["shared"][str(steps)], dtype=torch.float64))
        if method == "network":
            return grid_from_logits(self.nets[steps](s, w))
        if method == "per_layout":
            return grid_from_logits(torch.tensor(self.params["per_layout"][f"{steps}|{s}|{w}"], dtype=torch.float64))
        raise ValueError(method)

    @torch.no_grad()
    def evaluate_layouts(self):
        rows = []
        for i, (s, w) in enumerate(self.layouts):
            means, weights = build_mixture(s, w)
            model = GaussianMixture(means, weights, SIGMA ** 2)
            p = exact_region_probability(s, w)
            gen = torch.Generator().manual_seed(777_000 + i)
            start = draw_starts(means, weights, self.n_eval, gen)
            dirs = torch.randn(self.n_proj, 2, generator=gen, dtype=torch.float64)
            dirs = dirs / dirs.norm(dim=1, keepdim=True)
            comp = torch.searchsorted(torch.cumsum(weights, 0), torch.rand(self.n_sw, generator=gen, dtype=torch.float64)).clamp(max=2)
            clean = means[comp] + SIGMA * torch.randn(self.n_sw, 2, generator=gen, dtype=torch.float64)
            ref_sorted = (clean @ dirs.T).sort(dim=0).values
            for steps in self.budgets:
                for method in HAND + LEARNED:
                    out = euler_sample(model, start, self.grid(method, steps, s, w))
                    hits = int(rare_region(out, means).sum())
                    sw = float(((out[:self.n_sw] @ dirs.T).sort(dim=0).values - ref_sorted).abs().mean())
                    rows.append({"separation": s, "weight": w, "steps": steps, "method": method,
                                 "p": p, "q": hits / self.n_eval, "error_pp": 100 * (hits / self.n_eval - p), "sw": sw})
        return rows

    @torch.no_grad()
    def evaluate_dev_cases(self):
        """The 12 course development cases, exact and M5 learned score, supplied starting points."""
        return self.evaluate_course_cases("development")

    def evaluate_course_cases(self, split):
        """Course cases for a split, exact and M5 learned score, supplied starting points.

        The learned schedules (shared, network) were trained only on random factor-sweep
        layouts, never on these cases, so evaluating them on the final split is a genuine
        held-out test. The per-case M5 checkpoints must already exist (train the learned
        score for that split first).
        """
        rows = []
        ck_dir = ROOT / "results" / "learned_score" / "checkpoints"
        methods = ["uniform", "quadratic", "power_2", "geometric", "two_piece", "shared", "network"]
        for info in [c for c in manifest() if c["split"] == split]:
            c = load_case(info["name"], split)
            s, w = info["separation"], info["rare_weight"]
            scores = {"exact": GaussianMixture(c["means"], c["weights"], c["base_variance"])}
            ck = ck_dir / f"{info['name']}.pt"
            if ck.exists():
                net, meta = load_checkpoint(ck)
                scores["learned"] = LearnedScore(net, c["means"], v_min=meta["train"]["v_min"])
            p_ref = scores["exact"].rare_region(c["reference"]).double().mean().item()
            for score, model in scores.items():
                for steps in self.budgets:
                    hits = {m: model.rare_region(model.sample(c["terminal"], self.grid(m, steps, s, w))) for m in methods}
                    best_hand = min(["quadratic", "power_2", "geometric", "two_piece"],
                                    key=lambda m: abs(hits[m].double().mean().item() - p_ref))
                    for m in methods:
                        rows.append({"case": info["name"], "separation": s, "weight": w, "seed": info["seed"],
                                     "score": score, "steps": steps, "method": m,
                                     "error_pp": 100 * (hits[m].double().mean().item() - p_ref),
                                     "vs_quadratic": paired(hits[m], hits["quadratic"]),
                                     "vs_best_hand": {"best_hand": best_hand, **paired(hits[m], hits[best_hand])}})
        return rows

    def summarize(self, layout_rows, dev_rows):
        out = {"tuning_cost": self.params["tuning_cost"], "layouts": {}, "dev": {}}
        idx = {(r["separation"], r["weight"], r["steps"], r["method"]): r for r in layout_rows}
        for steps in self.budgets:
            per = {}
            best_hand = {(s, w): min(abs(idx[(s, w, steps, m)]["error_pp"]) for m in HAND) for s, w in self.layouts}
            for m in HAND + LEARNED:
                e = np.array([abs(idx[(s, w, steps, m)]["error_pp"]) for s, w in self.layouts])
                gain = np.array([best_hand[(s, w)] - abs(idx[(s, w, steps, m)]["error_pp"]) for s, w in self.layouts])
                per[m] = {"worst_pp": float(e.max()), "median_pp": float(np.median(e)), "mean_pp": float(e.mean()),
                          "median_sw": float(np.median([idx[(s, w, steps, m)]["sw"] for s, w in self.layouts])),
                          "min_signed_pp": float(min(idx[(s, w, steps, m)]["error_pp"] for s, w in self.layouts)),
                          "beats_best_hand_cells": int((gain > 0.2).sum()),
                          "loses_to_best_hand_cells": int((gain < -0.2).sum()),
                          "mean_gain_vs_best_hand_pp": float(gain.mean())}
            out["layouts"][str(steps)] = per
        for score in sorted({r["score"] for r in dev_rows}):
            out["dev"][score] = {}
            for steps in self.budgets:
                d = {}
                quad = {r["case"]: r for r in dev_rows
                        if r["score"] == score and r["steps"] == steps and r["method"] == "quadratic"}
                for m in sorted({r["method"] for r in dev_rows}):
                    rs = [r for r in dev_rows if r["score"] == score and r["steps"] == steps and r["method"] == m]

                    def significant(r, key):
                        lo, hi = r[key]["ci95"]
                        return lo > 0 or hi < 0

                    d[m] = {"mean_abs_error_pp": float(np.mean([abs(r["error_pp"]) for r in rs])),
                            "cases_better_than_quadratic": sum(
                                abs(r["error_pp"]) < abs(quad[r["case"]]["error_pp"]) and significant(r, "vs_quadratic")
                                for r in rs),
                            "cases_worse_than_quadratic": sum(
                                abs(r["error_pp"]) > abs(quad[r["case"]]["error_pp"]) and significant(r, "vs_quadratic")
                                for r in rs),
                            "n_cases": len(rs)}
                out["dev"][score][str(steps)] = d
        return out

    def figure_performance(self, summary):
        fig, axes = plt.subplots(1, 3, figsize=(15, 4))
        for m in HAND + LEARNED:
            style = dict(ls="-", lw=2.2, marker="o") if m in LEARNED else dict(ls="--", lw=1, marker=".", alpha=0.7)
            for ax, key in zip(axes, ["worst_pp", "median_pp", "median_sw"]):
                ax.plot(self.budgets, [summary["layouts"][str(b)][m][key] for b in self.budgets], label=m, **style)
        for ax, title in zip(axes, ["Worst rare-region error over 60 layouts (pp)",
                                    "Median rare-region error (pp)", "Median sliced Wasserstein"]):
            ax.set_xscale("log", base=2)
            ax.set_yscale("log")
            ax.set_xticks(self.budgets)
            ax.set_xticklabels(self.budgets)
            ax.set_xlabel("steps (score evaluations)")
            ax.set_title(title, fontsize=10)
        axes[0].legend(fontsize=7, ncol=2)
        fig.tight_layout()
        fig.savefig(self.fig_dir / "learned_schedule_performance.png", dpi=150)
        plt.close(fig)

    def figure_schedules(self, steps=8):
        steps = steps if steps in self.budgets else self.budgets[0]
        fig, ax = plt.subplots(figsize=(7, 4))
        for m in ["uniform", "quadratic", "two_piece", "geometric"]:
            ax.plot(range(steps + 1), self.grid(m, steps).sqrt(), ls="--", marker=".", alpha=0.7, label=m)
        ax.plot(range(steps + 1), self.grid("shared", steps).sqrt(), lw=2.5, marker="o", color="k", label="shared (learned)")
        for s, w, col in [(0.8, 0.02, "C3"), (2.0, 0.02, "C4"), (4.0, 0.2, "C5")]:
            ax.plot(range(steps + 1), self.grid("network", steps, s, w).sqrt(), lw=1.8, marker="o", color=col,
                    label=f"network, sep {s}, rare {w:.0%}")
        ax.set_xlabel("step")
        ax.set_ylabel("noise level sigma at the start of the step")
        ax.set_title(f"Where the {steps} steps go", fontsize=11)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(self.fig_dir / "learned_schedule_grids.png", dpi=150)
        plt.close(fig)

    def validate(self):
        return self.evaluate_layouts(), self.evaluate_dev_cases()

    def test(self):
        if not self.frozen:
            raise RuntimeError("final cases are locked: pass frozen=True only after the freeze is committed")
        return self.evaluate_layouts(), self.evaluate_course_cases("final")

    def run(self):
        self.setup()
        self.train()
        layout_rows, dev_rows = self.validate()
        summary = self.summarize(layout_rows, dev_rows)
        (self.out_dir / "layout_records.json").write_text(json.dumps(layout_rows, indent=1))
        (self.out_dir / "dev_records.json").write_text(json.dumps(dev_rows, indent=1))
        (self.out_dir / "summary.json").write_text(json.dumps(summary, indent=1))
        self.figure_performance(summary)
        self.figure_schedules()
        if self.frozen:
            # Held-out final cases: reuse the trained schedules, evaluate on data/final.
            final_rows = self.evaluate_course_cases("final")
            final_summary = self.summarize(layout_rows, final_rows)
            (self.out_dir / "final_records.json").write_text(json.dumps(final_rows, indent=1))
            (self.out_dir / "summary_final.json").write_text(json.dumps(final_summary, indent=1))
            print("wrote final-case evaluation to results/learned_schedule/summary_final.json")
        return summary


def main():
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--retrain", action="store_true")
    p.add_argument("--frozen", action="store_true",
                   help="also evaluate the held-out final cases (needs final M5 checkpoints)")
    a = p.parse_args()
    LearnedScheduleExperiment({"retrain": a.retrain, "frozen": a.frozen}).run()


if __name__ == "__main__":
    main()
