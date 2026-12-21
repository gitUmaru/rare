"""Build the report triptych from saved diagnostics only.

    PYTHONPATH=src python -m utils.plot_diagnostic_triptych
"""
import json
from collections import Counter

import matplotlib
import numpy as np
from matplotlib.ticker import NullLocator

from .plot_learned_grid_diagnostics import BLUE, GREEN, OUT, RED, ROOT
from matplotlib import pyplot as plt


def exact_score_labels(ax, summary):
    policies = summary['exact']['mean_per_5000']
    values = [policies[key]['hits'] for key in ('plain_8', 'gate', 'matched')]
    bars = ax.bar(range(3), values, width=0.64, color='#526D84', zorder=2)
    ax.bar_label(bars, fmt='%.1f', padding=3)
    ax.set_xticks(range(3), ['8 steps', 'Gate', 'Plain\n(cost-matched)'])
    ax.set_yticks([0, 50, 100, 150])
    ax.set(ylim=(0, 185), ylabel='Mean disagreements / 5,000', title='Exact-score labels')
    ax.grid(axis='y', color='0.90', linewidth=0.6)


def pilot_budgets(ax, checks):
    counts = Counter((row['predicted'], row['actual']) for row in checks)
    limits = (24, 171)
    ax.plot(limits, limits, color='0.50', linewidth=0.8, linestyle='--', zorder=1)
    for (predicted, observed), count in sorted(counts.items()):
        ax.scatter(predicted, observed, s=29, color=BLUE if predicted == observed else RED,
                   edgecolor='white', linewidth=0.5, zorder=2)
        ax.annotate(f'×{count}', (predicted, observed), xytext=(6, -4),
                    textcoords='offset points', va='center')
    ax.set_xscale('log', base=2)
    ax.set_yscale('log', base=2)
    budgets = [32, 64, 128]
    ax.set_xticks(budgets, [str(n) for n in budgets])
    ax.set_yticks(budgets, [str(n) for n in budgets])
    ax.set(xlim=limits, ylim=limits, xlabel='Predicted steps', ylabel='Observed steps',
           title='Pilot budgets')


def error_cancellation(ax, summary):
    steps = [16, 32, 64, 128, 256, 512]
    ax.axhline(0, color='0.40', linewidth=0.8, linestyle='--', zorder=2)
    for factor, label, color, marker in [('1.0', '1×', BLUE, 'o'),
                                         ('0.5', '0.5×', GREEN, 's'),
                                         ('0.25', '0.25×', RED, '^')]:
        cells = summary['cancellation'][factor]
        errors = [cells[str(n)]['error_pp'] for n in steps]
        lo, hi = np.array([e['ci95'] for e in errors]).T
        ax.fill_between(steps, lo, hi, color=color, alpha=0.15, linewidth=0)
        ax.plot(steps, [e['estimate'] for e in errors], color=color, marker=marker,
                markersize=3.7, linewidth=1.15, label=label, zorder=3)
    ax.set_xscale('log', base=2)
    ax.set_xticks(steps, [str(n) for n in steps])
    ax.set_yticks([-2, -1, 0, 1, 2, 3])
    ax.set(ylim=(-2.05, 3.15), xlabel='Sampling steps', ylabel='Signed rare-rate error (pp)',
           title='Error cancellation')
    ax.legend(loc='upper right', frameon=False, handlelength=1.25, handletextpad=0.4,
              labelspacing=0.2, borderaxespad=0.4)


def main():
    records = ROOT / 'results' / 'learned_grid_diagnostics'
    summary = json.loads((records / 'summary.json').read_text())['development']
    checks = json.loads((records / 'development.json').read_text())['pilot']['checks']
    with matplotlib.rc_context({'pdf.fonttype': 42, 'font.size': 9, 'axes.titlesize': 10,
                                'axes.titleweight': 'semibold', 'xtick.labelsize': 8,
                                'ytick.labelsize': 8, 'legend.fontsize': 8}):
        fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.3),
                                gridspec_kw={'width_ratios': [1.03, 0.95, 1.25]})
        fig.subplots_adjust(left=0.091, right=0.984, bottom=0.225, top=0.878, wspace=0.48)
        exact_score_labels(axes[0], summary)
        pilot_budgets(axes[1], checks)
        error_cancellation(axes[2], summary)
        for ax in axes:
            for side in ('right', 'top'):
                ax.spines[side].set_visible(False)
            for side in ('left', 'bottom'):
                ax.spines[side].set_linewidth(0.7)
            ax.tick_params(length=2.5, width=0.7, pad=3)
            ax.xaxis.set_minor_locator(NullLocator())
            ax.yaxis.set_minor_locator(NullLocator())
        axes[0].tick_params(axis='x', length=0)
        OUT.mkdir(exist_ok=True)
        fig.savefig(OUT / 'triptych.pdf')
        fig.savefig(OUT / 'triptych.png', dpi=300)
        plt.close(fig)


if __name__ == '__main__':
    main()
