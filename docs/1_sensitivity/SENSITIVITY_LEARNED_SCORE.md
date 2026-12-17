# Does the detector pay for itself with a learned score? (M5)

> [!NOTE]
> Regenerate every number here with
> `PYTHONPATH=src python -m experiments.sensitivity_experiment --learned --schedule two_piece --out-dir results/sensitivity_learned_twopiece`
> and the same command with `--schedule uniform --out-dir results/sensitivity_learned_uniform`.
> Each run takes a few minutes on a laptop CPU and gives the same answer every time.
> Output goes to `results/sensitivity_learned_twopiece/` and `results/sensitivity_learned_uniform/`.
> The exact-score runs are in `results/sensitivity/` (uniform) and `results/sensitivity_twopiece/`.

> [!WARNING]
> Development cases only. The final cases stay locked; the code refuses to run on them
> unless `frozen=True`. 12 development cases (4 geometries × 3 seeds), 5,000 starting
> points each. The learned score is the M5 network from `0_foundations/LEARNED_SCORE.md`, one
> per case, loaded from `results/learned_score/checkpoints/`.

## The question

`1_sensitivity/SENSITIVITY_BEST_SCHEDULE.md` showed that even on the best hand-made schedule the
early-warning detector does not pay for itself: at the gate's cost, a longer plain run
beats it. That result used the **exact score**, so "spurious" was pure discretization
error, which more sampling steps fix. We argued the detector's real opening is a
**learned score**, where model error is a floor that more steps cannot remove. This note
tests that argument directly by swapping the exact score for the M5 network and rerunning
the whole comparison on both the uniform and `two_piece` schedules.

## The setup

We first fix what "truth" means. The fast walk, the sensitivity scorer's finish, and the
1,024-step reference all use the **same** M5 network. So "spurious" is the learned
sampler's own discretization error with its model bias held fixed, the clean analogue of
the exact-score gate. This isolates exactly what the detector is meant to catch, rather
than mixing in model bias that no sampler setting can fix.

Everything else matches the earlier notes: checkpoint at the 4th step, 20% nudge,
thresholds $\tau \in \{0.25, 0.5, 0.75\}$, and the cost accounting that charges 80
evaluations to score each rare point plus the refine cost. We run on `two_piece` (the
best hand-made schedule) and on `uniform` (the worst), so we can see whether the
schedule interacts with the verdict.

## Short answer

- **The learned score barely changes anything.** On `two_piece`, every strategy lands
  within about one disagreement of its exact-score value: the gate at $\tau = 0.25$ gives
  116.7 vs 115.7, redo-all gives 104.6 vs 103.2, and the longer plain run gives 65.8 vs
  67.0. The M5 network is accurate enough that the sampler's rare-region error is still
  almost all discretization, not model bias.
- **So the detector still does not pay for itself.** At the gate's cost of about 22
  evaluations on `two_piece`, the longer plain run leaves 65.8 disagreements, against
  116.7 for the gate and 104.6 for redoing every rare point. The ranking from
  `1_sensitivity/SENSITIVITY_BEST_SCHEDULE.md` is unchanged.
- **The argument for the learned score did not pay off here, and we can say why.** M5's
  model error is tiny (`0_foundations/LEARNED_SCORE.md`: 0.1 to 0.3 pp, dozens of times smaller than
  step error), so the floor we hoped the detector could exploit is almost not there.
  More steps still rescue the learned sampler, so steps still beat scoring.
- **The detector is still a good ranker.** Within the rare group the cheap sensitivity
  score beats chance in all 12 cases at every checkpoint (AUROC 0.67 to 0.79), essentially
  identical to the exact-score numbers.

> **Takeaway.** Swapping the exact score for the accurate M5 network leaves the verdict
> intact: the detector loses to more steps, because M5's model error is too small to give
> the detector the floor it needs. The learned-score opening only appears with a *worse*
> model.

## Exact vs learned, side by side (`two_piece`)

We report the key strategies at matched cost, as means over the 12 cases, measured
against each run's own 1,024-step reference. "Disagreements" is out of 5,000 per case.

| Strategy | Exact score: disagree @ evals | Learned score (M5): disagree @ evals |
|---|---|---|
| Fast walk, 8 `two_piece` steps (`quadratic_8` key) | 227.7 @ 8.0 | 227.2 @ 8.0 |
| Redo every rare point, full refine | 103.2 @ 22.2 | 104.6 @ 22.3 |
| Redo every rare point, cheap tail refine | 122.8 @ 12.0 | 124.8 @ 12.0 |
| Gate, $\tau = 0.25$, full refine | 115.7 @ 22.4 | 116.7 @ 22.5 |
| Gate, $\tau = 0.25$, cheap tail refine | 133.4 @ 18.4 | 134.7 @ 18.5 |
| **Longer plain run at the gate's cost (no detector)** | **67.0 @ 22.2** | **65.8 @ 22.6** |

