"""Compare within-blob spread after exact-score Euler denoising."""

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from multiprocessing import get_context

import matplotlib
import numpy as np
import torch

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LogNorm, Normalize
from matplotlib.lines import Line2D

from models import ROOT
from models.blob_em import fit_blobs, posterior
from models.learned_schedule import SIGMA, TERMINAL_VARIANCE, build_mixture, fit_layout
from starter.generate_data import draw
from starter.starter import sample
from .learned_schedule_experiment import HAND, LEARNED, LearnedScheduleExperiment

SEPARATIONS = (0.4, 0.6, 0.8, 1.0, 1.2, 1.6, 2.0, 2.4, 3.2, 4.0)
WEIGHTS = (0.005, 0.02, 0.05, 0.1, 0.2)
BUDGETS = (4, 32)
METHODS = ("uniform", "quadratic", "two_piece", "network", "per_layout")
VARIANCE_METHODS = HAND + LEARNED
BLOBS = ("left", "right", "rare")
COLORS = ("#2862b8", "#008573", "#ee491c")
INK = "#172d44"
# Covers the full range of denoised coordinates across all 500 runs.
AXIS_LIMITS = (-10, 10)
N = 10_000
SEED = 940
RESULTS = ROOT / "results" / "posterior_blobs"
FIGURES = ROOT / "figures" / "posterior_blobs"
REPORT_FIGURES = ROOT / "report" / "Figures"
REPORT = ROOT / "docs" / "0_foundations" / "POSTERIOR_BLOBS.md"


def fit_extra(job):
    steps, s, w, seed = job
    torch.set_num_threads(1)
    theta, _ = fit_layout(s, w, steps, seed=seed)
    print(f"Fitted {steps} steps for s={s}, w={w}", flush=True)
    return f"{steps}|{s}|{w}", theta.tolist()


def load_schedules():
    """Extend the original lookup in memory, leaving the factor sweep unchanged."""
    schedules = LearnedScheduleExperiment({"budgets": BUDGETS})
    schedules.setup()
    schedules.train()
    layouts = schedules.params["per_layout"]
    cache = RESULTS / "extra_schedules.json"
    extra = json.loads(cache.read_text()) if cache.exists() else {}
    jobs = []
    for steps in BUDGETS:
        for i, (s, w) in enumerate(product(SEPARATIONS, WEIGHTS)):
            key = f"{steps}|{s}|{w}"
            if key not in layouts and key not in extra:
                jobs.append((steps, s, w, 1000 * steps + len(schedules.layouts) + i))
    if jobs:
        with ProcessPoolExecutor(max_workers=5, mp_context=get_context("spawn")) as pool:
            for key, logits in pool.map(fit_extra, jobs):
                extra[key] = logits
                cache.write_text(json.dumps(extra, indent=1) + "\n")
    layouts.update(extra)
    return schedules


def layout_name(s, w):
    return f"s{s}_w{w}"


def layout_anchor(s, w):
    return f"separation-{s}-and-weight-{w}".replace(".", "")


def generate(schedules, s, w):
    means, weights = (t.numpy() for t in build_mixture(s, w))
    seed = np.random.SeedSequence([SEED, round(w * 1000), round(s * 10)])
    start_seed, label_seed = seed.spawn(2)
    terminal = draw(np.random.default_rng(start_seed), N, means, weights, SIGMA ** 2 + TERMINAL_VARIANCE)
    # Common random numbers pair the categorical draws across the ten samplers.
    u = np.random.default_rng(label_seed).random(N)
    arrays = dict(means=means, weights=weights, base_variance=SIGMA ** 2,
                  terminal_variance=TERMINAL_VARIANCE, terminal=terminal, label_uniforms=u)
    for steps, method in product(BUDGETS, METHODS):
        grid = schedules.grid(method, steps, s, w).numpy()
        if (len(grid) != steps + 1 or grid[0] != TERMINAL_VARIANCE or grid[-1] != 0
                or not np.all(np.diff(grid) < 0)):
            raise ValueError(f"Invalid grid for {method}, {steps}, {s}, {w}")
        points = sample(terminal, grid, means, weights, SIGMA ** 2)
        key = f"{method}_{steps}"
        arrays[key] = points
        arrays[key + "_grid"] = grid
    return arrays


