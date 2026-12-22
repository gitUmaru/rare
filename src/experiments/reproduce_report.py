"""Recompute selected report tables from fixed inputs without overwriting results."""
import argparse
import math
from statistics import mean

import numpy as np
import torch

from models import GaussianMixture, ROOT, load_case, load_checkpoint, manifest, quadratic_grid
from models.score_net import LearnedScore
from .latent_diffusion import RARE_DIGIT, REF_STEPS, TERMINAL_VAR, nearest_rare, two_piece_grid, uniform_grid
from .learned_grid_diagnostics import TRAINED, grids_for, networks, rate
from .learned_schedule_experiment import LearnedScheduleExperiment, paired
from .safe_budget import N_REF, STEPS, actual_safe_budget, predicted_safe_budget_scaled
from utils.summarize_learned_grid_diagnostics import combine


def schedules(budgets=TRAINED):
    experiment = LearnedScheduleExperiment({'frozen': True, 'budgets': budgets})
    # train() loads existing parameters. Don't silently start a fit on a partial checkout.
    if not (experiment.out_dir / 'schedules.json').is_file():
        raise FileNotFoundError('Restore results/learned_schedule/schedules.json first')
    experiment.train()
    return experiment


def final():
    rows = schedules([8]).evaluate_course_cases('final')
    methods = ('uniform', 'quadratic', 'two_piece', 'shared', 'network')
    print('Eight-step signed errors (pp), mean over seeds 940-942')
    print('weight  separation  uniform  quadratic  M5-minus-exact (uniform)')
    for weight, sep in sorted({(r['weight'], r['separation']) for r in rows}):
        group = [r for r in rows if (r['weight'], r['separation']) == (weight, sep)]

        def error(score, method):
            values = [r['error_pp'] for r in group if r['score'] == score and r['method'] == method]
            if len(values) != 3:
                raise ValueError(f'Expected three seeds for {score}, {method}; check M5 checkpoints')
            return mean(values)

        uniform = error('exact', 'uniform')
        print(f"{weight:6.0%}  {sep:10.1f}  {uniform:7.2f}  {error('exact', 'quadratic'):9.2f}"
              f"  {error('learned', 'uniform') - uniform:+.2f}")
    print('\nMean absolute error over all six cases (pp)')
    print('score    ' + ' '.join(f'{m:>10}' for m in methods))
    for score in ('exact', 'learned'):
        errors = [mean(abs(r['error_pp']) for r in rows if r['score'] == score and r['method'] == m)
                  for m in methods]
        print(f'{score:8} ' + ' '.join(f'{e:10.2f}' for e in errors))


def pilot():
    nets = networks()

    def sample(case):
        data = load_case(case['name'], case['split'])
        model = GaussianMixture(data['means'], data['weights'], data['base_variance'])
        grids = grids_for(nets, case)
        return {n: model.rare_region(model.sample(data['terminal'], grids[n])) for n in STEPS}

    # The report refits the curve on all development cases, not the earlier alternating split.
    dev = [{n: rate(x)['pct'] for n, x in sample(c).items()}
           for c in manifest() if c['split'] == 'development']
    curve = {n: mean(r[n] - r[N_REF] for r in dev) for n in STEPS}
    shape = {n: gap / curve[8] for n, gap in curve.items()}
    print('case                       drop (pp)  predicted  required  gap (pp) [95% CI]')
    for case in manifest():
        if case['split'] != 'final':
            continue
        labels = sample(case)
        rates = {n: rate(x)['pct'] for n, x in labels.items()}
        pred = predicted_safe_budget_scaled(shape, {8: rates[8], 16: rates[16]})
        gap = paired(labels[pred], labels[N_REF])
        lo, hi = gap['ci95']
        print(f"{case['name']:26} {rates[8]-rates[16]:9.2f} {pred:10} {actual_safe_budget(rates):9}"
              f"  {100*gap['diff']:.2f} [{100*lo:.2f}, {100*hi:.2f}]")


def mnist():
    experiment = schedules()
    root = ROOT / 'results' / 'mnist'
    with np.load(root / 'ae' / 'latents.npz') as data:
        z = torch.as_tensor(data['Z'], dtype=torch.float64)
        centers = torch.as_tensor(data['centroids'], dtype=torch.float64)
        weight = max(float(np.mean(data['y'] == RARE_DIGIT)), min(experiment.weights))
    net, meta = load_checkpoint(root / 'diffusion' / 'score_net.pt')
    model = LearnedScore(net, centers, v_min=meta['train']['v_min'])
    # Appendix: convert nearest-centre distance to Gaussian separation and rescale variance.
    distances = (centers - centers[RARE_DIGIT]).norm(dim=1)
    distances[RARE_DIGIT] = torch.inf
    sep = float(distances.min()) / (2 * math.sqrt(2))
    grids = {}
    for n in TRAINED:
        grids[n] = {'uniform': uniform_grid(TERMINAL_VAR, n), 'two_piece': two_piece_grid(TERMINAL_VAR, n),
                    'quadratic': quadratic_grid(TERMINAL_VAR, n)}
        for method in ('shared', 'network'):
            grid = experiment.grid(method, n, sep, weight)
            grids[n][method] = grid * (TERMINAL_VAR / grid[0])

    refs, runs = [], []
    for seed in (0, 1, 2):
        gen = torch.Generator().manual_seed(seed)
        idx = torch.randint(len(z), (5000,), generator=gen)
        noise = torch.randn(len(idx), z.shape[1], generator=gen, dtype=z.dtype)
        start = z[idx] + math.sqrt(TERMINAL_VAR) * noise
        ref = nearest_rare(model.sample(start, uniform_grid(TERMINAL_VAR, REF_STEPS)), centers)
        refs.append(rate(ref)['pct'])
        runs.append({(n, method): nearest_rare(model.sample(start, grid), centers)
                     for n, methods in grids.items() for method, grid in methods.items()})
    print(f'{REF_STEPS}-step reference rates (%): {refs}; mean {mean(refs):.2f}%')
    print(f"Four-step uniform rate: {mean(rate(r[4, 'uniform'])['pct'] for r in runs):.2f}%")
    print('Mean excess over reference (pp)')
    print('steps ' + ' '.join(f'{m:>10}' for m in grids[8]))
    for n, methods in grids.items():
        errors = [mean(rate(r[n, m])['pct'] for r in runs) - mean(refs) for m in methods]
        print(f'{n:5} ' + ' '.join(f'{e:10.2f}' for e in errors))
    diff = combine([paired(r[8, 'network'], r[8, 'quadratic']) for r in runs], 100)
    lo, hi = diff['ci95']
    print(f"Eight-step network minus quadratic (pp): {diff['estimate']:.3f} [{lo:.3f}, {hi:.3f}]")


if __name__ == '__main__':
    commands = {'final': final, 'pilot': pilot, 'mnist': mnist}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table', choices=commands)
    args = parser.parse_args()
    torch.set_num_threads(1)
    with torch.no_grad():
        commands[args.table]()
