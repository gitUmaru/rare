import json
import math
from pathlib import Path

import numpy as np
import torch
import matplotlib
import matplotlib.patches
import matplotlib.colors

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, SymLogNorm, TwoSlopeNorm
from matplotlib.ticker import LogLocator, NullFormatter, ScalarFormatter

from models import GaussianMixture, ROOT, quadratic_grid, rare_region, uniform_grid
from models.learned_schedule import SIGMA, TERMINAL_VARIANCE

from .experiment_abc import Experiment


COMPARISON_BUDGETS = (4, 8, 16, 32)
LEARNED_SCHEDULES = ("shared", "network", "per_layout")
LEARNED_STYLES = {
    "shared": {"color": "#007b83", "marker": "o"},
    "network": {"color": "#a33175", "marker": "s"},
    "per_layout": {"color": "#202020", "marker": "^"},
}


def default_model_factory(means, weights, base_variance):
    return GaussianMixture(means, weights, base_variance)


def normal_cdf(x):
    return torch.special.ndtr(torch.as_tensor(x, dtype=torch.float64))


def exact_region_probability(separation, weight, sigma):
    a = separation / (math.sqrt(2.0) * sigma)
    upper, lower = normal_cdf(a), normal_cdf(-a)
    return float((1.0 - weight) * upper * lower + weight * upper ** 2)


def power_grid(terminal_variance, steps, rho):
    u = torch.linspace(1.0, 0.0, steps + 1, dtype=torch.float64)
    return float(terminal_variance) * u ** (2.0 * rho)


def edm_grid(terminal_variance, steps, rho, sigma_min=0.002):
    sigma_max = math.sqrt(terminal_variance)
    i = torch.arange(steps, dtype=torch.float64)
    sigma = (sigma_max ** (1 / rho) + i / (steps - 1) * (sigma_min ** (1 / rho) - sigma_max ** (1 / rho))) ** rho
    grid = torch.cat([sigma ** 2, torch.zeros(1, dtype=torch.float64)])
    grid[0] = float(terminal_variance)
    return grid


def geometric_grid(terminal_variance, steps, sigma_min):
    sigma_max = math.sqrt(terminal_variance)
    i = torch.arange(steps, dtype=torch.float64)
    sigma = sigma_max * (sigma_min / sigma_max) ** (i / (steps - 1))
    return torch.cat([sigma ** 2, torch.zeros(1, dtype=torch.float64)])


def two_piece_grid(terminal_variance, steps, fraction=0.5, cut=1.0):
    sigma_max = math.sqrt(terminal_variance)
    k = max(1, round(fraction * steps))
    low = torch.linspace(cut, 0.0, k + 1, dtype=torch.float64)
    high = torch.linspace(sigma_max, cut, steps - k + 1, dtype=torch.float64)[:-1]
    return torch.cat([high, low]) ** 2


SCHEDULE_LABELS = {
    "uniform": "equal in v (uniform)",
    "quadratic": "equal in sigma (quadratic)",
    "power_1.5": "power, rho = 1.5",
    "power_2": "power, rho = 2",
    "power_4": "power, rho = 4",
    "edm_7": "EDM, rho = 7",
    "geometric": "log-spaced, sigma_min = 0.1",
    "two_piece": "two-piece, half below sigma = 1",
    "shared": "Shared learned",
    "network": "Network learned",
    "per_layout": "Per-layout learned",
}


SCHEDULE_SHORT = {
    "uniform": "v-eq", "quadratic": "s-eq", "power_1.5": "p1.5", "power_2": "p2",
    "power_4": "p4", "edm_7": "edm", "geometric": "log", "two_piece": "2pc",
}


def build_mixture(separation, weight):
    means = torch.tensor([[-separation, 0.0], [separation, 0.0], [0.0, separation]], dtype=torch.float64)
    weights = torch.tensor([(1.0 - weight) / 2, (1.0 - weight) / 2, weight], dtype=torch.float64)
    return means, weights


def draw_components(weights, n, gen):
    u = torch.rand(n, generator=gen, dtype=torch.float64)
    return torch.searchsorted(torch.cumsum(weights, 0), u).clamp(max=2)


