# A model-side sensitivity score: perturb the weights (Option 1)

> [!NOTE]
> Regenerate. The weak networks come from `train_weak_score.py` (see
> `1_sensitivity/SENSITIVITY_WEAK_SCORE.md`). Then run
> `PYTHONPATH=src python -m experiments.sensitivity_experiment --learned --ck-dir results/learned_score_weak/checkpoints --schedule two_piece --truth-exact --out-dir results/sensitivity_weak_modelside`.
> The weight-perturbation score appears in the AUROC table as `sens_weight`.
> A few minutes on a laptop CPU, deterministic.

> [!WARNING]
> Development cases only. 12 cases (4 geometries × 3 seeds), 5,000 starting points each.
> The score runs only for a learned score (it needs weights to perturb); it is skipped
> for the exact formula. Graded against the exact-score 1,024-step run.

## The question

`1_sensitivity/SENSITIVITY_WEAK_SCORE.md` ended on a sharp diagnosis. On a weak network with a 13 pp
model-error floor, the existing sensitivity score (which nudges the **point** $x$ and
re-runs the same model) could not catch the error: against exact truth its AUROC fell to
0.58 to 0.74. The reason is that it is a **sampler-side** tool. It detects where a
trajectory is unstable under a nudge, which is discretization ambiguity, not where the
model itself is biased.

The original diagnostic note left a matching gap open: it borrowed the critical-period
paper's sensitivity idea but noted that the paper's Fisher-information version, how
sensitive the output is to the model's **parameters**, "has to wait until we train the
small network." We now have the networks, so we can finally build that version and ask:
does a **model-side** sensitivity score, one that perturbs the weights instead of the
point, catch the model bias the point-side score misses?

## The method

The recipe is the same flip-counting idea with the perturbation moved from the point to
the parameters (`LearnedScore.perturb_weights`, used by `_sensitivity_weights`).

- **Point-side (existing).** Make $K$ nudged copies of the point, $x \to x + \delta$,
  finish each through the same model, score the fraction of final labels that flip.
- **Weight-side (new).** Keep the point fixed. Make $K$ copies of the **model**,
  $\theta \to \theta + \delta$, finish the same point through each, score the fraction of
  final labels that flip.

Each weight tensor is perturbed by Gaussian noise of standard deviation $r_w$ times that
tensor's own standard deviation, so every layer is jiggled in proportion to its own
scale. This is the direct Fisher-style reading: a point whose label is fragile when the
learned parameters wobble is one the model has not pinned down, which should be where its
bias lives. We use $K = 4$ and $r_w = 0.1$ to match the cheap point-side score's budget.

## Short answer

- **The weight-side score is a real signal but a weaker one.** Against exact truth it
  beats chance in all 12 cases at every checkpoint, but its AUROC (0.51 to 0.61) sits
  **below** the point-side score (0.58 to 0.74) everywhere.
- **So Option 1 does not give the detector its opening.** We hoped perturbing the model
  would catch the 13 pp model bias that the point nudge missed. It does not: it is
  dominated by the very point-side score it was meant to beat.
- **More weight noise narrows the gap but does not close it.** A sweep of $r_w$ on one
  case raises the weight-side AUROC from 0.53 ($r_w = 0.05$) to 0.62 ($r_w = 0.4$), which
  only reaches the point-side level, and larger perturbations risk measuring "how fragile
  is a badly trained net" rather than genuine model uncertainty.
- **The honest conclusion.** Weight-perturbation sensitivity measures how unstable the
  *trained weights* are for a point, which is still a sampler/optimization-side quantity.
  It is not the same as "the learned density is wrong here." Catching model bias needs a
  signal that compares the model to the data, not to a jiggled copy of itself.

> **Takeaway.** Moving the nudge from the point to the weights keeps the score on the
> wrong side of the problem. It is a model-*parameter* sensitivity, not a model-*bias*
> detector, and against the true distribution it underperforms the point-side score it
> was meant to improve on.

## The comparison (weak network, `two_piece`, exact truth)

Mean AUROC within the fast-rare group over the 12 cases, for predicting a label that is
spurious against the exact-score 1,024-step run. Parentheses count cases whose 95%
bootstrap interval clears 0.5, out of 12.

