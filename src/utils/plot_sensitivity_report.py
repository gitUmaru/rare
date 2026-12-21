"""Plot the exact-score cost comparison on the development cases.

Run from the repository root: python -m src.utils.plot_sensitivity_report
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "results" / "sensitivity_twopiece"
OUTPUT = ROOT / "figures" / "sensitivity_report"


def main():
    sweep = json.loads((INPUT / "plain_budgets_development.json").read_text())
    gate_results = json.loads((INPUT / "summary_development.json").read_text())
    means = sweep["mean_disagreements"]
    n_cases = gate_results["n_cases"]
    if len(sweep["cases"]) != n_cases or means["8"] != gate_results["totals"]["disagree"] / n_cases:
        raise ValueError("plain and gated results must use the same eight-step baseline")
    budgets = sorted(map(int, means))
    gate = gate_results["strategies"]["gate_0.25"]
    matched = gate_results["strategies"]["matched_0.25"]

    fig, ax = plt.subplots(figsize=(6.5, 2.75), constrained_layout=True)
    ax.plot(budgets, [means[str(n)] for n in budgets], marker="o", markersize=4.5,
            color="#3F82EF", label="Plain runs at fixed budgets")
    ax.scatter(gate["evals"], gate["disagree"], marker="s", color="#F04B42",
               label="Sensitivity gate", zorder=3)
    ax.scatter(matched["evals"], matched["disagree"], marker="D", color="#23A965",
               label="Plain run at gate budget", zorder=3)
    ax.set_title("Disagreements versus sampling cost", loc="center")
    ax.set_xscale("log", base=2)
    ax.set_xticks(budgets, [str(n) for n in budgets])
    ax.set(xlabel="Score evaluations per start (log scale)",
           ylabel="Disagreements per case", ylim=(0, None))
    ax.legend()

    # Keep figure text selectable in the PDF without changing its appearance.
    with matplotlib.rc_context({"pdf.fonttype": 42}):
        fig.savefig(OUTPUT.with_suffix(".pdf"))
    fig.savefig(OUTPUT.with_suffix(".png"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
