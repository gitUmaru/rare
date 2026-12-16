import json
import math
from pathlib import Path

import torch

from models import GaussianMixture, ROOT, load_case, manifest, quadratic_grid, rare_region, uniform_grid
from models.score_net import LearnedScore, load_checkpoint

from .experiment_abc import Experiment
from .factor_sweep_experiment import two_piece_grid


def two_piece_from(v0, steps, cut=1.0):
    """two_piece schedule from an arbitrary start v0 down to 0.

    The full two_piece grid spends half its steps below sigma = cut and half
    above. When refining from a checkpoint v0 whose noise is already below the
    cut (sigma_0 = sqrt(v0) <= cut), there is no high piece left, so we fall
    back to equal steps in sigma over [0, sigma_0], which is the low piece alone.
    """
    sigma0 = float(v0) ** 0.5
    if sigma0 <= cut:
        s = torch.linspace(sigma0, 0.0, steps + 1, dtype=torch.float64)
        return s ** 2
    grid = two_piece_grid(v0, steps, cut=cut)
    grid[0] = float(v0)
    return grid


def make_grid(schedule, v0, steps):
    """Build a sampling grid from v0 down to 0 for a named schedule."""
    if schedule == "uniform":
        return uniform_grid(v0, steps)
    if schedule == "quadratic":
        return quadratic_grid(v0, steps)
    if schedule == "two_piece":
        return two_piece_from(v0, steps)
    raise ValueError(f"unknown schedule {schedule!r}")


def default_model_factory(d, c=None):
    return GaussianMixture(d["means"], d["weights"], d["base_variance"])


def learned_model_factory(ck_dir):
    """Factory that returns the M5 learned score (LearnedScore) for a case.

    The sampler, the sensitivity scorer, and the 1,024-step reference all use this
    learned score, so "spurious" measures the learned sampler's own discretization
    error with its model bias held fixed, the clean analogue of the exact-score gate.
    """
    ck_dir = Path(ck_dir)

    def factory(d, c):
        net, meta = load_checkpoint(ck_dir / f"{c['name']}.pt")
        return LearnedScore(net, d["means"], v_min=meta["train"]["v_min"])

    return factory


def auroc(score, label):
    score = score.double()
    label = label.bool()
    npos = int(label.sum())
    nneg = label.numel() - npos
    if npos == 0 or nneg == 0:
        return float("nan")
    _, inverse, counts = torch.unique(score, return_inverse=True, return_counts=True)
    average_rank = counts.cumsum(0) - (counts - 1) / 2.0
    ranks = average_rank[inverse]
    return float((ranks[label].sum() - npos * (npos + 1) / 2) / (npos * nneg))