def fit_and_label(arrays):
    """Fit weights and variances at fixed ground-truth means, then draw posterior labels."""
    initial_variances = np.full(len(BLOBS), float(arrays["base_variance"]))
    for steps, method in product(BUDGETS, METHODS):
        key = f"{method}_{steps}"
        points = arrays[key]
        fit = fit_blobs(points, arrays["means"], initial_variances, arrays["weights"])
        probabilities = posterior(points, fit.means, fit.variances, fit.weights)
        if not np.allclose(probabilities.sum(axis=1), 1):
            raise ValueError(f"Invalid EM posterior for {key}")
        cdf = probabilities.cumsum(axis=1)[:, :-1]
        arrays[key + "_labels"] = (arrays["label_uniforms"][:, None] >= cdf).sum(axis=1).astype(np.uint8)
        arrays[key + "_em_means"] = fit.means
        arrays[key + "_em_variances"] = fit.variances
        arrays[key + "_em_weights"] = fit.weights
        arrays[key + "_em_iterations"] = fit.iterations
        arrays[key + "_em_log_likelihood"] = fit.log_likelihood


def fitted_parameters(arrays, s, w):
    for steps, method in product(BUDGETS, METHODS):
        key = f"{method}_{steps}_em"
        means = arrays[key + "_means"]
        weights = arrays[key + "_weights"]
        for i, blob in enumerate(BLOBS):
            variance = arrays[key + "_variances"][i]
            yield dict(separation=s, rare_weight=w, steps=steps, schedule=method, blob=blob,
                       mean_x=means[i, 0], mean_y=means[i, 1], weight=weights[i],
                       mean_shift=np.linalg.norm(means[i] - arrays["means"][i]),
                       variance=variance, relative_variance=variance / SIGMA ** 2,
                       iterations=int(arrays[key + "_iterations"]),
                       mean_log_likelihood=float(arrays[key + "_log_likelihood"]))


def statistics(arrays, s, w):
    rows = []
    for steps, method in product(BUDGETS, METHODS):
        key = f"{method}_{steps}"
        points, labels = arrays[key], arrays[key + "_labels"]
        for i, blob in enumerate(BLOBS):
            group = points[labels == i]
            variance = group.var(axis=0, ddof=1) if len(group) > 1 else np.full(2, np.nan)
            mean_variance = variance.mean()
            rows.append(dict(separation=s, rare_weight=w, steps=steps, schedule=method,
                             blob=blob, count=len(group), var_x=variance[0], var_y=variance[1],
                             mean_variance=mean_variance, relative_variance=mean_variance / SIGMA ** 2))
    return rows


def display_name(method):
    if method.startswith("power_"):
        return "Power " + method.split("_")[1]
    if method == "edm_7":
        return "EDM 7"
    return method.replace("_", "-").capitalize()


def region_ids(points):
    """Fixed nearest-mean regions of the starter, used only for diagnostics."""
    x, y = points.T
    return np.where(y > np.abs(x), 2, (x > 0).astype(int))


def region_statistics(arrays, s, w):
    for steps, method in product(BUDGETS, METHODS):
        key = f"{method}_{steps}"
        labels = arrays[key + "_labels"]
        regions = region_ids(arrays[key])
        for i, blob in enumerate(BLOBS):
            counts = np.bincount(regions[labels == i], minlength=len(BLOBS))
            n = counts.sum()
            outside = n - counts[i]
            yield dict(separation=s, rare_weight=w, steps=steps, schedule=method, blob=blob,
                       count=n, left_region=counts[0], right_region=counts[1], rare_region=counts[2],
                       outside_count=outside, outside_fraction=outside / n if n else np.nan)


def draw_regions(ax, fixed_means):
    lo, hi = AXIS_LIMITS
    ax.set(xlim=AXIS_LIMITS, ylim=AXIS_LIMITS, aspect="equal", axisbelow=True)
    # The three means have equal norm. Only these rays of the bisectors
    # separate nearest-mean regions. The upper wedge belongs to the rare mean.
    for color, width in [("white", 2.5), (INK, 1.15)]:
        ax.plot([lo, 0, hi], [-lo, 0, hi], color=color, lw=width, zorder=2)
        ax.plot([0, 0], [lo, 0], color=color, lw=width, zorder=2)
    for color, width in [("white", 2.8), (INK, 1.35)]:
        ax.plot(*fixed_means.T, "+", color=color, ms=6.5, mew=width, zorder=3)
    ax.locator_params(axis="both", nbins=5)
    ax.grid(color="#e9eef3", linewidth=.65)
    ax.tick_params(labelsize=10, colors="#476078", length=0, pad=5)
    for spine in ax.spines.values():
        spine.set_color("#c6d1de")


