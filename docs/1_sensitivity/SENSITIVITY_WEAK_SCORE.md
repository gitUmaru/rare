# A weak network: does model error give the detector its opening?

> [!NOTE]
> Regenerate. Train the weak networks with
> `PYTHONPATH=src python -m experiments.train_weak_score`.
> Then run the gate three ways:
> `PYTHONPATH=src python -m experiments.sensitivity_experiment --learned --ck-dir results/learned_score_weak/checkpoints --schedule two_piece --out-dir results/sensitivity_weak_twopiece`
> (weak sampler graded against its own 1,024-step run), and the same with `--truth-exact
> --out-dir results/sensitivity_weak_exacttruth` (graded against the exact score).
> Each takes a few minutes on a laptop CPU and is deterministic.

> [!WARNING]
> Development cases only; the final cases stay locked. 12 cases (4 geometries × 3 seeds),
> 5,000 starting points each. The weak network is defined in `train_weak_score.py`; the
> M5 ("regular") network is from `0_foundations/LEARNED_SCORE.md`.

## The question

`1_sensitivity/SENSITIVITY_LEARNED_SCORE.md` found that the accurate M5 network reproduces the
exact-score verdict almost exactly: the detector still does not pay for itself, because
M5's model error (0.1 to 0.3 pp) is too small to be a floor that more steps cannot fix.
We argued the detector's opening needs a model error large enough to be such a floor. So
here we train a **deliberately weak** network and test whether that opening appears. We
compare three scores, the exact formula, the regular M5 network, and the weak network,
and for the weak network we grade two ways: against its own 1,024-step run and against
the exact score.

## How the weak network is weakened

We weaken on four axes at once (`train_weak_score.py`), to push model error well above
step error:

| Knob | Regular (M5) | Weak |
|---|---|---|
| Hidden units | 128 | 8 |
| Depth (hidden layers) | 3 | 1 |
| Training steps | 20,000 | 1,500 |
| Training points | 6,000 | 300 |

It is still a working score, not a degenerate one: its 128-step output has spread
(standard deviation about 1.0 to 1.4 per coordinate) and is finite everywhere. It is just
badly biased.

## The model-error floor

We first measure the floor each score leaves at 1,024 steps, where discretization error
is negligible so what remains is model error. The number is the rare-region rate minus
the exact-score rate, averaged over the 12 cases.

| Score | Mean model-error floor at 1,024 steps |
|---|---|
| Regular (M5) | 0.23 pp |
| Weak | 13.06 pp |

The weak network over-produces the rare region by 13 pp even with effectively unlimited
steps. For example on `development_r0.02_s0.8_seed940` the true rare rate is 6.6%, the
exact sampler lands at 7.2%, and the weak sampler sits at 21.6% no matter how many steps
it takes. This is exactly the regime we wanted: a large floor that steps cannot remove.

> **Takeaway.** The weak network has a 13 pp model-error floor, 57 times M5's. If more
> steps cannot help here, this is where a detector should finally earn its cost.

## What "truth" means, and why we report two

The detector flags trajectories whose rare label is unreliable. "Unreliable" is defined
against a 1,024-step reference. With a weak network there are two different references,
and they answer different questions.

- **Self-truth** (grade against the weak sampler's own 1,024-step run). This measures the
  weak sampler's **discretization** error with its bias held fixed. It is the clean
  analogue of the earlier notes.
- **Exact-truth** (grade against the exact-score 1,024-step run). This measures the
  **full** error, model bias plus discretization, i.e. how wrong the fast weak sampler is
  about the real distribution.

Both matter. The detector targets discretization, so self-truth is its home turf;
exact-truth is what a user actually cares about.

## Short answer

- **Against self-truth, the detector ranks better than ever but still loses on cost.**
  The weak sampler's own discretization error is small (the weak 8-step walk disagrees
  with the weak 1,024-step walk on only 75 points, because both share the same bias). The
  sensitivity AUROC rises to 0.86 to 0.89, its best anywhere. But the longer plain run
  still wins at the gate's cost: 16.3 disagreements against 46.2 for the gate.
- **Against exact-truth, nothing works, including more steps.** The fast weak sampler is
  wrong on about 704 of 5,000 points, and that barely moves with budget: 8 steps give
  703.7 disagreements, 128 steps give 653.3, refine-all gives 660.8, the gate gives
  663.8. The error is a floor, as designed.
- **The detector cannot catch the model error.** Against exact-truth the sensitivity
  AUROC *falls* to 0.58 to 0.74, worse than for the exact score. The nudge test finds
  where the *sampler* is uncertain, not where the *model* is biased, and with a weak
  network those are different places.
- **So the weak network does not give the detector a win.** It makes the detector a
  better ranker of discretization mistakes, but the error that now dominates is model
  bias, which the detector does not see and which more steps do not fix.

