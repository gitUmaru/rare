"""Review figures. Run after utils.summarize_learned_grid_diagnostics.

    PYTHONPATH=src python -m utils.plot_learned_grid_diagnostics
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'figures' / 'learned_grid_diagnostics'
BLUE, RED, GREEN = '#3578DE', '#DE423A', '#09895F'


def save(ax, name):
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)
    ax.figure.savefig(OUT / (name + '.pdf'))
    ax.figure.savefig(OUT / (name + '.png'), dpi=180)
    plt.close(ax.figure)


def sensitivity(summary):
    fig, ax = plt.subplots(figsize=(6.5, 2.7), constrained_layout=True)
    y = np.array([2, 1, 0])
    for key, label, color, offset in [('exact', 'Exact score', BLUE, 0.16),
                                       ('learned', 'M5 score', GREEN, -0.16)]:
        data = summary[key]['mean_per_5000']
        values = [data[name]['hits'] for name in ('plain_8', 'gate', 'matched')]
        ax.barh(y+offset, values, height=0.27, color=color, label=label)
        for yi, x in zip(y+offset, values):
            ax.text(x+2, yi, f'{x:.1f}', va='center', fontsize=9)
    ax.set_yticks(y, ['Eight steps', 'Sensitivity gate', 'Matched plain runs'])
    ax.set(xlim=(0, 185), xlabel='Mean label disagreements per 5,000 starts',
           title='Sensitivity-guided refinement versus additional steps')
    ax.legend(loc='lower right', frameon=False)
    save(ax, 'sensitivity')


def pilot(data):
    checks = data['pilot']['checks']
    cases = {c['case']: c for c in data['cases']}
    fig, ax = plt.subplots(figsize=(6.5, 3.0), constrained_layout=True)
    for i, row in enumerate(checks):
        pred, actual = row['predicted'], row['actual']
        y = len(checks)-i
        ax.plot([pred, actual], [y, y], color=RED, zorder=1)
        ax.scatter(pred, y, facecolor='white', edgecolor=BLUE, linewidth=2, s=105,
                   label='Predicted' if not i else None, zorder=2)
        ax.scatter(actual, y, color=RED if pred != actual else GREEN, s=27, zorder=3,
                   label='Observed' if not i else None)
        if pred != actual:
            gap = cases[row['case']]['paired_vs_256_fraction'][str(pred)]['diff']*100
            ax.annotate(f'{gap:.2f} pp at {pred} steps', (pred, y), xytext=(-9, 0),
                        textcoords='offset points', ha='right', va='center', color=RED, fontsize=9)
    names = []
    for row in checks:
        _, weight, sep, seed = row['case'].split('_')
        names.append(f'{float(weight[1:]):.0%}, {sep[1:]}, {seed[4:]}')
    ax.set_yticks(range(6, 0, -1), names)
    ax.set_xticks([32, 64, 128])
    ax.set(xlim=(3, 139), ylim=(0.45, 6.55), ylabel='Weight, separation, seed',
           xlabel='Steps needed to stay within 0.5 percentage points of the 256-step rate',
           title='Predicted and observed sampling budgets')
    ax.legend(loc='upper right', frameon=False)
    save(ax, 'safe_budget')


def cancellation(summary):
    fig, ax = plt.subplots(figsize=(6.5, 3.15), constrained_layout=True)
    steps = [8, 16, 32, 64, 128, 256, 512]
    ax.axhline(0, color='0.35', linewidth=1, linestyle='--')
    for factor, label, color, marker in [('1.0', 'Original weight', BLUE, 'o'),
                                         ('0.5', 'Half weight', GREEN, 's'),
                                         ('0.25', 'Quarter weight', RED, '^')]:
        cells = summary['cancellation'][factor]
        errs = [cells[str(n)]['error_pp'] for n in steps]
        y = np.array([e['estimate'] for e in errs])
        lo, hi = np.array([e['ci95'] for e in errs]).T
        ax.plot(steps, y, color=color, marker=marker, markersize=4, label=label)
        ax.fill_between(steps, lo, hi, color=color, alpha=0.12)
    ax.set_xscale('log', base=2)
    ax.set_xticks(steps, [str(n) for n in steps])
    ax.set(xlabel='Sampling steps (log scale)', ylabel='Signed rare-rate error (pp)',
           title='Opposing errors can hide a biased score')
    ax.legend(frameon=False)
    save(ax, 'cancellation')


if __name__ == '__main__':
    records = ROOT / 'results' / 'learned_grid_diagnostics'
    summary = json.loads((records/'summary.json').read_text())['development']
    OUT.mkdir(exist_ok=True)
    with matplotlib.rc_context({'pdf.fonttype': 42}):
        sensitivity(summary)
        pilot(json.loads((records/'development.json').read_text()))
        cancellation(summary)