Every learned-score value is within about one disagreement of its exact-score twin, and
the ordering is identical: the longer plain run wins, redo-all is next, the gate is
third, and the cheap tail-refine trades accuracy for its saving. The learned score did
not move the result.

## The same picture on the uniform schedule

To check the schedule does not hide the effect, we repeat on `uniform`. Again exact and
learned agree closely.

| Strategy | Exact score: disagree @ evals | Learned score (M5): disagree @ evals |
|---|---|---|
| Redo every rare point, full refine | 34.5 @ 29.0 | 34.0 @ 29.1 |
| Gate, $\tau = 0.25$, full refine | 138.4 @ 32.0 | 141.3 @ 32.1 |
| Longer plain run at the gate's cost (no detector) | 199.8 @ 32.2 | 196.4 @ 32.1 |

On the uniform schedule redoing every rare point is the winner (34 disagreements), as it
was for the exact score, because the uniform fast walk makes so many errors that brute
force is worth it and the plain run at 32 steps is still poor. The gate loses here too.
So on both schedules the learned score reproduces the exact-score verdict.

## Why the learned score did not help the detector

We argued the detector should win where more steps cannot, i.e. where a biased score puts
a floor under the error. The reason it did not: **M5 has almost no floor.**

- `0_foundations/LEARNED_SCORE.md` measured M5's contribution at 0.1 to 0.3 pp of rare-region error,
  against 5 to 14 pp of step error at 8 steps. The model error is 40 to 130 times smaller.
- Because the reference and the fast walk use the same network, that small bias cancels
  in the comparison, and what is left is discretization error, which the 1,024-step
  reference drives to near zero. More steps still work.
- The spurious-rare totals confirm it: 2,260 for learned `two_piece` vs 2,235 for exact
  (and 5,447 vs 5,410 on uniform). The learned sampler invents essentially the same false
  alarms as the exact one, in the same places, so there is nothing new for the detector to
  find.

The one visible trace of model error is in missed rares: the learned sampler misses 4 to
6 true rares across 60,000 trajectories, where the exact sampler missed 0 to 1. This is
tiny and does not change any strategy's standing.

> **Takeaway.** The detector needs a model error large enough that steps cannot remove it.
> M5 is too good for that, so this experiment reproduces the exact-score result almost
> exactly. The opening we predicted requires a deliberately weaker network.

## The detector is still a good ranker (learned, `two_piece`)

Within the fast-rare group, the cheap sensitivity score separates spurious from genuine
rare points at every checkpoint, essentially unchanged from the exact score. Parentheses
count the cases whose 95% bootstrap interval clears 0.5, out of 12.

| Noise level $v_0$ | Cheap sensitivity AUROC |
|---|---|
| 10.6 | 0.733 (12/12) |
| 6.2 | 0.737 (12/12) |
| 3.1 | 0.775 (12/12) |
| 1.0 | 0.790 (12/12) |
| 0.6 | 0.778 (12/12) |
| 0.2 | 0.733 (12/12) |
| 0.1 | 0.671 (12/12) |

The signal survives the switch to a learned score intact. The detector's weakness is
still its 80-evaluation scoring cost, not its quality.

## What this does and does not show

- **Shown (development only).** With an accurate learned score (M5), the gate experiment
  reproduces the exact-score verdict on both schedules: the detector does not pay for
  itself, and a longer plain run beats it at the same cost.
- **Shown.** The hoped-for learned-score advantage does not appear because M5's model
  error is too small to be a floor; the sampler's error is still almost all discretization,
  which more steps fix.
- **Not tested: a deliberately weaker network.** This is the real next step. Shrinking the
  training set, the network, or the training budget until model error is comparable to step
  error would create the floor the detector needs. That is where a cheap detector could
  finally win, and it is the natural `0_foundations/LEARNED_SCORE.md` follow-up ("a weaker network")
  joined to this gate.
- **Not tested: a cheaper score.** As in the exact-score note, the 80-evaluation scoring
  cost is what sinks the gate. A near-free score (reusing steps the fast walk already took)
  is the other way to make a detector pay, independent of the model.
- **The "truth" is the learned sampler's own 1,024-step run.** By construction this holds
  model bias fixed and measures discretization error. Using the exact score as truth
  instead would fold model bias back in, a different and worth-reporting question we did
  not run here.

## Reproducibility

Python 3.7.9, torch 1.13.1+cpu, numpy 1.21.6, CPU float64 for the sampler and the exact
score; the M5 network runs in float32 and its output is cast to the sampler's dtype. One
network per case, loaded from `results/learned_score/checkpoints/`. Every number is a mean
over the 12 development cases; AUROC intervals are 100-sample bootstraps. Runs are
deterministic. Full per-case output is in `results/sensitivity_learned_twopiece/` and
`results/sensitivity_learned_uniform/`.