def bootstrap_interval(score, label, n_boot, gen):
    n = score.numel()
    draws = []
    for _ in range(n_boot):
        idx = torch.randint(0, n, (n,), generator=gen)
        value = auroc(score[idx], label[idx])
        if not math.isnan(value):
            draws.append(value)
    if len(draws) < max(2, n_boot // 2):
        return [float("nan"), float("nan")]
    t = torch.tensor(draws, dtype=torch.float64)
    return [float(t.quantile(0.025)), float(t.quantile(0.975))]


def clean(obj):
    if isinstance(obj, float) and math.isnan(obj):
        return None
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    return obj


def nanmean(values):
    t = torch.tensor([v for v in values if v is not None and not math.isnan(v)], dtype=torch.float64)
    return float(t.mean()) if t.numel() else float("nan")


class SensitivityExperiment(Experiment):
    def __init__(self, config=None):
        config = config or {}
        super().__init__(config)
        self.device = config.get("device", "cpu")
        self.model_factory = config.get("model_factory", default_model_factory)
        # Optional separate model for the 1,024-step "truth" reference. When the
        # sampler uses a learned score, setting this to the exact score measures
        # the full error (model bias + discretization), not just discretization.
        self.truth_factory = config.get("truth_factory", None)
        self.n_fast = config.get("n_fast", 8)
        self.ref_steps = config.get("ref_steps", 1024)
        self.cheap = config.get("cheap", {"K": 4, "finish": 16})
        self.expensive = config.get("expensive", {"K": 8, "finish": 128})
        self.use_expensive = config.get("use_expensive", True)
        self.rel = config.get("rel", 0.2)
        # Relative weight-noise for the model-side sensitivity score (Option 1):
        # each parameter tensor is perturbed by rel_w times its own std.
        self.rel_w = config.get("rel_w", 0.1)
        self.checkpoint = config.get("checkpoint", 4)
        self.refine_steps = config.get("refine_steps", 128)
        # Schedule for the fast walk, matched-cost even baselines, and refine.
        # "uniform" reproduces the original note; "two_piece" is the best
        # hand-made schedule from FACTOR_SWEEP.md.
        self.schedule = config.get("schedule", "uniform")
        # Localized tail-refine: refine only v < tail_v0 with tail_steps steps,
        # instead of refining the whole range from the checkpoint.
        self.tail_v0 = config.get("tail_v0", 0.25)
        self.tail_steps = config.get("tail_steps", 32)
        self.taus = config.get("taus", [0.25, 0.5, 0.75])
        self.baseline_steps = config.get("baseline_steps", [8, 16, 32, 64, 128])
        self.n_boot = config.get("n_boot", 100)
        self.seed = config.get("seed", 0)
        self.window_edges = config.get("window_edges", [0, 0.25, 0.5, 1, 2, 4, 8, 16])
        self.frozen = config.get("frozen", False)
        self.only = config.get("cases")
        self.out_dir = Path(config.get("out_dir", ROOT / "results" / "sensitivity"))

    def setup(self):
        self.cases = manifest()
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def train(self):
        return None

    def _select(self, split):
        chosen = [c for c in self.cases if c["split"] == split]
        if self.only:
            chosen = [c for c in chosen if c["name"] in self.only]
        return chosen

    def _sensitivity(self, model, means, x0, v0, var, spec, gen):
        grid = make_grid(self.schedule, v0, spec["finish"])
        base_label = rare_region(model.sample(x0, grid), means)
        z = torch.randn(spec["K"] * x0.shape[0], x0.shape[1], dtype=x0.dtype, generator=gen)
        kicked = x0.repeat(spec["K"], 1) + z * self.rel * var ** 0.5
        labels = rare_region(model.sample(kicked, grid), means).reshape(spec["K"], -1)
        return (labels != base_label[None]).double().mean(0)

    def _sensitivity_weights(self, model, means, x0, v0, spec, gen):
        """Model-side sensitivity: finish x0 through K weight-perturbed copies.

        Unlike `_sensitivity`, which nudges the point and keeps the model fixed,
        this keeps the point fixed and nudges the weights. A label that flips when
        the parameters are jiggled marks a point the model is unsure about, which is
        where learned-score bias lives. Only defined for a learned score (a model
        with `perturb_weights`); returns None otherwise.
        """
        if not hasattr(model, "perturb_weights"):
            return None
        grid = make_grid(self.schedule, v0, spec["finish"])
        base_label = rare_region(model.sample(x0, grid), means)
        flips = torch.zeros(x0.shape[0], dtype=torch.double)
        for _ in range(spec["K"]):
            pert = model.perturb_weights(self.rel_w, gen)
            label = rare_region(pert.sample(x0, grid), means)
            flips += (label != base_label).double()
        return flips / spec["K"]

    @staticmethod
    def _tweedie(model, x, v):
        """Posterior-mean denoiser E[x0 | x] = x + v * score(x, v) (Tweedie)."""
        return x + v * model.score(x, v)

    def _bias_residual(self, model, truth, x0, v0):
        """3a: ground-truth local model bias at x0.

        The distance between the learned denoiser and the exact denoiser at the same
        point. This needs the exact score, so it is a toy-only yardstick, not a
        deployable detector. Returns None when the sampler is already the exact score
        (nothing to compare against).
        """
        if not hasattr(model, "perturb_weights"):
            return None
        return (self._tweedie(model, x0, v0) - self._tweedie(truth, x0, v0)).norm(dim=1)

    def _minority_score(self, model, x0, v0, gen):
        """3b: double-Tweedie / minority score (Um & Ye, ECCV 2024).

        Denoise x0 to xhat0, re-noise xhat0 to a lighter level s = v0/4, denoise
        again to xhat0b, and measure the gap. Points in regions the model fits
        badly (low density) drift across the round trip. Uses only the learned
        model, so it needs no exact score and no rare label; returns None for the
        exact score.
        """
        if not hasattr(model, "perturb_weights"):
            return None
        xhat0 = self._tweedie(model, x0, v0)
        s = max(v0 * 0.25, 1e-3)
        noise = torch.randn(x0.shape, dtype=x0.dtype, generator=gen)
        xs = xhat0 + (s ** 0.5) * noise
        xhat0b = self._tweedie(model, xs, s)
        return (xhat0 - xhat0b).norm(dim=1)

    def _strategy(self, label, fine, extra_evals):
        return {
            "evals": self.n_fast + float(extra_evals),
            "disagree": int((label != fine).sum()),
            "false_rare": int((label & ~fine).sum()),
            "missed_rare": int((~label & fine).sum()),
            "rate_error_pct": float((label.double().mean() - fine.double().mean()) * 100),
        }

    def window_damage(self, model, means, terminal, T, fine):
        v = uniform_grid(T, self.ref_steps)
        rows = []
        for lo, hi in zip(self.window_edges[:-1], self.window_edges[1:]):
            keep = ~((v > lo + 1e-9) & (v < hi - 1e-9))
            label = rare_region(model.sample(terminal, v[keep]), means)
            rows.append({
                "window": [lo, hi],
                "flips": int((label != fine).sum()),
                "rate_shift_pct": float((label.double().mean() - fine.double().mean()) * 100),
            })
        return rows

    def analyze_case(self, c):
        d = load_case(c["name"], c["split"], device=self.device, dtype=torch.float64)
        model = self.model_factory(d, c)
        truth = self.truth_factory(d, c) if self.truth_factory else model
        exact = GaussianMixture(d["means"], d["weights"], d["base_variance"])  # for 3a bias residual
        means, weights = d["means"], d["weights"]
        terminal = d["terminal"]
        T, base = d["terminal_variance"], d["base_variance"]
        gen = torch.Generator().manual_seed(self.seed + 1000 * c["seed"] + 7)
        boot_gen = torch.Generator().manual_seed(self.seed + 31)

        fine = rare_region(truth.sample(terminal, uniform_grid(T, self.ref_steps)), means)
        grid = make_grid(self.schedule, T, self.n_fast)
        xs = [terminal]
        for k in range(self.n_fast):
            xs.append(model.sample(xs[-1], grid[k:k + 2]))
        lfast = rare_region(xs[-1], means)
        disagree = lfast != fine
        in_group = lfast

        out = {
            "case": c["name"],
            "n": int(terminal.shape[0]),
            "fine_rare": int(fine.sum()),
            "fast_rare": int(lfast.sum()),
            "disagree": int(disagree.sum()),
            "false_rare": int((lfast & ~fine).sum()),
            "missed_rare": int((~lfast & fine).sum()),
            "label_alone_auroc": auroc(lfast.double(), disagree),
            "auroc": {},
        }

        out["windows"] = self.window_damage(model, means, terminal, T, fine)
        kept = {}
        for k in range(1, self.n_fast):
            x0 = xs[k]
            v0 = float(grid[k])
            var = base + v0
            delta = x0[:, None, :] - means[None]
            p = torch.softmax(torch.log(weights)[None] - 0.5 * (delta ** 2).sum(-1) / var, dim=1)
            scores = {
                "sens_cheap": self._sensitivity(model, means, x0, v0, var, self.cheap, gen),
                "entropy": -(p * torch.log(p + 1e-300)).sum(1),
                "score_norm": (model.score(x0, v0) ** 2).sum(1),
                "radius": x0.norm(dim=1),
            }
            sens_w = self._sensitivity_weights(model, means, x0, v0, self.cheap, gen)
            if sens_w is not None:
                scores["sens_weight"] = sens_w
            bias_r = self._bias_residual(model, exact, x0, v0)
            if bias_r is not None:
                scores["bias_residual"] = bias_r      # 3a: toy-only ground-truth bias
            minority = self._minority_score(model, x0, v0, gen)
            if minority is not None:
                scores["minority"] = minority         # 3b: double-Tweedie minority score
            if self.use_expensive:
                scores["sens_exp"] = self._sensitivity(model, means, x0, v0, var, self.expensive, gen)
            row = {"v0": v0}
            for name, s in scores.items():
                row[name] = {
                    "all": auroc(s, disagree),
                    "within": auroc(s[in_group], disagree[in_group]),
                    "within_ci": bootstrap_interval(s[in_group], disagree[in_group], self.n_boot, boot_gen),
                }
            out["auroc"][str(k)] = row
            if k == self.checkpoint:
                kept = {"x0": x0, "v0": v0, "sens": scores["sens_cheap"]}

        strategies = {}
        f = float(lfast.double().mean())
        for n in self.baseline_steps:
            label = rare_region(model.sample(terminal, uniform_grid(T, n)), means)
            strategies[f"uniform_{n}"] = self._strategy(label, fine, n - self.n_fast)
            label = rare_region(model.sample(terminal, quadratic_grid(T, n)), means)
            strategies[f"quadratic_{n}"] = self._strategy(label, fine, n - self.n_fast)

        if kept:
            ref_label = rare_region(
                model.sample(kept["x0"], make_grid(self.schedule, kept["v0"], self.refine_steps)), means
            )
            # Localized tail-refine: from the checkpoint, take a few coarse steps
            # down to tail_v0, then tail_steps fine steps over v < tail_v0, where
            # SENSITIVITY_DIAGNOSTIC.md Result 4 shows the damage is made for
            # overlapping blobs. Its cost is the length of this short grid.
            tail_coarse = max(1, round(self.checkpoint))
            tail_grid = self._tail_grid(kept["v0"], tail_coarse, self.tail_steps)
            tail_cost = tail_grid.numel() - 1
            ref_label_tail = rare_region(model.sample(kept["x0"], tail_grid), means)
            detector_cost = self.cheap["finish"] * (1 + self.cheap["K"])
            strategies["refine_all"] = self._strategy(
                torch.where(lfast, ref_label, lfast), fine, f * self.refine_steps
            )
            strategies["refine_all_tail"] = self._strategy(
                torch.where(lfast, ref_label_tail, lfast), fine, f * tail_cost
            )
            for tau in self.taus:
                flagged = lfast & (kept["sens"] >= tau)
                p_flag = float(flagged.double().mean())
                extra = f * detector_cost + p_flag * self.refine_steps
                strategies[f"gate_{tau}"] = self._strategy(torch.where(flagged, ref_label, lfast), fine, extra)
                extra_tail = f * detector_cost + p_flag * tail_cost
                strategies[f"gate_tail_{tau}"] = self._strategy(
                    torch.where(flagged, ref_label_tail, lfast), fine, extra_tail
                )
                n_flag = int(flagged.sum())
                pick = torch.zeros_like(lfast)
                idx = torch.nonzero(lfast).flatten()
                chosen = idx[torch.randperm(idx.numel(), generator=gen)[:n_flag]]
                pick[chosen] = True
                strategies[f"random_{tau}"] = self._strategy(torch.where(pick, ref_label, lfast), fine, extra)
                matched = max(self.n_fast, int(round(self.n_fast + extra)))
                label = rare_region(model.sample(terminal, make_grid(self.schedule, T, matched)), means)
                strategies[f"matched_{tau}"] = self._strategy(label, fine, matched - self.n_fast)
                strategies[f"matched_{tau}"]["steps"] = matched
        out["strategies"] = strategies
        return out

    def _tail_grid(self, v0, coarse, fine):
        """Grid from v0 to 0: `coarse` steps down to tail_v0, then `fine` steps below.

        If v0 is already at or below tail_v0, the whole budget is fine steps
        over [0, v0].
        """
        v0 = float(v0)
        tail = min(self.tail_v0, v0)
        if v0 <= self.tail_v0:
            s = torch.linspace(v0 ** 0.5, 0.0, fine + 1, dtype=torch.float64)
            return s ** 2
        high = torch.linspace(v0 ** 0.5, tail ** 0.5, coarse + 1, dtype=torch.float64)[:-1]
        low = torch.linspace(tail ** 0.5, 0.0, fine + 1, dtype=torch.float64)
        return torch.cat([high, low]) ** 2

    def _aggregate(self, results):
        summary = {"n_cases": len(results), "strategies": {}, "auroc": {}}
        for key in results[0]["strategies"]:
            rows = [r["strategies"][key] for r in results]
            summary["strategies"][key] = {
                m: nanmean([row[m] for row in rows])
                for m in ("evals", "disagree", "false_rare", "missed_rare", "rate_error_pct")
            }
        for k in results[0]["auroc"]:
            summary["auroc"][k] = {"v0": results[0]["auroc"][k]["v0"]}
            for name in results[0]["auroc"][k]:
                if name == "v0":
                    continue
                rows = [r["auroc"][k][name] for r in results]
                above = [
                    row["within_ci"][0] > 0.5 for row in rows if not math.isnan(row["within_ci"][0])
                ]
                summary["auroc"][k][name] = {
                    "all": nanmean([row["all"] for row in rows]),
                    "within": nanmean([row["within"] for row in rows]),
                    "cases_ci_above_half": sum(above),
                    "cases_scored": len(above),
                }
        by_geometry = {}
        for r in results:
            by_geometry.setdefault(r["case"].rsplit("_seed", 1)[0], []).append(r)
        summary["window_edges"] = self.window_edges
        summary["windows"] = {
            g: [nanmean([r["windows"][i]["flips"] for r in rr]) for i in range(len(self.window_edges) - 1)]
            for g, rr in by_geometry.items()
        }
        summary["label_alone_auroc"] = nanmean([r["label_alone_auroc"] for r in results])
        summary["totals"] = {
            m: sum(r[m] for r in results)
            for m in ("n", "fine_rare", "fast_rare", "disagree", "false_rare", "missed_rare")
        }
        return summary

    def _evaluate(self, split, tag):
        results = []
        for c in self._select(split):
            r = self.analyze_case(c)
            results.append(r)
            (self.out_dir / f"{c['name']}.json").write_text(json.dumps(clean(r), indent=2))
            print(f"  {c['name']}: fast-rare {r['fast_rare']}, spurious {r['false_rare']}, missed {r['missed_rare']}")
        summary = self._aggregate(results)
        (self.out_dir / f"summary_{tag}.json").write_text(json.dumps(clean(summary), indent=2))
        return summary

    def validate(self):
        return self._evaluate("development", "development")

    def test(self):
        if not self.frozen:
            raise RuntimeError("final cases are locked: freeze the protocol, then pass frozen=True")
        return self._evaluate("final", "final")

    def report(self, summary):
        t = summary["totals"]
        print(f"\n{summary['n_cases']} cases, {t['n']} trajectories: fast-rare {t['fast_rare']}, "
              f"spurious {t['false_rare']}, missed {t['missed_rare']}; "
              f"fast label alone AUROC {summary['label_alone_auroc']:.3f}")
        print("\nWithin the fast-rare group, mean AUROC for predicting a spurious label (cases whose 95% CI clears 0.5):")
        names = [n for n in summary["auroc"][next(iter(summary["auroc"]))] if n != "v0"]
        print("  v0    " + "  ".join(f"{n:>14s}" for n in names))
        for k, row in summary["auroc"].items():
            cells = [f"{row[n]['within']:.3f} ({row[n]['cases_ci_above_half']}/{row[n]['cases_scored']})" for n in names]
            print(f"  {row['v0']:5.1f} " + "  ".join(f"{c:>14s}" for c in cells))
        print("\nStrategies at matched cost (means over cases; reference is the "
              f"{self.ref_steps}-step run):")
        print(f"  {'strategy':<22s} {'evals':>8s} {'disagree':>9s} {'false_rare':>10s} {'rate err %':>10s}")
        for key, row in summary["strategies"].items():
            print(f"  {key:<22s} {row['evals']:8.1f} {row['disagree']:9.1f} {row['false_rare']:10.1f} {row['rate_error_pct']:10.2f}")
        edges = summary["window_edges"]
        print("\nLabel flips when one window of v is coarsened to a single step (mean over seeds):")
        print("  " + f"{'geometry':<26s}" + "".join(f"{f'{lo:g}-{hi:g}':>9s}" for lo, hi in zip(edges[:-1], edges[1:])))
        for g, flips in summary["windows"].items():
            print("  " + f"{g:<26s}" + "".join(f"{x:9.0f}" for x in flips))

    def run(self):
        self.setup()
        self.train()
        print("Development cases:")
        summary = self.validate()
        self.report(summary)
        if self.frozen:
            print("\nFinal cases:")
            self.report(self.test())
        return summary


def main():
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--cases", nargs="+")
    p.add_argument("--n-boot", type=int, default=100)
    p.add_argument("--checkpoint", type=int, default=4)
    p.add_argument("--schedule", choices=["uniform", "quadratic", "two_piece"], default="uniform")
    p.add_argument("--learned", action="store_true",
                   help="use a learned score (ScoreNet checkpoints) instead of the exact score")
    p.add_argument("--ck-dir", default=str(ROOT / "results" / "learned_score" / "checkpoints"),
                   help="checkpoint dir for --learned (e.g. results/learned_score_weak/checkpoints)")
    p.add_argument("--truth-exact", action="store_true",
                   help="grade against the exact-score 1,024-step run (full error), not the sampler's own")
    p.add_argument("--no-expensive", action="store_true")
    p.add_argument("--frozen", action="store_true")
    p.add_argument("--out-dir")
    a = p.parse_args()
    config = {"cases": a.cases, "n_boot": a.n_boot, "checkpoint": a.checkpoint,
              "schedule": a.schedule, "use_expensive": not a.no_expensive, "frozen": a.frozen}
    if a.learned:
        config["model_factory"] = learned_model_factory(a.ck_dir)
    if a.truth_exact:
        config["truth_factory"] = default_model_factory
    if a.out_dir:
        config["out_dir"] = a.out_dir
    SensitivityExperiment(config).run()


if __name__ == "__main__":
    main()
