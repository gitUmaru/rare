"""Measure how fixed-center EM variances vary across layouts for 100 four-step grids."""

import argparse
import csv
import shutil
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from multiprocessing import get_context

import numpy as np

from models import ROOT
from models.blob_em import fit_blobs
from models.learned_schedule import SIGMA, TERMINAL_VARIANCE
from starter.starter import sample
from .posterior_blobs_experiment import BLOBS, N, WEIGHTS, layout_name
from .posterior_blobs_experiment import RESULTS as POSTERIOR_RESULTS

SEED = 940
N_GRIDS = 100
SEPARATIONS = (0.4, 1.0, 2.0, 3.0, 4.0, 5.0)
LAYOUTS = tuple(product(SEPARATIONS, WEIGHTS))
RESULTS = ROOT / "results" / "schedule_variance"
FIGURES = ROOT / "figures" / "schedule_variance"
REPORT_FIGURES = ROOT / "report" / "Figures"
REPORT = ROOT / "docs" / "0_foundations" / "SCHEDULE_VARIANCE.md"


def sample_grids():
    """Uniform random interior knots in noise standard deviation, then square."""
    rng = np.random.default_rng(SEED)
    sigma_max = np.sqrt(TERMINAL_VARIANCE)
    knots = np.sort(rng.uniform(0, sigma_max, size=(N_GRIDS, 3)), axis=1)[:, ::-1]
    grids = np.column_stack((np.full(N_GRIDS, TERMINAL_VARIANCE), knots ** 2, np.zeros(N_GRIDS)))
    if not (np.all(np.diff(grids, axis=1) < 0) and len(np.unique(grids, axis=0)) == N_GRIDS):
        raise ValueError("Expected distinct, strictly decreasing four-step grids")
    return grids


def evaluate_layout(job):
    s, w, grids = job
    path = POSTERIOR_RESULTS / "samples" / f"{layout_name(s, w)}.npz"
    with np.load(path) as data:
        terminal, means, weights = data["terminal"], data["means"], data["weights"]
        base = float(data["base_variance"])
        if (terminal.shape != (N, 2) or base != SIGMA ** 2
                or float(data["terminal_variance"]) != TERMINAL_VARIANCE):
            raise ValueError(f"Inconsistent inputs in {path}")
    rows = []
    for number, grid in enumerate(grids, start=1):
        points = sample(terminal, grid, means, weights, base)
        fit = fit_blobs(points, means, np.full(3, base), weights)
        if not (np.array_equal(fit.means, means) and np.isclose(fit.weights.sum(), 1)
                and np.isfinite(fit.variances).all() and np.all(fit.variances > 0)):
            raise ValueError(f"Invalid fit for schedule {number}, separation {s}, weight {w}")
        row = dict(schedule=f"S{number:03d}", separation=s, rare_weight=w, iterations=fit.iterations,
                   mean_log_likelihood=fit.log_likelihood)
        for i, blob in enumerate(BLOBS):
            row[f"{blob}_variance"] = fit.variances[i]
            row[f"{blob}_em_weight"] = fit.weights[i]
        rows.append(row)
    print(f"Finished {len(grids)} schedules for s={s}, w={w}", flush=True)
    return rows