def scatter_blob(ax, xy, labels, i):
    rare = BLOBS[i] == "rare"
    ax.scatter(*xy[labels == i].T, s=5 if rare else 2.5, color=COLORS[i],
               alpha=.78 if rare else .4, linewidths=0)


def plot_separate(arrays, region_index, s, w, steps):
    fig, axes = plt.subplots(3, 5, figsize=(15, 11.7), sharex=True, sharey=True)
    fig.subplots_adjust(left=.069, right=.99, top=.90, bottom=.092, wspace=.14, hspace=.32)
    fig.text(.025, .954, f"{steps} steps    /    Separation {s:.1f}    /    Rare weight {w:.1%}",
             fontsize=17, color=INK, weight="bold")
    handles = [Line2D([], [], color=INK, lw=1.4),
               Line2D([], [], marker="+", color=INK, ls="", ms=10, mew=1.8)]
    fig.legend(handles, ["Region boundary", "Fixed means"], ncol=2,
               loc="upper right", bbox_to_anchor=(.99, .988), frameon=False, fontsize=12,
               labelcolor=INK, handlelength=1.25, handletextpad=.45, columnspacing=1.5)
    for col, method in enumerate(METHODS):
        key = f"{method}_{steps}"
        xy, labels = arrays[key], arrays[key + "_labels"]
        axes[0, col].set_title(display_name(method), fontsize=14, weight="bold", color=INK, pad=10)
        for i, (blob, color) in enumerate(zip(BLOBS, COLORS)):
            ax = axes[i, col]
            scatter_blob(ax, xy, labels, i)
            draw_regions(ax, arrays[key + "_em_means"])
            if col == 0:
                ax.set_ylabel(f"{blob.capitalize()} blob", color=color, fontsize=15, weight="bold", labelpad=8)
            stats = region_index[s, w, steps, method, blob]
            destinations = "   ·   ".join(f"{stats[b + '_region']:,} {b}" for b in BLOBS if b != blob)
            outside = stats["outside_fraction"]
            rate = "0%" if outside == 0 else ("<0.1%" if outside < .001 else f"{outside:.1%}")
            offset = .11 if i == len(BLOBS) - 1 else 0
            ax.text(.5, -.052 - offset, f"{rate} outside", transform=ax.transAxes, ha="center", va="top",
                    fontsize=12, color=INK, weight="bold")
            ax.text(.5, -.145 - offset, destinations, transform=ax.transAxes, ha="center", va="top",
                    fontsize=11, color=INK)
    fig.savefig(FIGURES / f"{layout_name(s, w)}_regions_{steps}.png", dpi=150)
    plt.close(fig)


def draw_combined_blobs(ax, arrays, method, steps):
    key = f"{method}_{steps}"
    xy, labels = arrays[key], arrays[key + "_labels"]
    for i in range(len(BLOBS)):
        scatter_blob(ax, xy, labels, i)
    draw_regions(ax, arrays[key + "_em_means"])


def add_blob_legend(fig, top=.995):
    handles = [Line2D([], [], marker="o", color=c, ls="", ms=8) for c in COLORS]
    handles.append(Line2D([], [], marker="+", color=INK, ls="", ms=10, mew=1.8))
    fig.legend(handles, ["Left", "Right", "Rare", "Fixed means"], ncol=4, loc="upper right",
               frameon=False, bbox_to_anchor=(.99, top), fontsize=13, handletextpad=.25,
               labelcolor=INK, columnspacing=1.5)


def plot_layout(arrays, s, w):
    fig, axes = plt.subplots(2, 5, figsize=(15, 7), sharex=True, sharey=True)
    fig.subplots_adjust(left=.069, right=.99, top=.835, bottom=.075, wspace=.14, hspace=.1)
    fig.text(.03, .94, f"Separation {s:.1f}    /    Rare weight {w:.1%}",
             fontsize=17, color=INK, weight="bold")
    for row, steps in enumerate(BUDGETS):
        for col, method in enumerate(METHODS):
            ax = axes[row, col]
            draw_combined_blobs(ax, arrays, method, steps)
            if row == 0:
                ax.set_title(display_name(method), fontsize=14, weight="bold", color=INK, pad=10)
            if col == 0:
                ax.set_ylabel(f"{steps} steps", fontsize=14, weight="bold", color=INK, labelpad=8)
    add_blob_legend(fig)
    fig.savefig(FIGURES / f"{layout_name(s, w)}.png", dpi=150)
    plt.close(fig)


