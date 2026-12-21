"""Post-freeze diagnostics, three-component development cases only.

    PYTHONPATH=src python -m experiments.learned_grid_diagnostics

Use the archived schedule nets, not the training path. Keep the grid fixed when
changing the score, including when deliberately misspecifying its rare weight.
"""
import json

import numpy as np
import torch
from scipy.spatial import cKDTree

from models import ROOT, GaussianMixture, load_case, manifest, rare_region, uniform_grid, wilson
from utils.tid import auto_eps, hill_tail_index
from .cancellation import biased_weights
from .learned_schedule_experiment import ScheduleNet, grid_from_logits, paired
from .safe_budget import (STEPS, N_REF, TOL, actual_safe_budget, predicted_safe_budget,
                          predicted_safe_budget_scaled)
from .sensitivity_experiment import auroc, bootstrap_interval, learned_model_factory

RESULTS = ROOT / 'results'
OUT = RESULTS / 'learned_grid_diagnostics'
TRAINED = (4, 8, 16, 32)
PLAIN = (4, 8, 16, 32, 64, 128)


def subdivide(grid, steps):
    """Retain all original knots, splitting each interval equally in sigma."""
    factor, remainder = divmod(steps, len(grid) - 1)
    if remainder or not factor:
        raise ValueError('steps must be a positive multiple of the interval count')
    sigma = grid.sqrt()
    t = torch.arange(factor, dtype=grid.dtype) / factor
    knots = sigma[:-1, None] + (sigma[1:] - sigma[:-1])[:, None] * t
    result = torch.cat((knots.flatten() ** 2, grid[-1:]))
    result[::factor] = grid
    return result


def networks():
    nets = {}
    for n in TRAINED:
        net = ScheduleNet(n)
        path = RESULTS / 'learned_schedule' / 'networks' / f'schedule_net_{n}.pt'
        net.load_state_dict(torch.load(path, map_location='cpu'))
        nets[n] = net.eval()
    return nets


def grids_for(nets, case):
    grids = {n: grid_from_logits(net(case['separation'], case['rare_weight']))
             for n, net in nets.items()}
    for n in (64, 128, 256, 512):
        grids[n] = subdivide(grids[32], n)
    return grids


def rate(labels):
    hits, n = int(labels.sum()), len(labels)
    return {'hits': hits, 'n': n, 'pct': 100 * hits / n,
            'wilson95_pct': [100 * x for x in wilson(hits, n)]}


def error(labels, reference):
    """Independent reference and generated samples; intervals in percentage points."""
    r = rate(labels)
    diff = r['pct'] - reference['pct']
    se = sum(t['pct'] * (100 - t['pct']) / t['n'] for t in (r, reference)) ** 0.5
    return dict(r, error_pp=diff, se_pp=se, ci95_pp=[diff - 1.96*se, diff + 1.96*se])


def tail_index(points, eps):
    # Same distances, self exclusion and Hill estimator as utils.tid, without a dense matrix.
    tree = cKDTree(points)
    counts = tree.query_ball_point(points, eps, return_length=True) - 1
    return hill_tail_index(counts)


def matched_policy(outputs, cost, generator):
    """Subsample the budget sweep independently of labels, matching total NFE."""
    n = len(outputs[8])
    upper = next(k for k in sorted(outputs) if k * n >= cost)
    lower = upper // 2
    count, remainder = divmod(cost - lower * n, upper - lower)
    if remainder:
        raise ValueError('gate NFE cannot be matched exactly with adjacent grids')
    idx = torch.randperm(n, generator=generator)[:count]
    out = outputs[lower].clone()
    out[idx] = outputs[upper][idx]
    return out, lower * (n-count) + upper * count, {lower: n-count, upper: count}


def sensitivity(model, data, grids, outputs, checkpoint, seed, eps, alpha):
    starts, means = data['terminal'], data['means']
    n = len(starts)
    gen = torch.Generator().manual_seed(1000 * seed + 7)
    fine = rare_region(model.sample(starts, uniform_grid(data['terminal_variance'], 1024)), means)
    fast = rare_region(outputs[8], means)
    ids = torch.where(fast)[0]
    suffix = grids[8][4:]
    x = checkpoint[ids]
    noise = torch.randn(4 * len(ids), 2, generator=gen, dtype=x.dtype)
    delta = noise * 0.2 * (data['base_variance'] + suffix[0]).sqrt()
    copies = torch.cat((x, x.repeat(4, 1) + delta))
    finished = model.sample(copies, subdivide(suffix, 16))
    lab = rare_region(finished, means).reshape(5, -1)
    scores = (lab[1:] != lab[:1]).double().mean(0)
    spurious = ~fine[ids]
    chosen = scores >= 0.25
    # All continuations are available for the refine-all and random controls.
    redo = model.sample(x, subdivide(suffix, 128))

    def refine(mask):
        pred = outputs[8].clone()
        pred[ids[mask]] = redo[mask]
        return pred

    random = torch.randperm(len(ids), generator=gen) < int(chosen.sum())
    redo_cost = 128 * int(chosen.sum())
    gate_cost = 8*n + 80*len(ids) + redo_cost
    matched, cost, allocation = matched_policy(outputs, gate_cost, gen)
    policies = {f'plain_{k}': (v, k*n) for k, v in outputs.items()}
    policies.update(gate=(refine(chosen), gate_cost), matched=(matched, cost),
                    random=(refine(random), 8*n + redo_cost),
                    refine_all=(refine(torch.ones_like(chosen)), 8*n + 128*len(ids)))
    wrong = {name: rare_region(points, means) != fine for name, (points, _) in policies.items()}
    concentration = {name: alpha - tail_index(policies[name][0].numpy(), eps)
                     for name in ('plain_8', 'gate', 'matched')}
    control = {name: paired(wrong['gate'], wrong[name]) for name in ('matched', 'random', 'plain_8')}
    return {'v0': float(suffix[0]), 'fine': rate(fine), 'fast_rare': len(ids), 'tid': concentration,
            'spurious': int(spurious.sum()), 'missed': int((fine & ~fast).sum()),
            'auroc': auroc(scores, spurious), 'auroc95': bootstrap_interval(scores, spurious, 1000, gen),
            'selected': int(chosen.sum()), 'matched_allocation': allocation,
            'policies': {name: dict(rate(wrong[name]), nfe=total/n) for name, (_, total) in policies.items()},
            'paired_gate_minus_control_fraction': control}


