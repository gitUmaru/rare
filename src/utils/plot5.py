"""Figures for the five-component generalization note.

Produces two PNGs in figures/:
  * five_gaussian_datasets.png  - the four geometries, points colored common vs rare,
    with the rare Voronoi region shaded and the five means marked.
  * five_gaussian_error_vs_steps.png - signed rare-rate error against step count, one
    line per (separation, schedule), showing steps fix the error and two_piece wins.

Run with the numpy/matplotlib env (Python 3.7 here):
    PYTHONPATH=src python -m utils.plot5
"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent.parent
RARE_INDEX = 4
FIG = ROOT / "figures"


def nearest_rare(points, means):
    d2 = ((points[:, None, :] - means[None, :, :]) ** 2).sum(2)
    return d2.argmin(1) == RARE_INDEX


def datasets_figure():
    cases = [("0.02", "0.8"), ("0.08", "0.8"), ("0.02", "2.0"), ("0.08", "2.0")]
    fig, axes = plt.subplots(1, 4, figsize=(16, 4.2))
    for ax, (r, s) in zip(axes, cases):
        d = np.load(ROOT / "data5" / "development" / f"dev5_r{r}_s{s}_seed940.npz")
        means, ref = d["means"], d["reference"]
        rare = nearest_rare(ref, means)
        true_rate = rare.mean() * 100
        # Shade the rare Voronoi region on a grid.
        lim = float(np.abs(means).max()) + 1.3
        gx, gy = np.meshgrid(np.linspace(-lim, lim, 300), np.linspace(-lim, lim, 300))
        grid = np.stack([gx.ravel(), gy.ravel()], 1)
        region = nearest_rare(grid, means).reshape(gx.shape)
        ax.contourf(gx, gy, region, levels=[0.5, 1.5], colors=["#ffd6d6"], alpha=0.7)
        sub = ref[:6000]
        subr = nearest_rare(sub, means)
        ax.scatter(sub[~subr, 0], sub[~subr, 1], s=2, c="#4477aa", alpha=0.25, linewidths=0, label="common")
        ax.scatter(sub[subr, 0], sub[subr, 1], s=2, c="#cc3311", alpha=0.35, linewidths=0, label="rare region")
        ax.scatter(means[:4, 0], means[:4, 1], c="k", marker="*", s=120, zorder=5)
        ax.scatter(means[4, 0], means[4, 1], c="#cc3311", marker="*", s=200, edgecolors="k", zorder=6)
        ax.set_title(f"rare weight {float(r)*100:.0f}%, sep {s}\ntrue rare region = {true_rate:.1f}%", fontsize=10)
        ax.set_aspect("equal"); ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("Five-component data: four common blobs (blue) + one rare blob (red, starred). "
                 "Rare region shaded.", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(FIG / "five_gaussian_datasets.png", dpi=110)
    plt.close(fig)
    print("wrote figures/five_gaussian_datasets.png")


def error_figure():
    summary = json.loads((ROOT / "results" / "sweep5" / "summary.json").read_text())
    steps = sorted({r["steps"] for r in summary})
    fig, ax = plt.subplots(figsize=(7, 5))
    styles = {("0.8", "uniform"): ("#4477aa", "--", "sep 0.8 (crowded), uniform"),
              ("0.8", "two_piece"): ("#4477aa", "-", "sep 0.8 (crowded), two_piece"),
              ("2.0", "uniform"): ("#cc3311", "--", "sep 2.0 (isolated), uniform"),
              ("2.0", "two_piece"): ("#cc3311", "-", "sep 2.0 (isolated), two_piece")}
    for (sep, sch), (color, ls, label) in styles.items():
        ys = [next(r["signed_error_pct"] for r in summary
                   if abs(r["separation"] - float(sep)) < 1e-9 and r["schedule"] == sch and r["steps"] == st)
              for st in steps]
        ax.plot(steps, ys, ls, color=color, marker="o", label=label)
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xscale("log", base=2); ax.set_xticks(steps); ax.set_xticklabels(steps)
    ax.set_xlabel("sampling steps (score evaluations)")
    ax.set_ylabel("signed rare-region error (pp)")
    ax.set_title("Five-component data: more steps fix the error; two_piece wins at equal cost")
    ax.legend(fontsize=9); ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG / "five_gaussian_error_vs_steps.png", dpi=110)
    plt.close(fig)
    print("wrote figures/five_gaussian_error_vs_steps.png")


if __name__ == "__main__":
    datasets_figure()
    error_figure()