def plot_report_layout(arrays, s, w):
    panels = list(product(BUDGETS, ("uniform", "quadratic")))
    fig, axes = plt.subplots(1, len(panels), figsize=(14, 4.55), sharex=True, sharey=True)
    fig.subplots_adjust(left=.04, right=.985, top=.77, bottom=.09, wspace=.11)
    fig.text(.04, .90, f"Separation {s:.1f}    /    Rare weight {w:.1%}",
             fontsize=17, color=INK, weight="bold")
    for ax, (steps, method) in zip(axes, panels):
        draw_combined_blobs(ax, arrays, method, steps)
        ax.set_title(f"{display_name(method)} · {steps} steps", fontsize=14, weight="bold", color=INK, pad=10)
    add_blob_legend(fig, top=.965)
    REPORT_FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(REPORT_FIGURES / f"{layout_name(s, w)}_uniform_quadratic.png", dpi=180)
    plt.close(fig)


def variance_comparison():
    """Use archived EM fits where available and the same noisy starts for the other grids."""
    schedules = LearnedScheduleExperiment({"budgets": BUDGETS})
    schedules.params = json.loads((schedules.out_dir / "schedules.json").read_text())
    # The extra hand-designed and shared grids can be reused across all layouts.
    grids = {(steps, method): schedules.grid(method, steps).numpy()
             for steps, method in product(BUDGETS, VARIANCE_METHODS) if method not in METHODS}
    rows = {}
    for s, w in product(SEPARATIONS, WEIGHTS):
        with np.load(RESULTS / "samples" / f"{layout_name(s, w)}.npz") as data:
            terminal, means, weights = data["terminal"], data["means"], data["weights"]
            base = float(data["base_variance"])
            for steps, method in product(BUDGETS, VARIANCE_METHODS):
                if method in METHODS:
                    variances = data[f"{method}_{steps}_em_variances"]
                else:
                    points = sample(terminal, grids[steps, method], means, weights, base)
                    variances = fit_blobs(points, means, np.full(len(BLOBS), base), weights).variances
                for blob, value in zip(BLOBS, variances):
                    rows[s, w, steps, method, blob] = dict(
                        separation=s, rare_weight=w, steps=steps, schedule=method, blob=blob,
                        variance=value, relative_variance=value / base)
    return rows


def variance_scale(index):
    """Use the same logarithmic variance scale for all overview and report panels."""
    variances = [r["variance"] for r in index.values()]
    low = int(np.floor(np.log2(min(variances))))
    high = int(np.ceil(np.log2(max(variances))))
    norm = LogNorm(2 ** low, 2 ** high)
    ticks = [2 ** k for k in range(low, high + 1)]
    return norm, ticks


def draw_overview_panels(axes, index, blob, methods, metric, norm, cmap):
    for row, steps in enumerate(BUDGETS):
        for col, method in enumerate(methods):
            ax = axes[row, col]
            values = np.array([[index[s, w, steps, method, blob][metric]
                                for w in WEIGHTS] for s in SEPARATIONS])
            im = ax.imshow(values, norm=norm, cmap=cmap, aspect="auto")
            for (i, j), value in np.ndenumerate(values):
                label = f"{100 * value:.2f}" if metric == "weight" else f"{value:.3f}"
                ax.text(j, i, label, fontsize=10 if metric == "weight" else 8, ha="center", va="center",
                        color="white" if norm(value) > .58 else INK)
            ax.set_xticks(range(len(WEIGHTS)), [f"{100*w:g}%" for w in WEIGHTS])
            ax.set_yticks(range(len(SEPARATIONS)), SEPARATIONS)
            ax.tick_params(length=0, labelbottom=True, labelsize=11, colors=INK, pad=5)
            ax.spines[:].set_visible(False)
            if col == 0:
                ax.set_ylabel(f"{steps} steps", fontsize=14, weight="bold", color=INK, labelpad=10)
            if row == 0:
                ax.set_title(display_name(method), fontsize=14, weight="bold", color=INK, pad=10)
    return im


def draw_colorbar(fig, im, bounds, ticks, tick_labels):
    bar = fig.colorbar(im, cax=fig.add_axes(bounds), orientation="horizontal")
    bar.set_ticks(ticks, labels=tick_labels)
    bar.ax.minorticks_off()
    bar.ax.tick_params(colors=INK, labelsize=11, length=0, pad=6)
    bar.outline.set_visible(False)


