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
from scipy.special import softmax

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.lines import Line2D

from models import ROOT
from models.learned_schedule import SIGMA, TERMINAL_VARIANCE, build_mixture, fit_layout
from starter.generate_data import draw
from starter.starter import sample
from .learned_schedule_experiment import LearnedScheduleExperiment

SEPARATIONS = (0.4, 1.0, 2.0, 3.0, 4.0, 5.0)
WEIGHTS = (0.005, 0.02, 0.05, 0.1, 0.2)
BUDGETS = (4, 32)
METHODS = ("uniform", "quadratic", "two_piece", "network", "per_layout")
BLOBS = ("left", "right", "rare")
COLORS = ("#2862b8", "#008573", "#ee491c")
INK = "#172d44"
N = 10_000
SEED = 940
RESULTS = ROOT / "results" / "posterior_blobs"
FIGURES = ROOT / "figures" / "posterior_blobs"
REPORT = ROOT / "docs" / "POSTERIOR_BLOBS.md"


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


def posterior(points, means, weights):
    """Component probabilities under the clean mixture, at noise variance zero."""
    distance2 = ((points[:, None, :] - means) ** 2).sum(axis=2)
    return softmax(np.log(weights) - distance2 / (2 * SIGMA ** 2), axis=1)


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
        probabilities = posterior(points, means, weights)
        if not np.allclose(probabilities.sum(axis=1), 1):
            raise ValueError(f"Invalid posterior for {method}, {steps}, {s}, {w}")
        cdf = probabilities.cumsum(axis=1)[:, :-1]
        labels = (u[:, None] >= cdf).sum(axis=1).astype(np.uint8)
        key = f"{method}_{steps}"
        arrays[key] = points
        arrays[key + "_grid"] = grid
        arrays[key + "_labels"] = labels
    np.savez_compressed(RESULTS / "samples" / layout_name(s, w), **arrays)
    return arrays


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
    return method.replace("_", "-").capitalize()


def nearest_regions(arrays):
    """Use the starter's nearest-mean convention, independent of posterior draws."""
    means = arrays["means"]
    regions = {}
    for steps, method in product(BUDGETS, METHODS):
        key = f"{method}_{steps}"
        distances = ((arrays[key][:, None, :] - means) ** 2).sum(axis=2)
        regions[key] = distances.argmin(axis=1)
    return regions


def region_statistics(arrays, regions, s, w):
    for steps, method in product(BUDGETS, METHODS):
        key = f"{method}_{steps}"
        labels = arrays[key + "_labels"]
        for i, blob in enumerate(BLOBS):
            counts = np.bincount(regions[key][labels == i], minlength=len(BLOBS))
            n = counts.sum()
            outside = n - counts[i]
            yield dict(separation=s, rare_weight=w, steps=steps, schedule=method, blob=blob,
                       count=n, left_region=counts[0], right_region=counts[1], rare_region=counts[2],
                       outside_count=outside, outside_fraction=outside / n if n else np.nan)


def layout_limits(arrays, budgets=BUDGETS):
    # Give all panels the same scale and include even the widest sampler's tails.
    points = np.concatenate([arrays[f"{m}_{b}"] for b, m in product(budgets, METHODS)])
    xmax = np.abs(points[:, 0]).max()
    ymin, ymax = points[:, 1].min(), points[:, 1].max()
    span = max(2 * xmax, ymax - ymin) * 1.055
    center = (ymin + ymax) / 2
    return (-span / 2, span / 2), (center - span / 2, center + span / 2)


