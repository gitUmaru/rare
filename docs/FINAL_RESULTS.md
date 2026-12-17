# Final-case results

The claims, method, and settings were frozen in [`FREEZE.md`](FREEZE.md) and committed
(`5e82b13`) before any final-case data was used. This note reports the single final-case
run against those frozen claims, with all three seeds and Monte Carlo uncertainty. Nothing
in `FREEZE.md` was changed after the run.

The two final geometries and their true rare-region rates (reference-set share, mean over
the three seeds):

| Geometry | True rare rate |
|---|---|
| rare weight 1%, separation 2.8 | 1.00% |
| rare weight 4%, separation 1.4 | 4.26% |

The `(1%, 2.8)` case is well separated, so its rare region is genuinely rare. The
`(4%, 1.4)` case overlaps, so its rare-region probability (4.26%) sits above its latent
weight, and its discretization error is large. These are the two regimes the freeze doc
flagged.

## Sampling-noise floor (fixed in advance)

With 5,000 starting points, a rare-rate estimate has a standard error of about
$\sqrt{p(1-p)/5000}$: roughly 0.14 pp at $p=1\%$ and 0.29 pp at $p=4.3\%$. The per-seed
spread below is consistent with this. We do not call any rare-rate gap below its interval a
success.

## Claim 1: over-production and schedule ordering (confirmed)

Exact-score signed rare-rate error (pp), mean over the three seeds. Positive is
over-production.

| Geometry | schedule | 4 | 8 | 16 | 32 | 128 | 1024 |
|---|---|---|---|---|---|---|---|
| rare 1%, sep 2.8 | uniform | +6.61 | +2.98 | +1.15 | +0.44 | +0.14 | +0.09 |
| rare 1%, sep 2.8 | quadratic | +3.23 | +1.36 | +0.56 | +0.32 | +0.12 | +0.09 |
| rare 4%, sep 1.4 | uniform | +14.55 | +10.82 | +7.00 | +3.96 | +0.96 | −0.12 |
| rare 4%, sep 1.4 | quadratic | +9.16 | +4.80 | +2.16 | +1.02 | +0.05 | −0.23 |

- **Over-production:** every error at 128 steps or fewer is positive. Confirmed.
- **Monotone in steps:** each row decreases toward the floor. Confirmed.
- **Schedule ordering:** at 8 steps, `quadratic` beats `uniform` in both geometries (1.36 vs
  2.98 pp; 4.80 vs 10.82 pp), and at every budget below 1024. Confirmed, and the gap is far
  larger than the sampling-noise floor, so it is not noise.

Per-seed Monte Carlo spread at the headline cell (exact score, 8 uniform steps):

| Geometry | per-seed errors (pp) | mean | sd |
|---|---|---|---|
| rare 1%, sep 2.8 | 3.22, 2.74, 2.97 | +2.98 | 0.19 |
| rare 4%, sep 1.4 | 12.22, 9.69, 10.56 | +10.82 | 1.05 |

The overlapping case has larger seed-to-seed spread (sd 1.05 pp), as expected for a harder
geometry, but the effect (10.82 pp) dwarfs it.

## Claim 2: the learned score does not change the conclusion (confirmed)

Learned-minus-exact paired difference in rare-rate error (pp). A star marks cells whose
paired 95% interval excludes zero.

| Geometry | schedule | 8 steps | 1024 steps | max over all budgets |
|---|---|---|---|---|
| rare 1%, sep 2.8 | uniform | −0.14* | +0.05* | 0.16 |
| rare 1%, sep 2.8 | quadratic | +0.06* | +0.05* | 0.11 |
| rare 4%, sep 1.4 | uniform | −0.05* | −0.05* | 0.31 |
| rare 4%, sep 1.4 | quadratic | −0.26* | −0.04* | 0.26 |

The largest learned-minus-exact difference anywhere is 0.31 pp (rare 4%, 32 uniform steps),
against an 8-step discretization error of 3 to 11 pp. The learned score moves the rare rate
by well under one percentage point while discretization moves it by several. Confirmed. The
held-out loss was flat for all six networks, with no overfitting upturn.