def plot_common_variances(index):
    """Combine the two common blobs for the report using the hand-designed schedules."""
    norm, ticks = variance_scale(index)
    fig = plt.figure(figsize=(3.1 * len(HAND), 15.25))
    groups = fig.add_gridspec(2, 1, left=.06, right=.99, top=.89, bottom=.04, hspace=.12)
    fig.text(.015, .96, "Common blob variance across eight hand-designed schedules",
             color=INK, weight="bold", fontsize=21)
    fig.text(.015, .932, "Rows show separation   /   Columns show initial rare weight",
             color=INK, fontsize=14)
    for i, blob in enumerate(("left", "right")):
        grid = groups[i].subgridspec(len(BUDGETS), len(HAND), hspace=.16, wspace=.07)
        axes = grid.subplots(sharex=True, sharey=True)
        im = draw_overview_panels(axes, index, blob, HAND, "variance", norm, "YlGnBu")
        center = (axes[0, 0].get_position().y1 + axes[-1, 0].get_position().y0) / 2
        fig.text(.015, center, f"{blob.capitalize()} common blob", rotation=90,
                 ha="center", va="center", fontsize=16, weight="bold", color=COLORS[i])
    fig.text(.79, .96, "Fitted EM variance per axis", ha="center", color=INK, fontsize=14)
    draw_colorbar(fig, im, [.615, .938, .35, .01], ticks, [f"{x:g}" for x in ticks])
    REPORT_FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(REPORT_FIGURES / "common_blobs_variance_hand_designed.png", dpi=200)
    plt.close(fig)


def plot_overview(index, blob, metric="variance"):
    if metric == "weight":
        title = f"{blob.capitalize()} blob fitted EM weight (%)"
        filename = f"{blob}_weight.png"
        # Keep the common blobs comparable and resolve sub-percent rare weights.
        if blob == "rare":
            norm = LogNorm(.0003, .25)
            ticks = [.0003, .001, .003, .01, .03, .1, .25]
            cmap = "YlOrRd"
        else:
            norm = Normalize(.36, .52)
            ticks = np.linspace(.36, .52, 9)
            cmap = "YlGnBu"
        tick_labels = [f"{100*x:g}%" for x in ticks]
    else:
        title = f"{blob.capitalize()} blob fitted EM variance per axis"
        filename = f"{blob}_variance.png"
        norm, ticks = variance_scale(index)
        tick_labels = [f"{x:g}" for x in ticks]
        cmap = "YlGnBu"
    methods = METHODS if metric == "weight" else VARIANCE_METHODS
    fig, axes = plt.subplots(len(BUDGETS), len(methods), figsize=(3 * len(methods), 11),
                             sharex=True, sharey=True)
    if metric == "weight":
        fig.subplots_adjust(left=.075, right=.985, top=.85, bottom=.18, hspace=.24, wspace=.13)
    else:
        fig.subplots_adjust(left=.039, right=.99, top=.81, bottom=.16, hspace=.22, wspace=.10)
        for start, end, label, color in [(0, len(HAND), "Hand-designed schedules", "#2862b8"),
                                         (len(HAND), len(methods), "Learned schedules", "#008573")]:
            left = axes[0, start].get_position().x0
            right = axes[0, end - 1].get_position().x1
            fig.text((left + right) / 2, .892, label, ha="center", weight="bold", fontsize=16, color=color)
            fig.add_artist(Line2D([left, right], [.878, .878], transform=fig.transFigure, color=color))
    fig.text(.025, .935, title, color=INK, weight="bold", fontsize=18)
    fig.text(.975, .935, "Rows show separation   /   Columns show initial rare weight",
             color=INK, ha="right", fontsize=13)
    im = draw_overview_panels(axes, index, blob, methods, metric, norm, cmap)
    draw_colorbar(fig, im, [.29, .075, .42, .019], ticks, tick_labels)
    fig.savefig(FIGURES / filename, dpi=150)
    plt.close(fig)