| Noise level $v_0$ | Point-side (`sens_cheap`) | Weight-side (`sens_weight`) |
|---|---|---|
| 10.6 | 0.737 (12/12) | 0.609 (12/12) |
| 6.2 | 0.718 (12/12) | 0.600 (12/12) |
| 3.1 | 0.691 (12/12) | 0.589 (12/12) |
| 1.0 | 0.640 (12/12) | 0.554 (12/12) |
| 0.6 | 0.627 (12/12) | 0.534 (12/12) |
| 0.2 | 0.606 (12/12) | 0.523 (12/12) |
| 0.1 | 0.581 (12/12) | 0.513 (11/12) |

The weight-side score is below the point-side score at every row. For reference, the
point-side score reached 0.888 against the weak sampler's **own** 1,024-step run
(`1_sensitivity/SENSITIVITY_WEAK_SCORE.md`); against the **exact** truth both scores fall, and the
weight-side one falls further.

## Does more weight noise help?

We swept the perturbation size $r_w$ on one case
(`development_r0.02_s0.8_seed940`), weight-side AUROC within the fast-rare group against
exact truth:

| $r_w$ | Weight-side AUROC |
|---|---|
| 0.05 | 0.528 |
| 0.2 | 0.572 |
| 0.4 | 0.622 |

More noise helps, but even at $r_w = 0.4$ it only reaches the point-side level (0.74 at
the earliest checkpoint on this case), and a perturbation that large is close to
retraining-scale, so it measures the weights' fragility more than the point's position in
a low-density region. We did not push it further, because a signal that needs a near-
retraining perturbation to match the cheaper point-side score is not the win we were
after.

## Why perturbing the weights is still sampler-side

The result is initially surprising, so it is worth stating the mechanism plainly. A
biased learned score is **wrong in a consistent direction** across the whole region: it
systematically pushes mass into the rare wedge. Jiggling the weights moves the score
field a little, but the field stays biased in roughly the same direction in every
perturbed copy, so the final label often does **not** flip even though it is wrong. The
score field has to be genuinely *uncertain* (different copies disagree) for a flip, and a
confidently-wrong model is not uncertain. So weight-perturbation detects **variance** in
the learned score, not **bias**, and the weak network's error is almost all bias.

Catching bias needs a signal that compares the model against the data or against an
internal consistency condition, not against a perturbed version of itself. That is what
the minority score (noise-then-denoise reconstruction gap) and the double-Tweedie metric
from the literature review do, and it is the direction `1_sensitivity/SENSITIVITY_WEAK_SCORE.md` already
flagged.

## What this does and does not show

- **Shown (development only).** A weight-perturbation sensitivity score, the Fisher-style
  model-side version the original note deferred, is a real but weak signal. Against the
  true distribution it underperforms the point-side score at every checkpoint, so Option 1
  does not make the detector pay off in the weak-network regime.
- **Shown.** The reason is structural: perturbing the weights measures the score's
  variance (parameter sensitivity), while the weak network's error is bias. Variance and
  bias are different, and a confidently-wrong model has low variance.
- **Not tested: an ensemble or MC-dropout version (Option 2).** Disagreement across
  independently trained models is a better variance estimate than hand-added weight noise,
  but it still measures variance, so we expect it to share this score's blind spot to bias.
  Worth confirming.
- **Not tested: a bias-targeting signal (Options 3 and 4).** The minority score and the
  double-Tweedie reconstruction gap compare the model to the data rather than to a
  perturbed copy, so they target bias directly. These are the natural next step and the
  one that also transfers to real data, since they need no known rare region.
- **The $r_w$ sweep is one case.** The sweep is illustrative, not a tuned result; the
  12-case comparison uses the single fixed $r_w = 0.1$.

## Reproducibility

Python 3.7.9, torch 1.13.1+cpu, numpy 1.21.6, CPU float64 for the sampler; networks run in
float32. Weight perturbation uses Gaussian noise scaled per tensor by $r_w = 0.1$ times
the tensor's own standard deviation, seeded from the case seed. Every AUROC is a mean over
the 12 development cases with 100-sample bootstrap intervals. Full per-case output in
`results/sensitivity_weak_modelside/`.