def draw_regions(ax, limits, means):
    xlim, ylim = limits
    ax.set(xlim=xlim, ylim=ylim, aspect="equal", axisbelow=True)
    # The three means have equal norm. Only these rays of the bisectors
    # separate nearest-mean regions. The upper wedge belongs to the rare mean.
    for color, width in [("white", 2.5), (INK, 1.15)]:
        ax.plot([xlim[0], 0, xlim[1]], [-xlim[0], 0, xlim[1]], color=color, lw=width, zorder=2)
        ax.plot([0, 0], [ylim[0], 0], color=color, lw=width, zorder=2)
    for color, width in [("white", 2.8), (INK, 1.35)]:
        ax.plot(*means.T, "+", color=color, ms=6.5, mew=width, zorder=3)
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
    limits = layout_limits(arrays, (steps,))
    fig, axes = plt.subplots(3, 5, figsize=(15, 11.7), sharex=True, sharey=True)
    fig.subplots_adjust(left=.069, right=.99, top=.90, bottom=.092, wspace=.09, hspace=.32)
    fig.text(.025, .954, f"{steps} steps    /    Separation {s:.1f}    /    Rare weight {w:.1%}",
             fontsize=17, color=INK, weight="bold")
    handles = [Line2D([], [], color=INK, lw=1.4),
               Line2D([], [], marker="+", color=INK, ls="", ms=10, mew=1.8)]
    fig.legend(handles, ["Region boundary", "True means"], ncol=2,
               loc="upper right", bbox_to_anchor=(.99, .988), frameon=False, fontsize=12,
               labelcolor=INK, handlelength=1.25, handletextpad=.45, columnspacing=1.5)
    for col, method in enumerate(METHODS):
        key = f"{method}_{steps}"
        xy, labels = arrays[key], arrays[key + "_labels"]
        axes[0, col].set_title(display_name(method), fontsize=14, weight="bold", color=INK, pad=10)
        for i, (blob, color) in enumerate(zip(BLOBS, COLORS)):
            ax = axes[i, col]
            scatter_blob(ax, xy, labels, i)
            draw_regions(ax, limits, arrays["means"])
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
    fig.savefig(FIGURES / f"{layout_name(s, w)}_regions_{steps}.png", dpi=145)
    plt.close(fig)


def plot_layout(arrays, s, w):
    limits = layout_limits(arrays)
    fig, axes = plt.subplots(2, 5, figsize=(15, 7), sharex=True, sharey=True)
    fig.subplots_adjust(left=.066, right=.99, top=.835, bottom=.075, wspace=.085, hspace=.1)
    fig.text(.03, .94, f"Separation {s:.1f}    /    Rare weight {w:.1%}",
             fontsize=17, color=INK, weight="bold")
    for row, steps in enumerate(BUDGETS):
        for col, method in enumerate(METHODS):
            ax = axes[row, col]
            key = f"{method}_{steps}"
            xy, labels = arrays[key], arrays[key + "_labels"]
            for i in range(len(BLOBS)):
                scatter_blob(ax, xy, labels, i)
            draw_regions(ax, limits, arrays["means"])
            if row == 0:
                ax.set_title(display_name(method), fontsize=14, weight="bold", color=INK, pad=10)
            if col == 0:
                ax.set_ylabel(f"{steps} steps", fontsize=14, weight="bold", color=INK, labelpad=8)
    handles = [Line2D([], [], marker="o", color=c, ls="", ms=8) for c in COLORS]
    handles.append(Line2D([], [], marker="+", color=INK, ls="", ms=10, mew=1.8))
    fig.legend(handles, ["Left", "Right", "Rare", "True means"], ncol=4, loc="upper right",
               frameon=False, bbox_to_anchor=(.99, .995), fontsize=13, handletextpad=.25,
               labelcolor=INK, columnspacing=1.5)
    fig.savefig(FIGURES / f"{layout_name(s, w)}.png", dpi=150)
    plt.close(fig)