def write_report(index, region_index, fitted, comparison):
    lines = [r"""# Blob membership and spread after denoising

We fit a separate three-component Gaussian mixture by **expectation-maximization (EM)** to each set of 10,000 denoised points.
Ten separations and five rare weights give 50 layouts. The variance comparison covers 11 schedules at 4 and 32 steps (1,100 fits). The weight plots, region counts and layout tables cover five of those schedules (500 fits). We **fix the three means at their ground-truth positions** and estimate only the weights and variances.

[Fitted weights](#fitted-weights-by-blob) · [Browse layouts](#layouts) · [Variance heatmaps](#absolute-variance-by-blob) · [Variance data](../../results/posterior_blobs/variance_comparison.csv) · [EM parameters](../../results/posterior_blobs/em_parameters.csv) · [Region counts](../../results/posterior_blobs/regions.csv) · [Sample variances](../../results/posterior_blobs/variances.csv) · [Reproduction](#reproduction)

## Interpreting the fits

The centers stay at $(-s,0)$, $(s,0)$ and $(0,s)$ throughout EM. Crosses show these fixed locations.
Each blob has its own weight and one variance shared by its x and y axes. We initialize the weights and variances at their clean values and update them using the denoised points.

The rare weight in each layout heading is the initial weight $w$. The fitted rare weight can differ from $w$, even with the center fixed.
The sampled count varies around the sum of the final rare posterior probabilities. We use the same label for a point's plot color, region counts and sample variance.

## Fitted weights by blob

Each cell reports the **fitted EM weight as a percentage**. Read the same cell in all three figures to see how a run divides its weight among the components. The three values sum to 100% before rounding.

| Initial rare weight | 0.5% | 2% | 5% | 10% | 20% |
|:---|---:|---:|---:|---:|---:|
| Initial weight of each common blob | 49.75% | 49% | 47.5% | 45% | 40% |

The rare plot uses a logarithmic color scale so weights below 1% remain visible. The two common plots share a linear scale.

![Fitted rare blob weights for all 500 runs](../../figures/posterior_blobs/rare_weight.png)

![Fitted left blob weights for all 500 runs](../../figures/posterior_blobs/left_weight.png)

![Fitted right blob weights for all 500 runs](../../figures/posterior_blobs/right_weight.png)

### Rare counts at separation 2.0 and weight 0.005

The clean expectation is 50 rare points out of 10,000. Each row below uses the same noisy inputs and uniform draws. [View the plots](#separation-20-and-weight-0005).

| Steps | Schedule | Fitted rare weight | Fitted rare variance | Sampled rare count |
|---:|:---|---:|---:|---:|"""]
    for steps, method in product(BUDGETS, METHODS):
        key = (2.0, 0.005, steps, method, "rare")
        fit = fitted[key]
        lines.append(f"| {steps} | {display_name(method)} | {fit['weight']:.3%} | "
                     f"{fit['variance']:.4f} | {index[key]['count']:,} |")
    lines.append(r"""
## Where points from each blob land

Each layout has two figures with **one row per posterior-sampled blob** and one column per schedule.
The dark lines show the original nearest-mean regions for comparison. The rare region lies above $y=|x|$. Below that V, the ray $x=0, y\leq 0$ separates left and right.
The regions stay fixed across samplers and play no role in fitting or drawing labels.

**Outside** gives the percentage of each sampled group lying in another region. The counts below it show the two destinations.
These are final positions. Overlapping Gaussians can produce points outside their own regions even under exact sampling.

### Example with overlapping blobs

At [separation 0.4 and weight 0.005](#separation-04-and-weight-0005), the 32-step two-piece sampler gives the following counts.

| Sampled blob | Left region | Right region | Rare region | Outside own region |
|:---|---:|---:|---:|---:|""")
    example = [region_index[0.4, 0.005, 32, "two_piece", blob] for blob in BLOBS]
    for row in example:
        counts = " | ".join(f"{row[b + '_region']:,}" for b in BLOBS)
        lines.append(f"| {row['blob'].capitalize()} | {counts} | {row['outside_fraction']:.1%} |")
    top = fitted[0.4, 0.005, 32, "two_piece", "rare"]
    lines.append(f"\nThe rare mean stays at (0, 0.4). Its fitted weight is {top['weight']:.3%} "
                 f"and its fitted variance is {top['variance']:.4f}.")
    lines.append(r"""
## Median EM variance

Each cell reports the median fitted per-axis variance across 50 layouts. The clean per-axis variance is **0.1225**.
EM uses posterior probabilities and squared distances from the fixed center. The sample variances use randomly drawn labels and deviations from each group's sample mean. Both quantities appear in the layout tables.

| Steps | Schedule | Left variance | Right variance | Rare variance |
|---:|:---|---:|---:|---:|""")
    for steps, method in product(BUDGETS, VARIANCE_METHODS):
        values = []
        for blob in BLOBS:
            value = np.median([comparison[s, w, steps, method, blob]["variance"]
                               for s, w in product(SEPARATIONS, WEIGHTS)])
            values.append(f"{value:.4f}")
        lines.append(f"| {steps} | {display_name(method)} | " + " | ".join(values) + " |")

    lines.append(r"""
## Absolute variance by blob

Each heatmap compares [eight hand-designed and three learned schedules](FACTOR_SWEEP.md#hand-designed-and-learned-step-schedules) at **4 and 32 steps**.
Each cell shows the fitted EM variance per axis, rounded to three decimal places. Rows show separation and columns show initial rare weight.
All three figures use the same logarithmic color scale. Select a figure to see it at full resolution or [download the values](../../results/posterior_blobs/variance_comparison.csv).

### Left common blob

[![Left common blob absolute variance across 11 schedules at 4 and 32 steps](../../figures/posterior_blobs/left_variance.png)](../../figures/posterior_blobs/left_variance.png)

### Right common blob

[![Right common blob absolute variance across 11 schedules at 4 and 32 steps](../../figures/posterior_blobs/right_variance.png)](../../figures/posterior_blobs/right_variance.png)

### Rare blob

[![Rare blob absolute variance across 11 schedules at 4 and 32 steps](../../figures/posterior_blobs/rare_variance.png)](../../figures/posterior_blobs/rare_variance.png)

## How a point gets its color

The [EM implementation](../../src/models/blob_em.py) uses one initialization per run. The first E-step uses means $(-s,0)$, $(s,0)$ and $(0,s)$, per-axis variances $0.35^2=0.1225$ and weights $((1-w)/2,(1-w)/2,w)$.
Every M-step keeps the means fixed and updates only the component weights and per-axis variances.

For point $z_i$, the E-step computes probabilities using the current weights $\pi_k$, fixed means $\mu_k$ and per-axis variances $v_k$ in two dimensions.

$$
r_{ik} = \frac{(\pi_k/v_k)\exp(-\lVert z_i-\mu_k\rVert^2/(2v_k))}
{\sum_j (\pi_j/v_j)\exp(-\lVert z_i-\mu_j\rVert^2/(2v_j))}.
$$

The M-step uses $N_k=\sum_i r_{ik}$ to update each component.

$$
\pi_k = N_k/N,\qquad
v_k = \frac{\sum_i r_{ik}\lVert z_i-\mu_k\rVert^2}{2N_k}.
$$

We floor each variance at $10^{-8}$ times the batch's mean axis variance and stop when the mean log likelihood changes by less than $10^{-7}$.
Each point gets one categorical draw from its final responsibilities. The plot colors, region counts and sample variances use those draws.
EM parameters use the full probabilities. A fitted component is an estimate from the denoised sample and may differ from a generating component.

## Sampling setup

The [starter generator](../../src/starter/generate_data.py) draws from the mixture with variance $0.35^2+16$ per axis.
The [starter sampler](../../src/starter/starter.py) uses the exact score and explicit Euler steps from added variance 16 to 0.
All 22 runs within a layout share the same 10,000 noisy inputs. The ten runs in the layout tables also share one independent uniform draw per point for sampling posterior labels.
The variance comparison reuses those ten EM fits and fits the other six schedules at both step counts using the same fixed means.

The [factor sweep](FACTOR_SWEEP.md) defines the schedules. Uniform spaces steps equally in variance, quadratic spaces them equally in noise standard deviation, and two-piece splits the steps equally between noise levels 4 to 1 and 1 to 0.
Shared uses one learned grid per step count across all layouts. Network predicts the grid from the layout. Per-layout fits one grid for each layout and step count.
All three learned methods trained against a smoothed nearest-mean region objective. The labels here come from the fitted EM posterior.

We reused the saved networks and the [shared and per-layout grids](../../results/learned_schedule/schedules.json) from the factor sweep.

<a name="layouts"></a>

## Layouts

Select a rare weight in the row for the desired separation. Crosses mark the fixed ground-truth means. The weight in the heading identifies the original layout.
All scatter plots use the same scale from −10 to 10 on both axes across all layouts, schedules and step counts.
The combined figure colors all 10,000 points by sampled blob (blue left, teal right, orange rare).

| Separation | 0.5% | 2% | 5% | 10% | 20% |
|---:|---:|---:|---:|---:|---:|""")
    for s in SEPARATIONS:
        links = [f"[{w}](#{layout_anchor(s, w)})" for w in WEIGHTS]
        lines.append(f"| {s} | " + " | ".join(links) + " |")
    back_link = "[Back to layout table](#layouts)"
    for s, w in product(SEPARATIONS, WEIGHTS):
        name = layout_name(s, w)
        lines.extend(["", f'<a name="{layout_anchor(s, w)}"></a>', "",
                      f"### Separation {s} and weight {w}", "", back_link, ""])
        for steps in BUDGETS:
            lines.extend([f"**{steps} steps by blob**", "",
                          f"![Separate blobs and nearest-mean boundaries at {steps} steps, s={s}, w={w}]"
                          f"(../../figures/posterior_blobs/{name}_regions_{steps}.png)", ""])
        lines.extend(["**All blobs together**", "",
                      f"![Posterior draws for s={s}, w={w}](../../figures/posterior_blobs/{name}.png)", "",
                      "**EM estimates** · Weight and per-axis variance at the fixed means.", "",
                      "| Steps | Schedule | Left | Right | Rare |", "|---:|:---|:---|:---|:---|"])
        for steps, method in product(BUDGETS, METHODS):
            groups = [fitted[s, w, steps, method, blob] for blob in BLOBS]
            values = " | ".join(f"{r['weight']:.3%} · {r['variance']:.4f}" for r in groups)
            lines.append(f"| {steps} | {display_name(method)} | {values} |")
        lines.extend(["", "**Sampled labels** · Count and average of the x and y sample variances "
                      "with denominator $n-1$.", "",
                      "| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |",
                      "|---:|:---|---:|---:|---:|---:|---:|---:|"])
        for steps, method in product(BUDGETS, METHODS):
            groups = [index[s, w, steps, method, blob] for blob in BLOBS]
            values = " | ".join(
                f"{r['count']:,} | {r['mean_variance']:.4f}"
                if r["count"] > 1 else f"{r['count']} | Undefined (n < 2)"
                for r in groups)
            lines.append(f"| {steps} | {display_name(method)} | {values} |")
        lines.extend(["", f"{back_link} · [Sample arrays](../../results/posterior_blobs/samples/{name}.npz)"])

    lines.append("""
## Reproduction

From the repository root, with NumPy, SciPy, PyTorch and Matplotlib installed, run

    PYTHONPATH=src python3 -m experiments.posterior_blobs_experiment

Add `--reuse-samples` to keep the saved denoised coordinates and uniform draws, refit EM, replace labels and regenerate the plots and tables.

The [experiment script](../../src/experiments/posterior_blobs_experiment.py) uses seed 940 with separate streams for noisy inputs and posterior draws per layout.
Each [NPZ archive](../../results/posterior_blobs/samples/) contains the original generation parameters, `terminal` inputs, `label_uniforms`, and ten outputs.
For example, `two_piece_32` is the array of 10,000 denoised coordinate pairs, `two_piece_32_grid` gives its noise variances and `two_piece_32_labels` gives its sampled labels (0 left, 1 right, 2 rare).
The fixed centers are stored in `two_piece_32_em_means`. The estimates are stored in `two_piece_32_em_variances` and `two_piece_32_em_weights`.
Use `models.blob_em.posterior(points, means, variances, weights)` with those arrays to recover the probabilities.
""")
    REPORT.write_text("\n".join(lines))


