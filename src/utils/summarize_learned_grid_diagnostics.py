"""Prepare review numbers using saved records only. No sampling or model fitting.

    PYTHONPATH=src python -m utils.summarize_learned_grid_diagnostics

Intervals concern Monte Carlo variation conditional on fitted models, evaluated
cases, and realized comparison budgets, not extrapolation to unseen layouts.
"""
import json
from math import sqrt
from statistics import mean, stdev

from models import ROOT, wilson

RESULTS = ROOT / 'results'
OUT = RESULTS / 'learned_grid_diagnostics'


def read(path):
    return json.loads(path.read_text())


def interval(value, half_width):
    return {'estimate': value, 'ci95': [value-half_width, value+half_width]}


def combine(estimates, scale=1):
    """Equal-weight mean of independent strata with symmetric normal intervals."""
    widths = [(x['ci95'][1] - x['ci95'][0])/2 for x in estimates]
    return interval(mean(x['diff'] for x in estimates)*scale,
                    sqrt(sum(w*w for w in widths))*scale/len(widths))


def aggregate_errors(records):
    return interval(mean(x['error_pp'] for x in records),
                    1.96*sqrt(sum(x['se_pp']**2 for x in records))/len(records))


def development(data):
    cases = data['cases']
    out = {}
    for score in ('exact', 'learned'):
        runs = [c['sensitivity'][score] for c in cases]
        policies = {k: {field: mean(r['policies'][k][field] for r in runs)
                        for field in ('hits', 'nfe')} for k in runs[0]['policies']}
        diffs = {k: combine([r['paired_gate_minus_control_fraction'][k] for r in runs], 5000)
                 for k in ('plain_8', 'matched', 'random')}
        out[score] = {'mean_auroc': mean(r['auroc'] for r in runs),
                      'total_fast_rare': sum(r['fast_rare'] for r in runs),
                      'spurious': sum(r['spurious'] for r in runs), 'missed': sum(r['missed'] for r in runs),
                      'mean_per_5000': policies, 'gate_minus_control_per_5000': diffs,
                      'matched_wins': sum(r['policies']['matched']['hits'] < r['policies']['gate']['hits']
                                          for r in runs)}
    out['tid'] = {'mean': {n: mean(x['tid'][n] for x in cases) for n in cases[0]['tid']},
                  'four_above_128': sum(x['tid']['4'] > x['tid']['128'] for x in cases)}
    cancel = [r['cancellation'] for r in cases if 'cancellation' in r]
    out['cancellation'] = {}
    for bias, cells in cancel[0].items():
        out['cancellation'][bias] = {}
        for n in cells:
            records = [c[bias][n] for c in cancel]
            out['cancellation'][bias][n] = {
                'error_pp': aggregate_errors(records),
                'vs_512_pp': combine([x['vs_512'] for x in records], 100)}
    pilot = data['pilot']
    checks = pilot['checks']
    def tally(budgets):
        return {'mean_steps': mean(budgets),
                'sufficient': sum(n >= c['actual'] for n, c in zip(budgets, checks)),
                'exact': sum(n == c['actual'] for n, c in zip(budgets, checks))}
    out['pilot'] = {'fixed': tally([pilot['global']]*len(checks)),
                    'adapted': tally([c['predicted'] for c in checks]),
                    'mean_nfe_equal_size_fresh_batch': mean(c['nfe_fresh_batch_per_start'] for c in checks)}
    return out


def frozen():
    """Reconstruct intervals from archived rates and paired comparisons, not final files."""
    records = read(RESULTS/'learned_score'/'records_final.json')
    archive = read(RESULTS/'learned_schedule'/'final_records.json')
    deltas = {(x['case'], x['steps']): x['vs_quadratic'] for x in archive
              if x['method'] == 'uniform' and x['score'] == 'exact'}
    layouts = []
    for summary in read(RESULTS/'learned_score'/'summary_final.json'):
        group = sorted((r for r in records if r['rare_weight'] == summary['rare_weight'] and
                        r['separation'] == summary['separation']), key=lambda x: x['seed'])
        assert [r['seed'] for r in group] == [940, 941, 942]
        seeds = []
        for r in group:
            ref = r['p_ref']
            runs = []
            for x in r['runs']:
                p = x['p']
                se = 100*sqrt(p*(1-p)/5000 + ref*(1-ref)/50000)
                runs.append({'schedule': x['schedule'], 'steps': x['steps'], 'score': x['score'],
                             'rate': p, 'wilson95': wilson(round(5000*p), 5000),
                             'error_pp': 100*x['error'], 'se_pp': se})
            seeds.append({'case': r['case'], 'ref': ref, 'ref_wilson95': wilson(round(50000*ref), 50000),
                          'runs': runs})
        budgets = []
        for cell in summary['table']:
            n, schedule = cell['steps'], cell['schedule']
            comparison = [x['learned_minus_exact'] for r in group for x in r['comparisons']
                          if x['steps'] == n and x['schedule'] == schedule]
            assert len(comparison) == 3
            row = {'steps': n, 'schedule': schedule, 'learned_minus_exact_pp': combine(comparison, 100)}
            for score in ('exact', 'learned'):
                values = [x for r in seeds for x in r['runs'] if x['steps'] == n and
                          x['schedule'] == schedule and x['score'] == score]
                row[score] = aggregate_errors(values)
                row[score]['seed_sample_sd_pp'] = stdev(v['error_pp'] for v in values)
            if schedule == 'uniform' and (group[0]['case'], n) in deltas:
                # The paired schedule contrasts were archived in the later schedule addendum.
                row['post_freeze_uniform_minus_quadratic_pp'] = combine([deltas[r['case'], n] for r in group], 100)
            floor = next(x['learned_error'] for x in summary['table'] if x['steps'] == 1024
                         and x['schedule'] == schedule)
            row['floor_adjusted_gap_pp'] = 100*(cell['learned_minus_exact'] - floor)
            budgets.append(row)
        layouts.append({'weight': summary['rare_weight'], 'separation': summary['separation'],
                        'seeds': seeds, 'mean_errors_pp': budgets})
    return layouts


if __name__ == '__main__':
    result = {'development': development(read(OUT/'development.json')), 'archived_final': frozen()}
    (OUT/'summary.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