def plot_overview(index, blob):
    fig, axes = plt.subplots(2, 5, figsize=(15, 8.5), sharex=True, sharey=True)
    fig.subplots_adjust(left=.075, right=.985, top=.85, bottom=.18, hspace=.24, wspace=.13)
    fig.text(.025, .935, f"{blob.capitalize()} blob variance relative to the clean target",
             color=INK, weight="bold", fontsize=18)
    fig.text(.975, .935, "Rows show separation   /   Columns show rare weight",
             color=INK, ha="right", fontsize=13)
    norm = LogNorm(1, 24)
    for row, steps in enumerate(BUDGETS):
        for col, method in enumerate(METHODS):
            ax = axes[row, col]
            ratios = np.array([[index[s, w, steps, method, blob]["relative_variance"]
                                for w in WEIGHTS] for s in SEPARATIONS])
            im = ax.imshow(ratios, norm=norm, cmap="YlGnBu", aspect="auto")
            for (i, j), ratio in np.ndenumerate(ratios):
                ax.text(j, i, f"{ratio:.2f}", fontsize=10, ha="center", va="center",
                        color="white" if norm(ratio) > .58 else INK)
            ax.set_xticks(range(len(WEIGHTS)), [f"{100*w:g}%" for w in WEIGHTS])
            ax.set_yticks(range(len(SEPARATIONS)), SEPARATIONS)
            ax.tick_params(length=0, labelbottom=True, labelsize=11, colors=INK, pad=5)
            ax.spines[:].set_visible(False)
            if col == 0:
                ax.set_ylabel(f"{steps} steps", fontsize=14, weight="bold", color=INK, labelpad=10)
            if row == 0:
                ax.set_title(display_name(method), fontsize=14, weight="bold", color=INK, pad=10)
    bar = fig.colorbar(im, cax=fig.add_axes([.29, .075, .42, .019]), orientation="horizontal")
    ticks = [1, 2, 4, 8, 16, 24]
    bar.set_ticks(ticks, labels=[f"{x}×" for x in ticks])
    bar.ax.minorticks_off()
    bar.ax.tick_params(colors=INK, labelsize=11, length=0, pad=6)
    bar.outline.set_visible(False)
    fig.savefig(FIGURES / f"{blob}_variance.png", dpi=150)
    plt.close(fig)