def write_csv(filename, index):
    with (RESULTS / filename).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=next(iter(index.values())).keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(index.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reuse-samples", action="store_true", help="Refit EM and resample labels from existing denoised points")
    args = parser.parse_args()
    (RESULTS / "samples").mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    schedules = None if args.reuse_samples else load_schedules()
    index = {}
    region_index = {}
    fitted = {}
    for s, w in product(SEPARATIONS, WEIGHTS):
        if args.reuse_samples:
            with np.load(RESULTS / "samples" / f"{layout_name(s, w)}.npz") as data:
                arrays = dict(data)
        else:
            arrays = generate(schedules, s, w)
        fit_and_label(arrays)
        np.savez_compressed(RESULTS / "samples" / layout_name(s, w), **arrays)
        for row in fitted_parameters(arrays, s, w):
            fitted[s, w, row["steps"], row["schedule"], row["blob"]] = row
        for row in region_statistics(arrays, s, w):
            region_index[s, w, row["steps"], row["schedule"], row["blob"]] = row
        for row in statistics(arrays, s, w):
            index[s, w, row["steps"], row["schedule"], row["blob"]] = row
        for steps in BUDGETS:
            plot_separate(arrays, region_index, s, w, steps)
        plot_layout(arrays, s, w)
        if (s, w) == (2.0, 0.02):
            plot_report_layout(arrays, s, w)
        print(f"Completed {layout_name(s, w)}", flush=True)
    write_csv("em_parameters.csv", fitted)
    write_csv("variances.csv", index)
    write_csv("regions.csv", region_index)
    comparison = variance_comparison()
    write_csv("variance_comparison.csv", comparison)
    for blob in BLOBS:
        plot_overview(comparison, blob)
        plot_overview(fitted, blob, "weight")
    plot_common_variances(comparison)
    write_report(index, region_index, fitted, comparison)


if __name__ == "__main__":
    main()
