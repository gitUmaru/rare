"""Plot the two-axis error surface for the sensitivity report.

Signed rare-rate error against step count, one curve per model, two_piece schedule.
Shows discretization vanishing with more steps while each model keeps its own floor.

Run from the repository root: python -m src.utils.plot_confound_report
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "results" / "confound" / "summary.json"
OUTPUT = ROOT / "figures" / "confound_report"

# Bright, distinguishable colors in increasing model error.
MODELS = [
    ("exact", "Exact score", "#3F82EF"),
    ("m5", "Accurate network", "#23A965"),
    ("mid", "Middling network", "#F9AB00"),
    ("weak", "Weak network", "#F04B42"),
]
STEPS = [4, 8, 16, 32, 128]


def main():
    rows = json.loads(INPUT.read_text())

    def signed(score, steps):
        for row in rows:
            if row["score"] == score and row["schedule"] == "two_piece" and row["steps"] == steps:
                return row["signed_error_pct"]
        raise KeyError((score, steps))

    fig, ax = plt.subplots(figsize=(6.5, 3.2), constrained_layout=True)
    for key, label, color in MODELS:
        values = [signed(key, n) for n in STEPS]
        ax.plot(STEPS, values, marker="o", markersize=4.5, color=color, label=label)
    ax.set_title("Two kinds of error: steps fix one, the model sets the other", loc="center")
    ax.set_xscale("log", base=2)
    ax.set_xticks(STEPS, [str(n) for n in STEPS])
    ax.set(xlabel="Sampling steps (log scale)",
           ylabel="Rare-rate error (points)", ylim=(0, None))
    ax.legend(title="Score used by the sampler")

    with matplotlib.rc_context({"pdf.fonttype": 42}):
        fig.savefig(OUTPUT.with_suffix(".pdf"))
    fig.savefig(OUTPUT.with_suffix(".png"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