## Claim 3: the additive decomposition (confirmed)

The model term (learned-minus-exact) should be approximately constant across step counts if
the two error axes add. On the final cases it is:

- rare 1%, sep 2.8: the model term stays in [−0.14, +0.16] pp across all seven budgets, with
  no growth in step count and no systematic sign flip.
- rare 4%, sep 1.4: the model term stays in [−0.31, +0.03] pp, again roughly flat.

The model-bias floor (each score's error at 1024 steps) is tiny for both geometries:

| Geometry | exact floor | learned floor | model term |
|---|---|---|---|
| rare 1%, sep 2.8 | +0.09 pp | +0.14 pp | +0.05 pp |
| rare 4%, sep 1.4 | −0.12 pp | −0.18 pp | −0.05 pp |

So on the final cases, the error is almost entirely discretization, the learned score adds a
near-constant small term, and the two add rather than interact. Confirmed, consistent with
the development two-axis result and its MNIST transfer.

## The detector on final cases (confirmed, including the negative result)

Running the sensitivity gate on the six final cases (exact score, two_piece):

- The fast 8-step sampler's rare-region errors are almost entirely false alarms: 856
  spurious rare labels and 0 missed, out of 30,000 trajectories.
- The point-side sensitivity score ranks spurious rares above genuine ones, peaking at AUROC
  0.790, clearing 0.5 in 6 of 6 cases at the strong checkpoints.
- The matched-cost ordering holds: a longer plain run beats the detector gate at equal cost
  (matched 69.3 disagreements vs gate 102.2 at ~15 evaluations), and redoing every rare point
  sits between (93.8). The detector is a real ranker that still does not pay for itself.

## The falsifier check

The freeze doc named two falsifiers.

- **Model term grows with step count.** This did not happen. The learned-minus-exact term is
  flat in both geometries (ranges of 0.3 pp with no trend), so the additive decomposition is
  not contradicted.
- **Overlap geometry behaves unlike the simpler cases.** The `(4%, 1.4)` case does overlap
  (rare-region rate 4.26% above its 4% weight), and it has the largest errors and the largest
  seed spread, but the schedule ordering and the additive structure hold there too. The
  falsifier did not trigger; the overlap case is harder in magnitude but not different in
  structure.

## Stated limitations

- **The learned-schedule claim is not tested on held-out final data.** As noted in the
  freeze doc, `learned_schedule_experiment.py`'s `test()` re-evaluates the development cases
  and the factor-sweep layouts; it does not read `data/final/`. We therefore do not claim the
  learned schedule generalizes to the final cases. This is an honest gap, not a result.
- **Two final geometries only.** The final split has two weight/separation pairs with three
  seeds each. The confirmations are consistent across both and all seeds, but six cases is a
  small sample, and the overlapping case carries ~1 pp of seed-to-seed spread.
- **First-order Euler.** As throughout, the error magnitudes are an upper bound on what a
  higher-order solver would leave; we did not test one.
- **No exact score on a learned latent.** The MNIST transfer evidence for the decomposition
  lives in `2_generalization/MNIST_ADDITIVITY.md`; the final cases here use the exact-score
  Gaussian mixtures.

## Verdict

All three frozen claims hold on the final cases, across both geometries and all three seeds,
with effects well above the sampling-noise floor, and neither stated falsifier triggered. The
one honest shortfall is that the learned-schedule generalization was not tested on held-out
final data, which we report as a limitation rather than a result.

## Reproducibility

Python 3.7.9, torch 1.13.1+cpu, CPU float64. Final learned-score run:
`PYTHONPATH=src python -m experiments.learned_score_experiment --frozen`, output in
`results/learned_score/summary_final.json` and `records_final.json`. Final sensitivity run:
`PYTHONPATH=src python -m experiments.sensitivity_experiment --frozen --schedule two_piece
--no-expensive --out-dir results/sensitivity_final`. Closed-form factor-sweep check (fresh
geometries, not the course final files) passed with z-scores −2.10, 1.24, 0.85, −0.44.