def evaluate(case, nets):
    data = load_case(case['name'], 'development', dtype=torch.float64)
    means, starts = data['means'], data['terminal']
    grids = grids_for(nets, case)
    exact = GaussianMixture(means, data['weights'], data['base_variance'])
    learned = learned_model_factory(RESULTS / 'learned_score' / 'checkpoints')(data, case)
    ref = rate(rare_region(data['reference'], means))
    cloud = data['reference'].numpy()
    eps = auto_eps(cloud, 0.05)
    alpha = tail_index(cloud[:len(starts)], eps)
    row = {'case': case['name'], 'reference': ref, 'eps': eps, 'alpha_ref': alpha,
           'tid': {}, 'rates': {}, 'sensitivity': {}}
    for key, model in [('exact', exact), ('learned', learned)]:
        labels, outputs = {}, {}
        checkpoint = model.sample(starts, grids[8][:5])
        for n in (STEPS if key == 'exact' else PLAIN):
            out = model.sample(checkpoint, grids[8][4:]) if n == 8 else model.sample(starts, grids[n])
            if n in PLAIN:
                outputs[n] = out
            labels[n] = rare_region(out, means)
            if key == 'exact' and n in (4, 8, 16, 32, 128):
                row['tid'][n] = alpha - tail_index(out.numpy(), eps)
        row['rates'][key] = {n: error(l, ref) for n, l in labels.items()}
        if key == 'exact':
            row['paired_vs_256_fraction'] = {n: paired(l, labels[N_REF]) for n, l in labels.items()}
            row['pilot_8_minus_16_fraction'] = paired(labels[8], labels[16])
        row['sensitivity'][key] = sensitivity(model, data, grids, outputs, checkpoint,
                                               case['seed'], eps, alpha)
    if case['rare_weight'] == 0.02 and case['separation'] == 0.8:
        row['cancellation'] = {}
        for bias in (1.0, 0.5, 0.25):
            model = GaussianMixture(means, biased_weights(data['weights'], bias), data['base_variance'])
            labels = {n: rare_region(model.sample(starts, g), means) for n, g in grids.items()}
            row['cancellation'][bias] = {n: dict(error(l, ref), vs_512=paired(l, labels[512]))
                                         for n, l in labels.items()}
    return row


def pilot(rows):
    # Same alternating development split as safe_budget, limited to the three-component family.
    rates = [{n: r['rates']['exact'][n]['pct'] for n in STEPS} for r in rows]
    curve = {n: float(np.mean([r[n]-r[N_REF] for r in rates[1::2]])) for n in STEPS}
    shape = {n: v / curve[8] for n, v in curve.items()}
    checks = []
    for row, r in zip(rows[::2], rates[::2]):
        pred = predicted_safe_budget_scaled(shape, r)
        checks.append({'case': row['case'], 'actual': actual_safe_budget(r), 'predicted': pred,
                       'pilot_drop_pp': r[8]-r[16], 'nfe_fresh_batch_per_start': 24+pred})
    return {'fit_cases': [r['case'] for r in rows[1::2]], 'curve_pp': curve, 'shape': shape,
            'global': predicted_safe_budget(curve), 'checks': checks, 'tolerance_pp': TOL,
            'fit_nfe': sum(sum(STEPS)*r['rates']['exact'][8]['n'] for r in rows[1::2]),
            'pilot_nfe_per_case': 24*rows[0]['rates']['exact'][8]['n']}


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    nets = networks()
    cases = [c for c in manifest() if c['split'] == 'development']
    rows = []
    for case in cases:
        row = evaluate(case, nets)
        rows.append(row)
        print(case['name'], 'done', flush=True)
    result = {'split': 'development', 'schedule': 'network', 'trained_budgets': TRAINED,
              'reference_steps': 1024, 'pilot': pilot(rows), 'cases': rows}
    OUT.mkdir(exist_ok=True)
    (OUT / 'development.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    main()
