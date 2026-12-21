"""Plot signed rare-rate error for the report from the archived factor sweep.

Run from the repository root: python -m src.utils.plot_factor_report
"""

import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parents[2]
RECORDS = ROOT / "results" / "factor_sweep" / "records.json"
FIGURES = ROOT / "figures"

HAND_SCHEDULES = (
    ("uniform", "Uniform"),
    ("quadratic", "Quadratic"),
    ("power_1.5", r"Power ($\rho=1.5$)"),
    ("power_2", r"Power ($\rho=2$)"),
    ("power_4", r"Power ($\rho=4$)"),
    ("edm_7", r"EDM ($\rho=7$)"),
    ("geometric", "Geometric"),
    ("two_piece", "Two-piece"),
)
WEIGHT_STYLES = (("C0", "o"), ("C1", "s"), ("C2", "^"),
                 ("C3", "D"), ("C4", "v"), ("C9", "P"))


def plot_panel(ax, curves, schedule, steps, title):
    ax.axhline(0, color="0.5", lw=0.7, ls="--", zorder=0)
    for i, (weight, points) in enumerate(sorted(curves[schedule, steps].items())):
        color, marker = WEIGHT_STYLES[i]
        separation, error = zip(*sorted(points))
        ax.plot(separation, error, color=color, marker=marker, lw=1.25, ms=3,
                label=f"{weight:g}")
    ax.set_title(title, fontsize=10)
    ax.set_xticks([1, 2, 3, 4])
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
    ax.tick_params(labelsize=8)


def main():
    curves = defaultdict(lambda: defaultdict(list))
    for row in json.loads(RECORDS.read_text(encoding="utf-8")):
        error_pp = 100 * (row["hits"] / row["n"] - row["p"])
        curves[row["schedule"], row["steps"]][row["weight"]].append(
            (row["separation"], error_pp)
        )

    with matplotlib.rc_context({"pdf.fonttype": 42}):
        fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.15), sharex=True, sharey=True)
        for ax, steps in zip(axes, (4, 8, 32)):
            plot_panel(ax, curves, "quadratic", steps, f"{steps} steps")
        fig.subplots_adjust(left=0.09, right=0.985, top=0.87, bottom=0.36, wspace=0.11)
        fig.supxlabel("Separation", x=0.5375, y=0.185, fontsize=10)
        fig.supylabel("Signed rare-rate error (pp)", x=0.015, y=0.585, fontsize=9)
        fig.legend(*axes[0].get_legend_handles_labels(), title="Rare weight",
                   loc="lower center", ncol=6, fontsize=8, title_fontsize=8, frameon=False)
        fig.savefig(FIGURES / "rare_signed_error_quadratic.pdf")
        plt.close(fig)

        fig, axes = plt.subplots(3, 3, figsize=(6.5, 5.0), sharex=True, sharey=True)
        for ax, (schedule, title) in zip(axes.flat, HAND_SCHEDULES):
            plot_panel(ax, curves, schedule, 8, title)
        axes[1, 2].tick_params(labelbottom=True)
        legend_ax = axes[2, 2]
        legend_ax.set_axis_off()
        legend_ax.legend(*axes[0, 0].get_legend_handles_labels(), title="Rare weight",
                         loc="center", ncol=2, fontsize=9, title_fontsize=9, frameon=False)
        fig.subplots_adjust(left=0.09, right=0.985, top=0.955, bottom=0.10,
                            wspace=0.11, hspace=0.32)
        fig.supxlabel("Separation", x=0.5375, y=0.02, fontsize=10)
        fig.supylabel("Signed rare-rate error (pp)", x=0.015, fontsize=10)
        fig.savefig(FIGURES / "factor-sweep-signed-error-hand-designed.pdf")
        plt.close(fig)


if __name__ == "__main__":
    main()