class FactorSweepExperiment(Experiment):
    def __init__(self, config=None):
        config = config or {}
        super().__init__(config)
        self.separations = config.get("separations", [0.4, 0.6, 0.8, 1.0, 1.2, 1.6, 2.0, 2.4, 3.2, 4.0])
        self.weights = config.get("weights", [0.005, 0.01, 0.02, 0.05, 0.1, 0.2])
        self.budgets = sorted(set(config.get("budgets", [4, 8, 16, 32, 64, 128, 256, 512])))
        self.schedules = config.get("schedules", ["uniform", "quadratic"])
        self.extra_schedules = config.get("extra_schedules", ["power_1.5", "power_2", "power_4", "edm_7", "geometric", "two_piece"])
        self.extra_budgets = sorted(set(config.get("extra_budgets", [4, 8, 16, 32, 64, 128])))
        self.n_sw = config.get("n_sw", 20000)
        self.n_proj = config.get("n_proj", 32)
        self.scan_cells = [tuple(c) for c in config.get(
            "scan_cells", [(0.8, 0.02), (1.0, 0.005), (2.0, 0.05), (0.4, 0.1), (3.2, 0.02)])]
        self.cells = []
        self.n = config.get("n", 100000)
        self.n_margin = config.get("n_margin", 5000)
        self.sigma = config.get("sigma", SIGMA)
        self.terminal_variance = config.get("terminal_variance", TERMINAL_VARIANCE)
        self.seed = config.get("seed", 0)
        self.reuse = config.get("reuse", False)
        self.learned_budgets = [b for b in COMPARISON_BUDGETS if b in self.budgets]
        self.comparison_budgets = self.learned_budgets or self.budgets
        self.analysis_budgets = [b for b in config.get("analysis_budgets", [8, 32]) if b in self.budgets]
        self.model_factory = config.get("model_factory", default_model_factory)
        self.learned_schedules = ()
        self.out_dir = Path(config.get("out_dir", ROOT / "results" / "factor_sweep"))
        self.fig_dir = Path(config.get("fig_dir", ROOT / "figures" / "factor_sweep"))

    def setup(self):
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.fig_dir.mkdir(parents=True, exist_ok=True)

    def train(self):
        # LearnedScheduleExperiment imports the hand-designed grids from this module.
        from .learned_schedule_experiment import LearnedScheduleExperiment

        if (not self.learned_budgets or self.model_factory is not default_model_factory
                or self.sigma != SIGMA or self.terminal_variance != TERMINAL_VARIANCE):
            return
        experiment = LearnedScheduleExperiment({"fig_dir": self.fig_dir})
        if not (set(self.separations) <= set(experiment.separations)
                and set(self.weights) <= set(experiment.weights)):
            return
        experiment.setup()
        experiment.train()
        self.learned_schedules = LEARNED_SCHEDULES
        self.learned_grid = experiment.grid

    def _schedule_budgets(self, schedule):
        if schedule in self.learned_schedules:
            return self.learned_budgets
        return self.budgets if schedule in self.schedules else self.extra_budgets

    def _grid(self, schedule, steps, separation=None, weight=None):
        if schedule in self.learned_schedules:
            return self.learned_grid(schedule, steps, separation, weight)
        T = self.terminal_variance
        if schedule == "uniform":
            return uniform_grid(T, steps)
        if schedule == "quadratic":
            return quadratic_grid(T, steps)
        if schedule == "power_1.5":
            return power_grid(T, steps, 1.5)
        if schedule == "power_2":
            return power_grid(T, steps, 2.0)
        if schedule == "power_4":
            return power_grid(T, steps, 4.0)
        if schedule == "edm_7":
            return edm_grid(T, steps, 7.0)
        if schedule == "geometric":
            return geometric_grid(T, steps, 0.1)
        if schedule == "two_piece":
            return two_piece_grid(T, steps)
        raise ValueError(schedule)

    def check_grids(self):
        for schedule in [*self.schedules, *self.extra_schedules, *self.learned_schedules]:
            geometries = ([(s, w) for s in self.separations for w in self.weights]
                          if schedule in self.learned_schedules else [(None, None)])
            for steps in self._schedule_budgets(schedule):
                for s, w in geometries:
                    grid = self._grid(schedule, steps, s, w)
                    key = (schedule, steps, s, w)
                    assert grid.numel() == steps + 1, key
                    assert float(grid[0]) == self.terminal_variance and float(grid[-1]) == 0.0, key
                    assert bool((grid[1:] < grid[:-1]).all()), key
        assert torch.equal(power_grid(16.0, 8, 0.5), uniform_grid(16.0, 8))
        assert torch.equal(power_grid(16.0, 8, 1.0), quadratic_grid(16.0, 8))
        return True

    def _clean(self, means, weights, n, gen):
        component = draw_components(weights, n, gen)
        return means[component] + self.sigma * torch.randn(n, 2, generator=gen, dtype=torch.float64)

    def _sliced(self, points, reference_sorted, directions):
        projected = (points @ directions.T).sort(dim=0).values
        return float((projected - reference_sorted).abs().mean())

    def _cell(self, i, j, separation, weight, runs):
        gen = torch.Generator().manual_seed(self.seed + 1000 * i + j)
        means, weights = build_mixture(separation, weight)
        component = draw_components(weights, self.n, gen)
        noise = torch.randn(self.n, 2, generator=gen, dtype=torch.float64)
        start = means[component] + math.sqrt(self.sigma ** 2 + self.terminal_variance) * noise
        model = self.model_factory(means, weights, self.sigma ** 2)
        p = exact_region_probability(separation, weight, self.sigma)
        ref_gen = torch.Generator().manual_seed(self.seed + 5000 + 1000 * i + j)
        directions = torch.randn(self.n_proj, 2, generator=ref_gen, dtype=torch.float64)
        directions = directions / directions.norm(dim=1, keepdim=True)
        clean_a = self._clean(means, weights, self.n_sw, ref_gen)
        clean_b = self._clean(means, weights, self.n_sw, ref_gen)
        reference_sorted = (clean_a @ directions.T).sort(dim=0).values
        floor = self._sliced(clean_b, reference_sorted, directions)
        rows = []
        for schedule, steps in runs:
            out = model.sample(start, self._grid(schedule, steps, separation, weight))
            hits = int(rare_region(out, means).sum())
            rows.append({"separation": separation, "weight": weight, "schedule": schedule,
                         "steps": steps, "p": p, "hits": hits, "n": self.n,
                         "sw": self._sliced(out[:self.n_sw], reference_sorted, directions)})
        return rows, {"separation": separation, "weight": weight, "p": p, "sw_floor": floor}

    def validate(self):
        path = self.out_dir / "records.json"
        cells_path = self.out_dir / "cells.json"
        schedules = [*self.schedules, *self.extra_schedules, *self.learned_schedules]
        runs = [(schedule, steps) for schedule in schedules for steps in self._schedule_budgets(schedule)]
        cached, cached_cells = {}, {}
        if self.reuse and path.exists() and cells_path.exists():
            cells = json.loads(cells_path.read_text())
            geometries = [(s, w) for s in self.separations for w in self.weights]
            if [(c["separation"], c["weight"]) for c in cells] == geometries:
                cached_cells = dict(zip(geometries, cells))
                cached = self._index(r for r in json.loads(path.read_text()) if r["n"] == self.n)
        records, self.cells = [], []
        for i, s in enumerate(self.separations):
            for j, w in enumerate(self.weights):
                missing = [(schedule, steps) for schedule, steps in runs if (s, w, schedule, steps) not in cached]
                if missing:
                    rows, info = self._cell(i, j, s, w, missing)
                    cached.update(self._index(rows))
                    if len(missing) < len(runs):
                        info = cached_cells[(s, w)]
                else:
                    info = cached_cells[(s, w)]
                records.extend(cached[(s, w, schedule, steps)] for schedule, steps in runs)
                self.cells.append(info)
            print(f"  separation {s:g} done", flush=True)
        path.write_text(json.dumps(records))
        cells_path.write_text(json.dumps(self.cells))
        return records

    def test(self, n=2_000_000, cells=((0.8, 0.02), (2.0, 0.08), (1.2, 0.005), (3.2, 0.2))):
        checks = []
        gen = torch.Generator().manual_seed(self.seed + 777)
        for s, w in cells:
            means, weights = build_mixture(s, w)
            component = draw_components(weights, n, gen)
            x = means[component] + self.sigma * torch.randn(n, 2, generator=gen, dtype=torch.float64)
            p = exact_region_probability(s, w, self.sigma)
            q = float(rare_region(x, means).double().mean())
            se = math.sqrt(p * (1 - p) / n)
            checks.append({"separation": s, "weight": w, "closed_form": p, "monte_carlo": q,
                           "z": (q - p) / se})
            assert abs(q - p) <= 4 * se
        (self.out_dir / "closed_form_check.json").write_text(json.dumps(checks, indent=2))
        return checks

    def _index(self, records):
        return {(r["separation"], r["weight"], r["schedule"], r["steps"]): r for r in records}

    def _array(self, index, budget, fn, schedules=None):
        schedules = self.schedules if schedules is None else schedules
        S, W, K = len(self.separations), len(self.weights), len(schedules)
        out = torch.zeros(S, W, K, dtype=torch.float64)
        for i, s in enumerate(self.separations):
            for j, w in enumerate(self.weights):
                for k, sched in enumerate(schedules):
                    r = index[(s, w, sched, budget)]
                    out[i, j, k] = fn(r["hits"] / r["n"], r["p"])
        return out

    def _shares(self, values):
        flat = values.reshape(-1)
        total = ((flat - flat.mean()) ** 2).sum()
        shares = {}
        for name, dim in (("separation", 0), ("weight", 1), ("schedule", 2)):
            others = [d for d in range(3) if d != dim]
            level_means = values.mean(dim=others)
            count = flat.numel() / values.shape[dim]
            shares[name] = float(count * ((level_means - flat.mean()) ** 2).sum() / total)
        shares["interactions"] = 1.0 - sum(shares.values())
        return shares

    def _budget_needed(self, index, s, w, schedule, budgets=None):
        budgets = self._schedule_budgets(schedule) if budgets is None else budgets
        needed = None
        for steps in reversed(budgets):
            r = index[(s, w, schedule, steps)]
            p, q = r["p"], r["hits"] / r["n"]
            margin = 1.96 * math.sqrt(p * (1 - p) / self.n_margin)
            if abs(q - p) > margin:
                break
            needed = steps
        return needed

    def analyze(self, records):
        index = self._index(records)
        out = {"variance_explained": {}, "peak_separation": {}, "weight_spread": {}, "budget_needed": {}}
        for budget in self.analysis_budgets:
            absolute = self._array(index, budget, lambda q, p: 100.0 * (q - p))
            log_ratio = self._array(index, budget, lambda q, p: math.log(max(q, 1e-12) / p))
            out["variance_explained"][str(budget)] = {
                "absolute_error": self._shares(absolute),
                "log_relative_error": self._shares(log_ratio),
            }
            uniform = absolute[:, :, self.schedules.index("uniform")]
            peaks = {}
            for j, w in enumerate(self.weights):
                peaks[str(w)] = self.separations[int(uniform[:, j].argmax())]
            out["peak_separation"][str(budget)] = peaks
            rare = [j for j, w in enumerate(self.weights) if w <= 0.05]
            spreads = []
            for i in range(len(self.separations)):
                column = uniform[i, rare]
                spreads.append(float((column.max() - column.min()) / column.mean()))
            out["weight_spread"][str(budget)] = {
                "per_separation": dict(zip(map(str, self.separations), spreads)),
                "median": float(torch.tensor(spreads).median()),
            }
        for schedule in [*self.schedules, *self.learned_schedules]:
            table = {}
            for s in self.separations:
                for w in self.weights:
                    table[f"{s}|{w}"] = self._budget_needed(index, s, w, schedule)
            out["budget_needed"][schedule] = table
        out["share_robustness"] = {}
        slices = {
            "full grid": (lambda s: True, lambda w: True),
            "s in [0.8, 2.4]": (lambda s: 0.8 <= s <= 2.4, lambda w: True),
            "w <= 0.05": (lambda s: True, lambda w: w <= 0.05),
            "s in [0.8, 2.4] and w <= 0.05": (lambda s: 0.8 <= s <= 2.4, lambda w: w <= 0.05),
        }
        for budget in self.analysis_budgets:
            absolute = self._array(index, budget, lambda q, p: 100.0 * (q - p))
            log_ratio = self._array(index, budget, lambda q, p: math.log(max(q, 1e-12) / p))
            table = {}
            for name, (keep_s, keep_w) in slices.items():
                si = [i for i, s in enumerate(self.separations) if keep_s(s)]
                wi = [j for j, w in enumerate(self.weights) if keep_w(w)]
                table[name] = {
                    "absolute_error": self._shares(absolute[si][:, wi]),
                    "log_relative_error": self._shares(log_ratio[si][:, wi]),
                }
            out["share_robustness"][str(budget)] = table
        (self.out_dir / "analysis.json").write_text(json.dumps(out, indent=2))
        return out


    def analyze_schedules(self, records):
        index = self._index(records)
        hand = self.schedules + self.extra_schedules
        names = [*hand, *self.learned_schedules]
        common = sorted(set(self.budgets) & set(self.extra_budgets))
        keys = [(c["separation"], c["weight"]) for c in self.cells]
        floor = float(torch.tensor([c["sw_floor"] for c in self.cells]).median())

        def err(sched, b, s_, w_):
            r = index[(s_, w_, sched, b)]
            return 100.0 * (r["hits"] / r["n"] - r["p"])

        def sw(sched, b, s_, w_):
            return index[(s_, w_, sched, b)]["sw"]

        out = {"budgets": common, "learned_budgets": self.learned_budgets if self.learned_schedules else [],
               "schedules": names, "sw_floor_median": floor, "summary": {},
               "regret": {}, "best": {}, "best_agreement": {}, "reached_by_128": {}}
        for sched in names:
            out["summary"][sched] = {}
            budgets = self.learned_budgets if sched in self.learned_schedules else common
            for b in budgets:
                e = torch.tensor([abs(err(sched, b, s_, w_)) for s_, w_ in keys])
                signed = torch.tensor([err(sched, b, s_, w_) for s_, w_ in keys])
                d = torch.tensor([sw(sched, b, s_, w_) for s_, w_ in keys])
                out["summary"][sched][str(b)] = {
                    "worst_pp": float(e.max()), "median_pp": float(e.median()), "mean_pp": float(e.mean()),
                    "cells_above_1pp": int((e > 1.0).sum()), "min_signed_pp": float(signed.min()),
                    "median_sw": float(d.median()), "worst_sw": float(d.max()),
                }
        for sched in hand:
            needed = [self._budget_needed(index, s_, w_, sched, common) for s_, w_ in keys]
            out["reached_by_128"][sched] = {
                "cells": sum(n is not None for n in needed),
                "median_nfe": float(torch.tensor([n for n in needed if n is not None], dtype=torch.float64).median())
                if any(n is not None for n in needed) else None,
            }
        for b in common:
            regret = {sched: [] for sched in hand}
            best = {}
            agree = 0
            for s_, w_ in keys:
                errs = {sched: abs(err(sched, b, s_, w_)) for sched in hand}
                top = min(errs.values())
                for sched in hand:
                    regret[sched].append(errs[sched] - top)
                best[(s_, w_)] = min(errs, key=errs.get)
                dist = {sched: sw(sched, b, s_, w_) for sched in hand}
                agree += int(min(dist, key=dist.get) == best[(s_, w_)])
            out["regret"][str(b)] = {sched: {"worst": max(v), "mean": sum(v) / len(v)} for sched, v in regret.items()}
            out["best"][str(b)] = {f"{k[0]}|{k[1]}": v for k, v in best.items()}
            out["best_agreement"][str(b)] = agree / len(keys)
        (self.out_dir / "schedule_analysis.json").write_text(json.dumps(out, indent=2))
        return out

    def _axes(self, ax):
        ax.set_xticks(range(len(self.separations)))
        ax.set_xticklabels([f"{s:g}" for s in self.separations])
        ax.set_yticks(range(len(self.weights)))
        ax.set_yticklabels([f"{w:g}" for w in self.weights])
        ax.set_xlabel("separation s")
        ax.set_ylabel("rare weight w")

    def _save_figure(self, fig, filename):
        path = self.fig_dir / filename
        fig.savefig(path, dpi=150)
        plt.close(fig)
        return path

    def _comparison_panels(self, records, schedules, budgets, *, relative=False, ratio=False):
        if relative and ratio:
            raise ValueError("Choose either relative error or probability ratio")

        def metric(q, p):
            if ratio:
                return q / p
            signed = 100.0 * (q - p)
            return signed / p if relative else signed

        budgets = [b for b in budgets if all(b in self._schedule_budgets(s) for s in schedules)]
        if not budgets:
            return budgets, None
        index = self._index(records)
        # Each array is indexed by separation, weight, schedule.
        values = np.stack([self._array(index, b, metric, schedules).numpy() for b in budgets])
        return budgets, values

    def figure_heatmaps(self, records, relative=False, hand_designed=False):
        schedules = self.schedules + self.extra_schedules if hand_designed else ["uniform", *self.learned_schedules]
        budgets = [b for b in (8, 32) if b in self.comparison_budgets]
        budgets, values = self._comparison_panels(records, schedules, budgets, relative=relative)
        if not budgets:
            return None
        filename = "factor_sweep_heatmaps_hand" if hand_designed else "factor_sweep_heatmaps"
        if relative:
            title, units = "Relative error (q − p) / p", "percent"
            filename += "_relative"
            precision = 1
        else:
            title, units = "Signed rare-region error q − p", "percentage points"
            precision = 2
        limit = max(float(np.abs(values).max()), 1.0)
        norm = (SymLogNorm(linthresh=1, vmin=-limit, vmax=limit) if relative
                else TwoSlopeNorm(vcenter=0, vmin=-limit, vmax=limit))
        fig, axes = plt.subplots(len(schedules), len(budgets), squeeze=False, sharex=True, sharey=True,
                                 figsize=(5.25 * len(budgets) + 0.9, 1.9 * len(schedules) + 0.6),
                                 constrained_layout=True)
        for row, schedule in enumerate(schedules):
            label = schedule if hand_designed else SCHEDULE_LABELS[schedule]
            for col, budget in enumerate(budgets):
                ax = axes[row, col]
                grid = values[col, :, :, row].T
                im = ax.imshow(grid, origin="lower", aspect="auto",
                               interpolation="nearest", cmap="RdBu_r", norm=norm)
                for (i, j), value in np.ndenumerate(grid):
                    red, green, blue, _ = im.cmap(im.norm(value))
                    brightness = 0.299 * red + 0.587 * green + 0.114 * blue
                    ax.text(j, i, f"{value:.{precision}f}", ha="center", va="center", fontsize=8,
                            color="white" if brightness < 0.5 else "black")
                self._axes(ax)
                ax.set_xlabel("separation s" if row == len(schedules) - 1 else "")
                ax.set_ylabel(f"{label}\nrare weight w" if col == 0 else "")
                ax.tick_params(labelsize=8)
                if row == 0:
                    ax.set_title(f"N = {budget}")
                    if hand_designed:
                        ax.tick_params(top=True, labeltop=True)
        fig.suptitle(title)
        fig.colorbar(im, ax=axes, label=units, shrink=0.85)
        return self._save_figure(fig, filename + ".png")

    def figure_curves(self, records, ratio=False, *, relative=False):
        schedules = [*self.schedules, *self.extra_schedules, *self.learned_schedules]
        budgets, values = self._comparison_panels(
            records, schedules, self.comparison_budgets, relative=relative, ratio=ratio)
        if not budgets:
            return None
        filename = "factor_sweep_curves"
        if ratio:
            title, ylabel, reference = "Ratio of rare-region probabilities", "q / p", 1
            filename += "_ratio"
        elif relative:
            title, ylabel, reference = "Relative rare-region error", "(q − p) / p (%)", 0
            filename += "_relative"
        else:
            title, ylabel, reference = "Signed rare-region error", "q − p (pp)", 0
        fig, axes = plt.subplots(len(schedules), len(budgets), squeeze=False, sharex=True, sharey=True,
                                 figsize=(3.65 * len(budgets), 2.15 * len(schedules) + 1.1))
        if relative:
            axes[0, 0].set_yscale("symlog", linthresh=1)
            axes[0, 0].yaxis.set_major_formatter(ScalarFormatter())
        colors = plt.get_cmap("viridis")(np.linspace(0.0, 0.88, len(self.weights)))
        tall = len(schedules) > 4
        for row, schedule in enumerate(schedules):
            label = SCHEDULE_LABELS[schedule] if schedule in self.learned_schedules or not tall else schedule
            for col, budget in enumerate(budgets):
                ax = axes[row, col]
                for j, (color, w) in enumerate(zip(colors, self.weights)):
                    ax.plot(self.separations, values[col, :, j, row], color=color,
                            marker="o", markersize=2.5, label=f"w = {w:g}")
                ax.axhline(reference, color="gray", lw=0.8, linestyle="--")
                ax.set_xscale("log")
                ax.set_xticks(self.separations, [f"{s:g}" for s in self.separations], fontsize=8)
                ax.minorticks_off()
                ax.grid(alpha=0.25)
                if row == 0 or (tall and row == len(schedules) - len(self.learned_schedules)):
                    ax.set_title(f"N = {budget}")
                    if tall:
                        ax.tick_params(top=True, labeltop=True)
                if col == 0:
                    ax.set_ylabel(f"{label}\n{ylabel}")
                if row == len(schedules) - 1:
                    ax.set_xlabel("separation s")
        if ratio:
            axes[0, 0].set_yscale("log")
            ticks = [0.25, 0.5, 1, 2, 3, 5, 10, 20, 40]
            low, high = axes[0, 0].get_ylim()
            axes[0, 0].set_yticks([v for v in ticks if low <= v <= high])
            axes[0, 0].yaxis.set_major_formatter(ScalarFormatter())
        fig.suptitle(title, y=0.995 if tall else 0.98)
        handles, labels = axes[0, 0].get_legend_handles_labels()
        ncol = min(len(labels), 6)
        fig.legend(handles, labels, loc="lower center", ncol=ncol, frameon=False)
        if tall:
            fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.985), ncol=ncol, frameon=False)
        fig.tight_layout(rect=(0, 0.025, 1, 0.98) if tall else (0, 0.06, 1, 1))
        return self._save_figure(fig, filename + ".png")

    def figure_budget(self, analysis):
        schedules = [*self.schedules, *self.learned_schedules]
        cols = min(3, len(schedules))
        rows = math.ceil(len(schedules) / cols)
        fig, axes = plt.subplots(rows, cols, figsize=(4.8 * cols, 3.15 * rows),
                                 squeeze=False, constrained_layout=True)
        budgets = sorted({b for s in schedules for b in self._schedule_budgets(s)})
        cmap = plt.get_cmap("viridis", len(budgets)).copy()
        cmap.set_bad("lightgray")
        norm = BoundaryNorm(np.arange(len(budgets) + 1) - 0.5, cmap.N)
        for ax, schedule in zip(axes.flat, schedules):
            maximum = max(self._schedule_budgets(schedule))
            table = analysis["budget_needed"][schedule]
            array = np.full((len(self.weights), len(self.separations)), np.nan)
            for i, s in enumerate(self.separations):
                for j, w in enumerate(self.weights):
                    needed = table[f"{s}|{w}"]
                    if needed is not None:
                        array[j, i] = budgets.index(needed)
                    label = str(needed) if needed is not None else f">{maximum}"
                    color = "black" if needed is None or array[j, i] >= 0.6 * (len(budgets) - 1) else "white"
                    ax.text(i, j, label, ha="center", va="center", fontsize=8, color=color)
            im = ax.imshow(np.ma.masked_invalid(array), origin="lower", aspect="auto",
                           interpolation="nearest", cmap=cmap, norm=norm)
            ax.set_title(f"{SCHEDULE_LABELS[schedule]} (tested through {maximum})")
            self._axes(ax)
            ax.tick_params(labelsize=8)
        for ax in list(axes.flat)[len(schedules):]:
            ax.axis("off")
        bar = fig.colorbar(im, ax=axes, ticks=range(len(budgets)), label="NFE", shrink=0.85)
        bar.ax.set_yticklabels(budgets)
        return self._save_figure(fig, "factor_sweep_budget.png")

    def figure_schedule_placement(self):
        hand = self.schedules + self.extra_schedules
        steps_list = [b for b in (8, 32) if b in self.comparison_budgets] or self.comparison_budgets[:2]
        fig, axes = plt.subplots(1, len(steps_list), figsize=(6.1 * len(steps_list), 4.9),
                                 sharex=True, sharey=True, squeeze=False)
        for ax, steps in zip(axes[0], steps_list):
            fraction = np.arange(steps) / steps
            for name in hand:
                sigma = self._grid(name, steps).sqrt()
                ax.plot(fraction, sigma[:-1], marker=".", ls="--", lw=1.2, label=SCHEDULE_LABELS[name])
            for name in self.learned_schedules:
                grids = torch.stack([self._grid(name, steps, s, w).sqrt()[:-1]
                                     for s in self.separations for w in self.weights]).numpy()
                style = LEARNED_STYLES[name]
                if name != "shared":
                    ax.fill_between(fraction, grids.min(axis=0), grids.max(axis=0),
                                    color=style["color"], alpha=0.15, linewidth=0)
                ax.plot(fraction, np.median(grids, axis=0), **style, lw=1.8, markersize=3,
                        label=SCHEDULE_LABELS[name])
            ax.set_title(f"N = {steps}")
            ax.set_yscale("log")
            ax.set_ylim(bottom=1e-5)
            ax.grid(True, alpha=0.25)
            ax.set_xlabel("step index / N")
        axes[0, 0].set_ylabel("sigma at start of step")
        handles, labels = axes[0, 0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, fontsize=8)
        fig.tight_layout(rect=(0, 0.14, 1, 1))
        return self._save_figure(fig, "factor_sweep_schedules.png")

    def figure_schedule_performance(self, sched):
        names = sched["schedules"]
        budgets = sorted({int(b) for summary in sched["summary"].values() for b in summary if int(b) <= 32})
        if not budgets:
            return None
        fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
        panels = [("worst_pp", "Worst absolute error (pp)"),
                  ("median_pp", "Median absolute error (pp)"),
                  ("mean_pp", "Mean absolute error (pp)"),
                  ("median_sw", "Median sliced Wasserstein distance")]
        cmap = plt.get_cmap("tab10")
        for ax, (key, title) in zip(axes.flat, panels):
            for k, name in enumerate(names):
                summary = sched["summary"][name]
                tested = [b for b in budgets if str(b) in summary]
                if name in self.learned_schedules:
                    # The network and per-layout curves nearly coincide.
                    style = dict(LEARNED_STYLES[name], lw=2.1, ls="--" if name == "per_layout" else "-")
                else:
                    style = {"color": cmap(k), "ls": "-" if name in self.schedules else "--",
                             "marker": ".", "lw": 1.2, "alpha": 0.8}
                ax.plot(tested, [summary[str(b)][key] for b in tested], markersize=4,
                        label=SCHEDULE_LABELS[name], **style)
            ax.set_xscale("log", base=2)
            ax.set_yscale("log")
            ax.yaxis.set_major_locator(LogLocator(subs=(1, 2, 5)))
            ax.yaxis.set_major_formatter("{x:g}")
            ax.yaxis.set_minor_formatter(NullFormatter())
            ax.set_xticks(budgets, labels=[str(b) for b in budgets])
            ax.set_xlabel("NFE")
            ax.set_title(title)
            ax.grid(True, which="both", alpha=0.25)
        floor = sched["sw_floor_median"]
        sw_ax = axes[1, 1]
        sw_ax.axhline(floor, color="gray", linestyle=":")
        sw_ax.annotate("clean-sample floor", xy=(budgets[0], floor), xytext=(0, 4),
                       textcoords="offset points", color="gray", fontsize=8)
        handles, labels = axes[0, 0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, fontsize=9)
        fig.tight_layout(rect=(0, 0.09, 1, 1))
        return self._save_figure(fig, "factor_sweep_schedule_performance.png")

    def figure_schedule_best(self, sched):
        names = self.schedules + self.extra_schedules
        cmap = plt.get_cmap("tab10")
        budgets = [b for b in (8, 32) if b in sched["budgets"]]
        if not budgets:
            return None
        fig, axes = plt.subplots(1, len(budgets), figsize=(7.5 * len(budgets), 5.5), squeeze=False)
        for ax, b in zip(axes[0], budgets):
            grid = np.zeros((len(self.weights), len(self.separations)))
            for i, s_ in enumerate(self.separations):
                for j, w_ in enumerate(self.weights):
                    grid[j, i] = names.index(sched["best"][str(b)][f"{s_}|{w_}"])
            ax.imshow(grid, origin="lower", aspect="auto", interpolation="nearest", cmap=matplotlib.colors.ListedColormap(
                [cmap(k) for k in range(len(names))]), vmin=-0.5, vmax=len(names) - 0.5)
            for i in range(len(self.separations)):
                for j in range(len(self.weights)):
                    ax.text(i, j, SCHEDULE_SHORT[names[int(grid[j, i])]],
                            ha="center", va="center", fontsize=7, color="white")
            ax.set_title(f"schedule with the smallest error in each geometry, N = {b}")
            self._axes(ax)
        handles = [matplotlib.patches.Patch(color=cmap(k), label=f"{SCHEDULE_SHORT[n]}: {SCHEDULE_LABELS[n]}") for k, n in enumerate(names)]
        fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=8)
        fig.tight_layout(rect=(0, 0.1, 1, 1))
        out = self.fig_dir / "factor_sweep_schedule_best.png"
        fig.savefig(out)
        plt.close(fig)
        return out

    def run(self):
        self.setup()
        self.train()
        checks = self.test()
        print("closed form vs Monte Carlo, z scores:", [round(c["z"], 2) for c in checks])
        self.check_grids()
        records = self.validate()
        analysis = self.analyze(records)
        sched = self.analyze_schedules(records)
        figures = (self.figure_heatmaps(records), self.figure_heatmaps(records, relative=True),
                   self.figure_heatmaps(records, hand_designed=True),
                   self.figure_heatmaps(records, relative=True, hand_designed=True),
                   self.figure_curves(records), self.figure_curves(records, relative=True),
                   self.figure_curves(records, ratio=True),
                   self.figure_budget(analysis),
                   self.figure_schedule_placement(), self.figure_schedule_performance(sched),
                   self.figure_schedule_best(sched))
        for fig in figures:
            if fig is not None:
                print("wrote", fig.name)
        return analysis


def main():
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=100000)
    p.add_argument("--budgets", type=int, nargs="+")
    p.add_argument("--reuse", action="store_true")
    p.add_argument("--out-dir")
    a = p.parse_args()
    config = {"n": a.n, "reuse": a.reuse}
    if a.budgets:
        config["budgets"] = a.budgets
    if a.out_dir:
        config["out_dir"] = a.out_dir
    FactorSweepExperiment(config).run()


if __name__ == "__main__":
    main()