def write_csv(name, rows):
    with (RESULTS / name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run_fits(grids, workers):
    RESULTS.mkdir(parents=True, exist_ok=True)
    jobs = [(s, w, grids) for s, w in LAYOUTS]
    with ProcessPoolExecutor(max_workers=workers, mp_context=get_context("spawn")) as pool:
        rows = [r for batch in pool.map(evaluate_layout, jobs) for r in batch]
    rows.sort(key=lambda r: (r["schedule"], r["separation"], r["rare_weight"]))
    write_csv("fits.csv", rows)


def read_variances(grids):
    """Index by the actual input layout so the table order never affects a heatmap."""
    with (RESULTS / "fits.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    index = {(r["schedule"], float(r["separation"]), float(r["rare_weight"])): r for r in rows}
    if len(rows) != len(grids) * len(LAYOUTS) or len(index) != len(rows):
        raise ValueError("Incomplete sweep or repeated layout")
    return {
        name: np.array([[float(index[name, s, w][f"{b}_variance"]) for b in BLOBS]
                        for s, w in LAYOUTS]).reshape(len(SEPARATIONS), len(WEIGHTS), len(BLOBS))
        for name in (f"S{i:03d}" for i in range(1, len(grids) + 1))
    }


def summarize(grids, values):
    rows = []
    for (name, cube), grid in zip(values.items(), grids, strict=True):
        row = dict(schedule=name, layouts=len(LAYOUTS))
        row.update({f"sigma_{j}": np.sqrt(v) for j, v in enumerate(grid)})
        row.update({f"v_{j}": v for j, v in enumerate(grid)})
        per_layout = cube.reshape(len(LAYOUTS), len(BLOBS))
        for i, blob in enumerate(BLOBS):
            x = per_layout[:, i]
            row[f"{blob}_mean_em_variance"] = x.mean()
            row[f"{blob}_sample_var_of_variance"] = x.var(ddof=1)
            row[f"{blob}_population_var_of_variance"] = x.var(ddof=0)
        row["mean_within_blob_var_of_variance"] = per_layout.var(axis=0, ddof=1).mean()
        row["pooled_sample_var_of_variance"] = per_layout.var(ddof=1)
        rows.append(row)
    return rows


def plot_schedule(row, cube):
    from matplotlib import pyplot as plt
    from matplotlib.colors import Normalize

    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.65))
    fig.subplots_adjust(left=.063, right=.985, bottom=.18, top=.70, wspace=.225)
    ink = "#19324a"
    grid = "  →  ".join(f"{row[f'sigma_{j}']:.4g}" for j in range(5))
    fig.text(.022, .91, f"{row['schedule']}    /    EM variance", weight="bold", color=ink, size=17)
    fig.text(.98, .91, f"Noise σ      {grid}", color=ink, ha="right", size=14)
    for i, (ax, blob) in enumerate(zip(axes, BLOBS)):
        x = cube[:, :, i]
        norm = Normalize(x.min(), x.max())
        ax.imshow(x, norm=norm, cmap="YlGnBu", aspect="auto")
        for (j, k), v in np.ndenumerate(x):
            ax.text(k, j, f"{v:.3f}", ha="center", va="center", fontsize=11,
                    color="white" if norm(v) > .58 else ink)
        ax.set_title(f"{blob.capitalize()} blob", color=ink, weight="bold", fontsize=14, pad=26)
        ax.text(.5, 1.05, f"Mean {x.mean():.4f}     Var of variance {x.var(ddof=1):.6f}",
                transform=ax.transAxes, ha="center", fontsize=10.5, color=ink)
        ax.set_xticks(range(len(WEIGHTS)), [f"{100*w:g}%" for w in WEIGHTS])
        ax.set_yticks(range(len(SEPARATIONS)), SEPARATIONS)
        ax.tick_params(length=0, colors=ink, labelsize=11, pad=5)
        ax.spines[:].set_visible(False)
    axes[0].set_ylabel("Separation", fontsize=12, color=ink)
    fig.text(.52, .04, "Initial rare weight     /     Darker cells show higher variance within each panel",
             ha="center", color=ink, size=11)
    fig.savefig(FIGURES / f"{row['schedule']}.png", dpi=130)
    plt.close(fig)