> **Takeaway.** A large model-error floor does not rescue the detector. It changes the
> failure from "steps are cheap, so scoring is wasted" to "nothing in this toolbox helps,
> because the error is model bias that neither steps nor a sampler-side detector can
> touch."

## The three-way comparison (`two_piece`, at the gate's cost)

Disagreements against the stated truth, means over 12 cases, out of 5,000. The gate is at
$\tau = 0.25$. "Longer plain run" is the no-detector baseline at the gate's cost.

| Score / truth | Fast 8 steps | 128 steps | Redo all | Gate | Longer plain run | Peak sens AUROC |
|---|---|---|---|---|---|---|
| Exact | 227.7 | 7.1 | 103.2 | 115.7 | **67.0** | 0.79 |
| Regular (M5), self-truth | 227.2 | 6.8 | 104.6 | 116.7 | **65.8** | 0.79 |
| Weak, self-truth | 75.1 | 5.1 | 43.7 | 46.2 | **16.3** | 0.89 |
| Weak, exact-truth | 703.7 | 653.3 | 660.8 | 663.8 | 660.8 | 0.74 |

Read the rows:

- **Exact and M5 self-truth are twins.** As `1_sensitivity/SENSITIVITY_LEARNED_SCORE.md` already showed,
  an accurate network behaves like the exact score. The longer plain run wins (67, 66).
- **Weak self-truth has smaller numbers but the same ordering.** Because the weak sampler
  agrees with its own careful run, there are few discretization mistakes to begin with
  (75 at 8 steps). The detector ranks them well (AUROC 0.89) and still loses to the plain
  run (16.3 vs 46.2). Fixing discretization is easy here; it is just not what is wrong.
- **Weak exact-truth is flat and large.** Every strategy sits near 660, and even 128 steps
  only gets from 704 to 653. There is no column that helps, because the error is the 13 pp
  model floor, not discretization.

## Why the detector's AUROC moves in opposite directions

The sensitivity score nudges a half-finished point and asks whether its final label
flips. That detects points sitting on the sampler's decision seam, i.e. **discretization**
ambiguity.

- Against **self-truth**, "spurious" is exactly a discretization flip, so the score is
  measuring the right thing and scores its best (0.89) on the weak sampler, whose seam is
  sharp.
- Against **exact-truth**, "spurious" is mostly the weak model placing mass in the wrong
  region regardless of steps. A point can be perfectly stable under nudging (low
  sensitivity) and still be wrong, because the whole trajectory is biased. So the score
  and the error decouple, and the AUROC falls to 0.58 to 0.74.

This is the crux: the detector is a **sampler-side** tool, and the weak network's problem
is **model-side**. No amount of trajectory sensitivity reveals a bias baked into the
score field itself.

## What this does and does not show

- **Shown (development only).** A large model-error floor (13 pp) does not give the
  early-warning detector a win. Against the sampler's own reference it ranks better than
  ever (AUROC 0.89) but still loses to a longer plain run on cost; against the exact truth
  nothing in the toolbox helps, because the dominant error is model bias.
- **Shown.** More steps cannot fix model error: on the weak network, exact-truth error
  falls only from 704 to 653 disagreements between 8 and 128 steps. This is the "steps
  cannot save you" regime we predicted, and it sinks the plain-run baseline too, not just
  the detector.
- **The honest reading of the whole sensitivity line.** The detector is a good ranker of
  discretization mistakes in every setting (AUROC 0.67 to 0.89). It never pays for itself,
  for two different reasons depending on the regime: with a good score, steps are cheap so
  scoring is wasted; with a bad score, the error is model bias that a sampler-side detector
  cannot see.
- **Not tested: a model-side detector.** The natural next idea is a signal that targets
  model bias rather than sampler sensitivity, for example the minority score (a
  noise-then-denoise reconstruction gap) from the literature review, which flags where the
  learned density is untrustworthy. That is the tool the weak-network regime actually calls
  for, and it needs no known rare region, so it also addresses the real-data gap.
- **Not tested: a middle network.** We jumped from 0.23 pp (M5) to 13 pp (weak). A network
  tuned to a 1 to 3 pp floor, comparable to step error, would show whether there is any
  crossover band where the detector helps before model bias takes over. The two endpoints
  both say no; the middle is untested.

## Reproducibility

Python 3.7.9, torch 1.13.1+cpu, numpy 1.21.6, CPU float64 for the sampler and exact score;
networks run in float32 with output cast to the sampler's dtype. Weak checkpoints in
`results/learned_score_weak/checkpoints/` (one per case, seeded by the case seed). Every
number is a mean over the 12 development cases; AUROC intervals are 100-sample bootstraps.
Full per-case output in `results/sensitivity_weak_twopiece/` and
`results/sensitivity_weak_exacttruth/`.
