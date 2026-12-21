"""M5: repeat the key sampler comparison with a learned score instead of the exact one.

For each development case:
  1. train a ScoreNet on that case's 6,000 training points only, save one checkpoint;
  2. run the same Euler sampler from the same 5,000 starting points with the exact
     score and with the learned score, for both starter schedules and several budgets;
  3. split the rare-region error into discretization error (too few steps) and
     score error (imperfect network).

Run with `PYTHONPATH=src python -m experiments.learned_score_experiment`.
Final cases stay locked unless `frozen=True` is passed, as in the sensitivity experiment.
"""

import json
import math
from pathlib import Path

import numpy as np
import torch
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from models import GaussianMixture, ROOT, load_case, manifest, quadratic_grid, uniform_grid
from models.score_net import LearnedScore, load_checkpoint, save_checkpoint, train_score_net

from .experiment_abc import Experiment

FINE = ("quadratic", 1024)


def paired(a, b):
    """Mean and 95% CI of a - b for two 0/1 vectors on the same starting points."""
    d = a.double() - b.double()
    m, se = d.mean().item(), d.std(unbiased=True).item() / math.sqrt(len(d))
    return {"diff": m, "ci95": [m - 1.96 * se, m + 1.96 * se]}


class LearnedScoreExperiment(Experiment):
    def __init__(self, config=None):
        config = config or {}
        super().__init__(config)
        self.frozen = config.get("frozen", False)
        split = "final" if self.frozen else "development"
        self.cases = config.get("cases") or [c["name"] for c in manifest() if c["split"] == split]
        self.budgets = config.get("budgets", [4, 8, 16, 32, 64, 128, 1024])
        self.schedules = config.get("schedules", ["uniform", "quadratic"])
        self.train_cfg = config.get("train", {"steps": 20000, "batch": 512, "lr": 2e-3, "v_min": 1e-3,
                                               "v_max": 16.0, "hidden": 128, "depth": 3})
        self.v_probe = config.get("v_probe", [1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.3, 1.0, 4.0, 16.0])
        self.n_proj = config.get("n_proj", 32)
        self.retrain = config.get("retrain", False)
        self.out_dir = Path(config.get("out_dir", ROOT / "results" / "learned_score"))
        self.ck_dir = self.out_dir / "checkpoints"
        self.fig_dir = Path(config.get("fig_dir", ROOT / "figures"))

    def setup(self):
        info = {c["name"]: c for c in manifest()}
        for name in self.cases:
            if info[name]["split"] == "final" and not self.frozen:
                raise RuntimeError(f"{name} is a final case; pass frozen=True only after the freeze doc is committed")
        self.info = info
        self.ck_dir.mkdir(parents=True, exist_ok=True)
        self.fig_dir.mkdir(parents=True, exist_ok=True)

    def train(self):
        """Train one network per case, or load the saved checkpoint if it exists."""
        self.history = {}
        for name in self.cases:
            path = self.ck_dir / f"{name}.pt"
            if path.exists() and not self.retrain:
                continue
            c = load_case(name, self.info[name]["split"])
            print(f"training {name}")
            net, hist = train_score_net(c["train"].numpy(), seed=self.info[name]["seed"], **self.train_cfg)
            save_checkpoint(path, net, {"case": name, "train": self.train_cfg, "history": hist})
            self.history[name] = hist

    def _grid(self, schedule, steps, vmax):
        return uniform_grid(vmax, steps) if schedule == "uniform" else quadratic_grid(vmax, steps)

    def _sliced(self, a, b, directions):
        pa = (a @ directions.T).sort(dim=0).values
        pb = (b @ directions.T).sort(dim=0).values
        return float((pa - pb).abs().mean())

    def _case(self, name):
        c = load_case(name, self.info[name]["split"])
        net, meta = load_checkpoint(self.ck_dir / f"{name}.pt")
        models = {"exact": GaussianMixture(c["means"], c["weights"], c["base_variance"]),
                  "learned": LearnedScore(net, c["means"], v_min=meta["train"]["v_min"])}
        ref, start, vmax = c["reference"], c["terminal"], c["terminal_variance"]
        p_ref = models["exact"].rare_region(ref).double().mean().item()

        gen = torch.Generator().manual_seed(self.info[name]["seed"])
        directions = torch.randn(self.n_proj, 2, generator=gen, dtype=torch.float64)
        directions = directions / directions.norm(dim=1, keepdim=True)
        perm = torch.randperm(len(ref), generator=gen)
        ref_a, ref_b = ref[perm[:len(start)]], ref[perm[len(start):2 * len(start)]]
        sw_floor = self._sliced(ref_a, ref_b, directions)

        probe = []
        x0 = ref[perm[:len(start)]]
        for v in self.v_probe:
            x = x0 + math.sqrt(v) * torch.randn(x0.shape, generator=gen, dtype=torch.float64)
            se, sl = models["exact"].score(x, v), models["learned"].score(x, v)
            probe.append({"v": v, "rel_mse": float(((sl - se) ** 2).sum(1).mean() / (se ** 2).sum(1).mean())})

        hits, rows = {}, []
        for score in ["exact", "learned"]:
            for schedule in self.schedules:
                for steps in self.budgets:
                    out = models[score].sample(start, self._grid(schedule, steps, vmax))
                    h = models[score].rare_region(out)
                    hits[(score, schedule, steps)] = h
                    rows.append({"case": name, "score": score, "schedule": schedule, "steps": steps,
                                 "p": h.double().mean().item(), "error": h.double().mean().item() - p_ref,
                                 "sw": self._sliced(out, ref_a, directions)})

        e_fine, l_fine = hits[("exact",) + FINE], hits[("learned",) + FINE]
        comparisons = []
        for schedule in self.schedules:
            for steps in self.budgets:
                e, l = hits[("exact", schedule, steps)], hits[("learned", schedule, steps)]
                comparisons.append({
                    "case": name, "schedule": schedule, "steps": steps,
                    "total": l.double().mean().item() - p_ref,
                    "fine_bias": e_fine.double().mean().item() - p_ref,
                    "discretization": paired(e, e_fine),
                    "score": paired(l_fine, e_fine),
                    "learned_minus_exact": paired(l, e),
                })
        for steps in self.budgets:
            comparisons.append({
                "case": name, "schedule": "quadratic_minus_uniform", "steps": steps,
                "exact": paired(hits[("exact", "quadratic", steps)], hits[("exact", "uniform", steps)]),
                "learned": paired(hits[("learned", "quadratic", steps)], hits[("learned", "uniform", steps)]),
            })
        geom = {k: self.info[name][k] for k in ("rare_weight", "separation", "seed")}
        return {"case": name, **geom, "p_ref": p_ref, "sw_floor": sw_floor, "score_probe": probe,
                "train_history": meta["history"], "runs": rows, "comparisons": comparisons}

    def validate(self):
        results = []
        for name in self.cases:
            print(f"evaluating {name}")
            results.append(self._case(name))
        return results

    def test(self):
        return self.validate()

    def summarize(self, results):
        """Average over the three seeds of each geometry."""
        geoms = sorted({(r["rare_weight"], r["separation"]) for r in results})
        summary = []
        for w, s in geoms:
            rs = [r for r in results if (r["rare_weight"], r["separation"]) == (w, s)]
            row = {"rare_weight": w, "separation": s, "seeds": [r["seed"] for r in rs],
                   "p_ref": float(np.mean([r["p_ref"] for r in rs])), "table": []}
            for schedule in self.schedules:
                for steps in self.budgets:
                    cs = [next(c for c in r["comparisons"] if c["schedule"] == schedule and c["steps"] == steps) for r in rs]
                    runs = {sc: [next(x for x in r["runs"] if x["score"] == sc and x["schedule"] == schedule
                                      and x["steps"] == steps) for r in rs] for sc in ("exact", "learned")}
                    row["table"].append({
                        "schedule": schedule, "steps": steps,
                        "exact_error": float(np.mean([x["error"] for x in runs["exact"]])),
                        "learned_error": float(np.mean([x["error"] for x in runs["learned"]])),
                        "discretization": float(np.mean([c["discretization"]["diff"] for c in cs])),
                        "score": float(np.mean([c["score"]["diff"] for c in cs])),
                        "learned_minus_exact": float(np.mean([c["learned_minus_exact"]["diff"] for c in cs])),
                        "learned_minus_exact_ci_excludes_0": sum(
                            not (c["learned_minus_exact"]["ci95"][0] <= 0 <= c["learned_minus_exact"]["ci95"][1]) for c in cs),
                        "exact_sw": float(np.mean([x["sw"] for x in runs["exact"]])),
                        "learned_sw": float(np.mean([x["sw"] for x in runs["learned"]])),
                    })
            q = []
            for steps in self.budgets:
                cs = [next(c for c in r["comparisons"] if c["schedule"] == "quadratic_minus_uniform" and c["steps"] == steps) for r in rs]
                q.append({"steps": steps,
                          "exact": float(np.mean([c["exact"]["diff"] for c in cs])),
                          "learned": float(np.mean([c["learned"]["diff"] for c in cs])),
                          "learned_ci_below_0": sum(c["learned"]["ci95"][1] < 0 for c in cs)})
            row["quadratic_minus_uniform"] = q
            row["sw_floor"] = float(np.mean([r["sw_floor"] for r in rs]))
            row["score_probe"] = [{"v": p["v"], "rel_mse": float(np.mean([r["score_probe"][i]["rel_mse"] for r in rs]))}
                                  for i, p in enumerate(rs[0]["score_probe"])]
            summary.append(row)
        return summary

    def _label(self, g):
        return f"rare {g['rare_weight']:.0%}, sep {g['separation']}"

    def figure_error_vs_steps(self, summary):
        fig, axes = plt.subplots(1, len(summary), figsize=(4 * len(summary), 3.6), sharey=False)
        styles = {("exact", "uniform"): ("C0", "-"), ("exact", "quadratic"): ("C1", "-"),
                  ("learned", "uniform"): ("C0", "--"), ("learned", "quadratic"): ("C1", "--")}
        for ax, g in zip(np.atleast_1d(axes), summary):
            for (score, schedule), (col, ls) in styles.items():
                t = [r for r in g["table"] if r["schedule"] == schedule]
                ax.plot([r["steps"] for r in t], [100 * r[f"{score}_error"] for r in t], color=col, ls=ls,
                        marker="o", ms=3, label=f"{score} score, {schedule}")
            ax.axhline(0, color="k", lw=0.6)
            ax.set_xscale("log", base=2)
            ax.set_title(self._label(g), fontsize=10)
            ax.set_xlabel("steps (score evaluations)")
        np.atleast_1d(axes)[0].set_ylabel("rare-region error (pp)")
        np.atleast_1d(axes)[0].legend(fontsize=8)
        fig.suptitle("Generated minus reference rare-region probability, mean of 3 seeds", fontsize=11)
        fig.tight_layout()
        fig.savefig(self.fig_dir / "learned_score_error_vs_steps.png", dpi=150)
        plt.close(fig)

    def figure_score_probe(self, summary):
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        for g in summary:
            ax.plot([p["v"] for p in g["score_probe"]], [p["rel_mse"] for p in g["score_probe"]], marker="o", ms=3,
                    label=self._label(g))
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("noise variance v")
        ax.set_ylabel("relative score error")
        ax.set_title("Learned vs exact score on noisy reference points", fontsize=11)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(self.fig_dir / "learned_score_score_error.png", dpi=150)
        plt.close(fig)

    def run(self):
        self.setup()
        self.train()
        results = self.test()
        summary = self.summarize(results)
        tag = "final" if self.frozen else "development"
        (self.out_dir / f"records_{tag}.json").write_text(json.dumps(results, indent=1))
        (self.out_dir / f"summary_{tag}.json").write_text(json.dumps(summary, indent=1))
        if not self.frozen:
            self.figure_error_vs_steps(summary)
            self.figure_score_probe(summary)
        return summary


def main():
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--cases", nargs="+")
    p.add_argument("--retrain", action="store_true")
    p.add_argument("--frozen", action="store_true", help="evaluate the final cases (only after the freeze)")
    a = p.parse_args()
    LearnedScoreExperiment({"cases": a.cases, "retrain": a.retrain, "frozen": a.frozen}).run()


if __name__ == "__main__":
    main()