def write_report(rows, values):
    metric = "mean_within_blob_var_of_variance"
    ordered = sorted(rows, key=lambda row: row[metric])
    stats = np.array([[row[f"{b}_sample_var_of_variance"] for b in BLOBS] for row in rows])
    rare_larger = (stats[:, 2] > stats[:, :2].max(axis=1)).sum()
    best = ordered[0]
    lines = [r"""# How much does EM variance change across layouts?

We sampled **100 four-step schedules**. Each schedule stayed fixed across all 30 combinations of separation and initial rare weight. Each fit used 10,000 denoised points with the three means fixed at their ground-truth locations.

[All schedules](#all-schedules) · [Layout heatmaps](#layout-heatmaps) · [Summary CSV](../../results/schedule_variance/summary.csv) · [All 3,000 fits](../../results/schedule_variance/fits.csv) · [Method](#method)

## Results
"""]
    lines.append(f"The rare blob's EM variance varied more across layouts than either common blob's "
                 f"variance for **{rare_larger} of {len(rows)} schedules**. "
                 f"**[{best['schedule']}](#{best['schedule'].lower()})** had the smallest average of "
                 f"the three across-layout variances ({best[metric]:.6f}).")
    lines.extend(["", "| Blob | Lowest | Schedule | Median | Highest | Schedule |",
                  "|:---|---:|:---|---:|---:|:---|"])
    for b, x in zip(BLOBS, stats.T):
        lo, hi = rows[x.argmin()]["schedule"], rows[x.argmax()]["schedule"]
        lines.append(f"| {b.capitalize()} | {x.min():.6f} | [{lo}](#{lo.lower()}) | {np.median(x):.6f} "
                     f"| {x.max():.6f} | [{hi}](#{hi.lower()}) |")

    for i in (stats[:, 2].argmin(), stats[:, 2].argmax()):
        name = rows[i]["schedule"]
        rare = values[name][:, :, 2]
        j, k = np.unravel_index(rare.argmax(), rare.shape)
        lines.append(f"\nFor [{name}](#{name.lower()}), the rare blob's fitted variance ranged from "
                     f"{rare.min():.3f} to {rare.max():.3f}. The maximum occurred at separation "
                     f"{SEPARATIONS[j]} and initial rare weight {WEIGHTS[k]:g}.")
    lines.extend(["", f"Low variation means consistent spread across layouts. For example, the mean rare "
                  f"variance for {best['schedule']} was {best['rare_mean_em_variance']:.4f}, "
                  f"compared with the clean target of {SIGMA ** 2:.4f}."])
    lines.append(r"""
## Method

- For each schedule, draw three independent noise standard deviations uniformly on $(0,4)$ with NumPy seed 940. Sort them in descending order between 4 and 0. Square these five levels to obtain the variance grid from 16 to 0.
- Cross the six separations 0.4, 1, 2, 3, 4, 5 with the five initial rare weights 0.005, 0.02, 0.05, 0.1, 0.2. Reuse the [posterior experiment's noisy starts](../../results/posterior_blobs/samples/) for every schedule within each layout.
- Run four [explicit Euler steps](../../src/starter/starter.py) with the exact score. Fit [EM](../../src/models/blob_em.py) separately to each output, keeping means fixed at $(-s,0)$, $(s,0)$ and $(0,s)$. Initialize weights at $((1-w)/2,(1-w)/2,w)$ and per-axis variances at 0.1225. Update only the weights and one variance per blob. Use the EM estimates directly, before sampling labels.

For schedule $g$ and blob $b$, let $v_{g,b,i}$ denote its fitted variance in layout $i$. The main table reports the **sample variance of those 30 fitted variances**, giving each layout equal weight.

$$
V_{g,b}=\frac{1}{29}\sum_{i=1}^{30}(v_{g,b,i}-\bar v_{g,b})^2,
\qquad \bar v_{g,b}=\frac{1}{30}\sum_{i=1}^{30} v_{g,b,i}.
$$

The heatmap cells have squared coordinate units. The table entries have fourth-power units. Each layout uses one batch, so the measured variation includes finite-sample noise as well as layout effects. Small fitted weights can leave few effective observations for estimating the rare variance.

The summary CSV includes the full grids, per-blob means, sample variances and population variances (denominator 30). It also gives the pooled sample variance across all 90 estimates, which includes differences between blobs. The fits CSV records the initial rare weight in `rare_weight` and the fitted weight in `rare_em_weight`.

## All schedules

The schedules are ordered by the average of the left, right and rare columns, from least to most variable. Select a schedule to see the 30 fitted variances for each blob. The three interior noise levels are shown in descending order, with endpoints 4 and 0 omitted.

| ID | σ₁ | σ₂ | σ₃ | Left | Right | Rare | Average |
|:---|---:|---:|---:|---:|---:|---:|---:|""")
    for row in ordered:
        name = row["schedule"]
        levels = " | ".join(f"{row[f'sigma_{j}']:.4f}" for j in range(1, 4))
        variances = " | ".join(f"{row[f'{b}_sample_var_of_variance']:.6f}" for b in BLOBS)
        lines.append(f"| [{name}](#{name.lower()}) | {levels} | {variances} | {row[metric]:.6f} |")
    lines.append("""
## Layout heatmaps

Every cell is the fitted EM variance for one layout. The mean and variance of the 30 cells appear above each panel. Each panel uses its own color range to reveal small changes. Compare numbers across panels.""")
    for row in ordered:
        name = row["schedule"]
        lines.extend(["", f'<a name="{name.lower()}"></a>', "", f"### {name}", "",
                      "[Back to all schedules](#all-schedules)", "",
                      f"![{name} fitted variances by separation and weight for the three blobs]"
                      f"(../../figures/schedule_variance/{name}.png)"])
    lines.append("""
## Reproduction

From the repository root, run the [experiment](../../src/experiments/schedule_variance_experiment.py) with

    PYTHONPATH=src python3 -m experiments.schedule_variance_experiment

Pass `--reuse` to rebuild the summary, figures and report from the saved fits.
""")
    REPORT.write_text("\n".join(lines))
    REPORT_FIGURES.mkdir(parents=True, exist_ok=True)
    for row in ordered[:5]:
        shutil.copy(FIGURES / f"{row['schedule']}.png", REPORT_FIGURES)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--reuse", action="store_true", help="Rebuild the report from the existing fits")
    args = parser.parse_args()
    grids = sample_grids()
    if not args.reuse:
        run_fits(grids, args.workers)
    values = read_variances(grids)
    rows = summarize(grids, values)
    write_csv("summary.csv", rows)
    FIGURES.mkdir(exist_ok=True, parents=True)
    for row in rows:
        plot_schedule(row, values[row["schedule"]])
    write_report(rows, values)


if __name__ == "__main__":
    main()