def write_report(index, region_index):
    lines = [r"""# Blob membership and spread after denoising

Each of 30 layouts starts with 10,000 noisy points. Five schedules and two step counts give 300 runs.
Each point gets **one sampled Gaussian component label** after denoising. This determines which blob's plot and variance it contributes to.

[Relative variance](#relative-variance-by-blob) · [Browse layouts](#layouts) · [Blob and region counts](../results/posterior_blobs/regions.csv) · [All variances](../results/posterior_blobs/variances.csv) · [Reproduction](#reproduction)

## Where points from each blob land

Each layout has two figures with **one row per posterior-sampled blob** and one column per schedule.
The dark lines separate the starter's nearest-mean regions. The rare region lies above $y=|x|$. Below that V, the ray $x=0, y\leq 0$ separates left and right.
These boundaries depend on geometry alone. The posterior also uses the mixture weights.

Points keep their sampled blob's color in every region. **Outside** gives the percentage of that row's blob closer to another mean. The two counts below it show how many points fall in each of the other regions.
The plots show final positions. Overlap occurs even in clean Gaussian draws, so a point outside its own region does not by itself imply a sampling error or a trajectory crossing.

### Example with overlapping blobs

At [separation 0.4 and weight 0.005](#separation-04-and-weight-0005), the 32-step two-piece sampler gives the following counts.

| Sampled blob | Left region | Right region | Rare region | Outside own region |
|:---|---:|---:|---:|---:|"""]
    example = [region_index[0.4, 0.005, 32, "two_piece", blob] for blob in BLOBS]
    for row in example:
        counts = " | ".join(f"{row[b + '_region']:,}" for b in BLOBS)
        lines.append(f"| {row['blob'].capitalize()} | {counts} | {row['outside_fraction']:.1%} |")
    common = sum(row["rare_region"] for row in example[:2])
    total = common + example[2]["rare_region"]
    lines.append(f"\nOf the {total:,} points in the rare region, **{common:,} ({common / total:.1%})** "
                 f"have a left or right blob label. Only {total - common:,} have a rare blob label.")
    lines.append(r"""

## Results

The clean variance is **0.1225** on each axis of each blob. The table shows the median across 30 layouts, giving each layout equal weight.
For each layout and blob, the reported variance is the average of the two sample variances, $(s_x^2+s_y^2)/2$, around that group's own sample means with denominator $n-1$.
The value in parentheses gives the variance as a multiple of the clean target.

| Steps | Schedule | Left variance | Right variance | Rare variance |
|---:|:---|---:|---:|---:|""")
    medians = {}
    for steps, method in product(BUDGETS, METHODS):
        values = []
        for blob in BLOBS:
            value = np.median([index[s, w, steps, method, blob]["mean_variance"]
                               for s, w in product(SEPARATIONS, WEIGHTS)])
            medians[steps, method, blob] = value
            values.append(f"{value:.4f} ({value / SIGMA ** 2:.2f}×)")
        lines.append(f"| {steps} | {display_name(method)} | " + " | ".join(values) + " |")

    reduced = sum(index[s, w, 32, m, b]["mean_variance"] < index[s, w, 4, m, b]["mean_variance"]
                  for s, w, m, b in product(SEPARATIONS, WEIGHTS, METHODS, BLOBS))
    winners = {min(METHODS, key=lambda m: abs(medians[n, m, b] - SIGMA ** 2))
               for n, b in product(BUDGETS, BLOBS)}
    lines.append(f"\n- **More steps reduced spread in {reduced} of {len(index) // 2} paired comparisons** "
                 "across 30 layouts, five schedules and three blobs.")
    if len(winners) == 1:
        lines[-1] += f" {display_name(winners.pop())} gave the closest median to the clean variance for each blob at both budgets."
    net = index[4.0, 0.005, 32, "network", "rare"]
    two = index[4.0, 0.005, 32, "two_piece", "rare"]
    lines.append(f"""- **Count and spread measure different things.** At [separation 4.0 and weight 0.005](#separation-40-and-weight-0005), the 32-step network schedule assigned {net['count']} points to the rare blob (expected clean count {N * .005:g}). Their variance was {net['mean_variance']:.4f}, or {net['mean_variance'] / SIGMA ** 2:.2f} times the target. Two-piece assigned {two['count']} points with variance {two['mean_variance']:.4f}.""")
    lines.append(r"""- Each layout uses one noisy sample and one set of posterior draws. Estimates for small groups can vary substantially across draws.

## Relative variance by blob

Each heatmap shows all 300 runs on the same logarithmic color scale. Each cell divides the blob's mean axis variance by 0.1225. A value of 1.00× matches the clean variance.
We calculate each common blob's variance separately, including all points assigned to it across the three regions.

### Left common blob

![Left common blob relative variance for all 300 runs](../figures/posterior_blobs/left_variance.png)

### Right common blob

![Right common blob relative variance for all 300 runs](../figures/posterior_blobs/right_variance.png)

### Rare blob

![Rare blob relative variance for all 300 runs](../figures/posterior_blobs/rare_variance.png)

## How a point gets its color

The clean mixture has means $(-s,0)$, $(s,0)$ and $(0,s)$, with weights $\pi=((1-w)/2,(1-w)/2,w)$ and common standard deviation $\sigma=0.35$.
For each denoised point $z=(x,y)$, the clean mixture gives the following posterior for blob $k$.

$$
P(K=k\mid z)=
\frac{\pi_k \exp(-\lVert z-\mu_k\rVert^2/(2\sigma^2))}
{\sum_{j=1}^3\pi_j \exp(-\lVert z-\mu_j\rVert^2/(2\sigma^2))}.
$$

We sample $K$ from these three probabilities. A point can receive any blob label with positive posterior probability.
For example, the origin is equally far from all three means, so its rare posterior is exactly $w$.
The label represents a draw from the clean model's posterior at the output point. The original component of the noisy input remains unknown.

The [starter generator](../src/starter/generate_data.py) draws from the mixture with variance $0.35^2+16$ per axis.
The [starter sampler](../src/starter/starter.py) uses the exact score and explicit Euler steps from added variance 16 to 0.
Within a layout all ten runs share the noisy inputs and one independent uniform draw per point for sampling the label from each run's posterior.

The [factor sweep](FACTOR_SWEEP.md) defines the schedules. Uniform spaces steps equally in variance, quadratic spaces them equally in noise standard deviation, and two-piece splits the steps equally between noise levels 4 to 1 and 1 to 0.
Network predicts the grid from the layout. Per-layout fits one grid for each layout and step count.
Both learned methods trained against a smoothed nearest-mean region objective. The posterior labels here measure component membership.

We reused the saved networks and 40 matching per-layout grids. For separations 3.0 and 5.0 we fitted [20 additional grids](../results/posterior_blobs/extra_schedules.json) on independent draws with the original optimizer and settings (300 iterations of 8,192 points each).
At separation **5.0** the network extrapolates beyond its training range of 0.4 to 4.0.

<a name="layouts"></a>

## Layouts

Select a rare weight in the row for the desired separation. Crosses mark the clean means. Axes match within each figure.
The separate figures use a scale fitted to each step count to reveal overlap. The combined figure uses one scale for both budgets and colors all 10,000 points by sampled blob (blue left, teal right, orange rare).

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
                          f"(../figures/posterior_blobs/{name}_regions_{steps}.png)", ""])
        lines.extend(["**All blobs together**", "",
                      f"![Posterior draws for s={s}, w={w}](../figures/posterior_blobs/{name}.png)", "",
                      "| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |",
                      "|---:|:---|---:|---:|---:|---:|---:|---:|"])
        for steps, method in product(BUDGETS, METHODS):
            groups = [index[s, w, steps, method, blob] for blob in BLOBS]
            values = " | ".join(f"{r['count']:,} | {r['mean_variance']:.4f} ({r['relative_variance']:.2f}×)"
                                for r in groups)
            lines.append(f"| {steps} | {display_name(method)} | {values} |")
        lines.extend(["", f"{back_link} · [Sample arrays](../results/posterior_blobs/samples/{name}.npz)"])

    lines.append("""
## Reproduction

From the repository root, with NumPy, SciPy, PyTorch and Matplotlib installed, run

    PYTHONPATH=src python3 -m experiments.posterior_blobs_experiment

Add `--reuse-samples` to redraw the plots and recompute the tables from the saved coordinates and labels.

The [experiment script](../src/experiments/posterior_blobs_experiment.py) uses seed 940 with separate streams for noisy inputs and posterior draws per layout.
Each [NPZ archive](../results/posterior_blobs/samples/) contains the mixture parameters, `terminal` inputs, `label_uniforms`, and ten outputs.
For example, `two_piece_32` is the array of 10,000 denoised coordinate pairs, `two_piece_32_grid` gives its noise variances and `two_piece_32_labels` gives its sampled labels (0 left, 1 right, 2 rare).
The script's `posterior(points, means, weights)` function returns the three probabilities for each point in that order.
""")
    REPORT.write_text("\n".join(lines))


def write_csv(filename, index):
    with (RESULTS / filename).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=next(iter(index.values())).keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(index.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reuse-samples", action="store_true", help="Read existing NPZ outputs and labels")
    args = parser.parse_args()
    (RESULTS / "samples").mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    schedules = None if args.reuse_samples else load_schedules()
    index = {}
    region_index = {}
    for s, w in product(SEPARATIONS, WEIGHTS):
        if args.reuse_samples:
            with np.load(RESULTS / "samples" / f"{layout_name(s, w)}.npz") as data:
                arrays = dict(data)
        else:
            arrays = generate(schedules, s, w)
        regions = nearest_regions(arrays)
        for row in region_statistics(arrays, regions, s, w):
            region_index[s, w, row["steps"], row["schedule"], row["blob"]] = row
        for row in statistics(arrays, s, w):
            index[s, w, row["steps"], row["schedule"], row["blob"]] = row
        for steps in BUDGETS:
            plot_separate(arrays, region_index, s, w, steps)
        plot_layout(arrays, s, w)
        print(f"Completed {layout_name(s, w)}", flush=True)
    write_csv("variances.csv", index)
    write_csv("regions.csv", region_index)
    for blob in BLOBS:
        plot_overview(index, blob)
    write_report(index, region_index)


if __name__ == "__main__":
    main()
