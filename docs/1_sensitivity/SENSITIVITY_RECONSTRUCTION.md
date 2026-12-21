# Reconstruction-based detectors, and the detector taxonomy (3a + 3b)

> [!NOTE]
> Regenerate with
> `PYTHONPATH=src python -m experiments.sensitivity_experiment --learned --ck-dir results/learned_score_weak/checkpoints --schedule two_piece --truth-exact --out-dir results/sensitivity_taxonomy`.
> The two new signals appear in the AUROC table as `bias_residual` (3a) and `minority` (3b),
> alongside `sens_cheap` (point-side) and `sens_weight` (weight-side). A few minutes on a
> laptop CPU, deterministic.

> [!WARNING]
> Development cases only. 12 cases (4 geometries × 3 seeds), 5,000 starting points each.
> The weak network is from `train_weak_score.py`. Graded against the exact-score 1,024-step
> run (exact truth). `bias_residual` and `minority` run only for a learned score.

## The question and what is new here

`1_sensitivity/SENSITIVITY_MODEL_SIDE.md` showed that perturbing the weights measures the learned
score's *variance*, not its *bias*, so it cannot catch a confidently-wrong model. The
family that does target bias compares the model to the data or to its own consistency
across the noise axis, rather than to a perturbed copy of itself. We add two such signals:

- **3a, bias residual (toy-only yardstick).** The distance between the learned denoiser
  and the exact denoiser at the same point, $$ \lVert \hat x_0^{\theta} - \hat x_0^{\star}
  \rVert $$. This is the ground-truth local model bias. It needs the exact score, so it is
  not deployable; it is the yardstick that tells us what the bias actually is.
- **3b, minority score (double-Tweedie).** The published Um & Ye (ECCV 2024) metric:
  denoise to $\hat x_0$, re-noise to a lighter level, denoise again, measure the drift. It
  uses only the learned model, so it needs no exact score and no rare label.

We are explicit about novelty. The minority score is not ours, and 3a is just measuring
known error. The contribution is not a new detector; it is the **exact-score validation**
of what each kind of detector can and cannot see, which the original minority-score papers
cannot do because they lack a ground-truth bias map. This note completes a taxonomy:
point-side sensitivity, weight-side sensitivity, and reconstruction-side signals, each
checked against the true error on the same cases.

## The Tweedie primitive

Every signal here is built from one cheap step. The learned score gives the posterior-mean
denoiser for free:

$$\hat x_0(x, v) = x + v\, s_\theta(x, v).$$

We verified this numerically: at noise variance $v = 2$, Tweedie pulls noisy points from a
mean distance of 1.77 back to 0.83 from the clean point, and the pulled points cluster
toward the common blobs, the majority-pull effect the minority score is built to detect.
3a compares this denoiser to the exact one; 3b applies it twice around a re-noising step.

## Short answer

- **Both bias-based signals rank spurious rare labels the wrong way.** Against exact truth,
  3a scores AUROC 0.25 to 0.58 and 3b scores 0.39 to 0.46, both below the 0.5 coin-flip
  line at most checkpoints. The point-side score still leads at 0.58 to 0.74.
- **This holds even for the ground-truth bias map (3a).** It is not a detector weakness.
  The exact model bias is genuinely *anti-correlated* with the spurious-rare label on this
  task, so no bias signal, however perfect, can rank this label correctly.
- **The reason is a clean mechanism.** A spurious rare point is a common-blob sample the
  weak sampler wrongly pushed into the rare wedge. Those points sit in a region the model
  thinks is high density, so their bias and minority scores are *low*. The genuine rares
  are the true low-density points, so their scores are *high*. The signal correctly finds
  low-density points; "low density" and "spurious rare" are opposite here.
- **So the minority score does not detect this error, and we can say exactly why.** It
  targets the under-production axis (majority pull away from low density), while a
  spurious rare label is an over-production error (mass pushed into the rare region). The
  two point in opposite directions.

> **Takeaway.** Reconstruction-based bias detectors answer "is this point in a region the
> model fits badly?" On the weak network the spurious rare labels are not in such regions,
> they are displaced high-density points, so even a perfect bias map ranks them backwards.
> The detector is not wrong; it is answering a different question than the one the
> rare-rate error poses.

## The full taxonomy (weak network, `two_piece`, exact truth)

Mean AUROC within the fast-rare group over the 12 cases, for predicting a label spurious
against the exact-score 1,024-step run. Parentheses count cases whose 95% bootstrap
interval clears 0.5, out of 12.

| $v_0$ | point-side (`sens_cheap`) | weight-side (`sens_weight`) | 3a bias residual | 3b minority |
|---|---|---|---|---|
| 10.6 | 0.737 (12/12) | 0.609 (12/12) | 0.246 (0/12) | 0.387 (0/12) |
| 6.2 | 0.715 (12/12) | 0.570 (12/12) | 0.246 (0/12) | 0.395 (0/12) |
| 3.1 | 0.691 (12/12) | 0.571 (12/12) | 0.284 (0/12) | 0.395 (0/12) |
| 1.0 | 0.641 (12/12) | 0.576 (12/12) | 0.444 (3/12) | 0.426 (0/12) |
| 0.6 | 0.626 (12/12) | 0.542 (12/12) | 0.425 (1/12) | 0.432 (0/12) |
| 0.2 | 0.603 (12/12) | 0.531 (12/12) | 0.510 (3/12) | 0.438 (0/12) |
| 0.1 | 0.580 (12/12) | 0.513 (11/12) | 0.584 (8/12) | 0.456 (0/12) |

Read the columns:

- **Point-side leads everywhere** (0.58 to 0.74). It detects where a trajectory is unstable
  under a position nudge, i.e. discretization ambiguity, which still correlates with the
  spurious label even when model bias dominates the magnitude of the error.
- **Weight-side is a weaker version of the same thing** (0.51 to 0.61): variance in the
  learned score, as `1_sensitivity/SENSITIVITY_MODEL_SIDE.md` established.
- **3a and 3b sit below 0.5** at almost every checkpoint. 3a creeps above 0.5 only at the
  lowest noise ($v_0 = 0.1$, 0.584), where the denoiser barely moves and the bias residual
  starts to coincide with trajectory position.

## Why even the ground-truth bias ranks backwards

This is the crux, so we show it directly. Within the fast-rare group, split by whether the
exact truth calls the point genuinely rare or spurious, means over all 12 cases at the
checkpoint $v_0 = 1.0$:

| Group | Count | Mean 3a bias | Mean 3b minority |
|---|---|---|---|
| Genuine rares (exact truth agrees) | 4,414 | 0.890 | 0.666 |
| Spurious fakes (exact truth disagrees) | 8,146 | 0.703 | 0.581 |

The genuine rares have *higher* bias and minority scores than the fakes. The signal is
doing its job, flagging the genuinely low-density points, which are the true rares. But the
task is to flag the *fakes*, and the fakes are displaced common-blob points living in
high-density territory. So ranking by bias puts the true rares on top and the fakes on the
bottom, which is exactly backwards for this label, hence AUROC below 0.5.

## The taxonomy, in one place

Pulling together this note and the two before it, each detector answers a different
question, and the exact score lets us say which one each actually sees.

| Detector | Perturbs / compares | Sees | AUROC vs exact truth (weak net) |
|---|---|---|---|
| Point-side sensitivity | the point $x$ | discretization instability | 0.58 to 0.74 |
| Weight-side sensitivity | the weights $\theta$ | learned-score variance | 0.51 to 0.61 |
| 3a bias residual | learned vs exact denoiser | true model bias (low density) | 0.25 to 0.58 (backwards) |
| 3b minority score | model vs itself across noise | model bias (low density) | 0.39 to 0.46 (backwards) |

The two sensitivity scores track the sampler's own uncertainty and are positively but
weakly predictive. The two reconstruction scores track model bias and are *negatively*
predictive, because on this problem the quantity they measure (low-density-ness) is
opposite to the quantity we want (spurious over-production into the rare wedge).

## What this does and does not show

- **Shown (development only).** A reconstruction-based bias detector (the minority score)
  does not detect the weak network's spurious-rare errors, and neither does a perfect
  ground-truth bias map. Both rank the label backwards, because the errors are
  over-production of a high-density-looking region, while these signals flag low density.
- **Shown, with novelty.** The exact score lets us separate the detector's correctness
  from the task's structure. The minority score is working as designed; the mismatch is
  that model bias (under-production of true low-density points) and the spurious rare label
  (over-production into the rare wedge) are opposite error signs. No prior minority-score
  work can show this, because it lacks a ground-truth bias map to compare against.
- **The taxonomy is complete for this regime.** Point and weight sensitivity catch
  sampler-side error; reconstruction signals catch model-side low density. Neither family
  cleanly catches "spurious rare label" on the weak network, for opposite reasons, so the
  honest verdict is that this particular label is not what either detector family is built
  to find.
- **This is exactly the two-axis question in miniature.** The note's result, that the
  bias signal and the rare-label error have opposite sign, is the over- versus
  under-production confound the literature review flags as open. Measuring it properly,
  by sweeping step count (discretization) against score strength (model bias)
  independently and asking where the two detectors disagree, is the natural next study and
  the one with a genuine contribution beyond reproducing the minority score.
- **Not tested: the sign-corrected minority score.** One could flip the minority score and
  ask whether $-\text{minority}$ predicts spurious labels. It would score about 0.55 to
  0.61 (one minus the table), below the point-side score, and choosing the sign after
  seeing the labels is the freeze-violation the project warns against, so we do not claim
  it.

## Reproducibility

Python 3.7.9, torch 1.13.1+cpu, numpy 1.21.6, CPU float64 for the sampler and exact score;
the network runs in float32. 3a compares the learned denoiser to a `GaussianMixture` built
from the exact case parameters. 3b re-noises at $s = v_0/4$ (floored at $10^{-3}$) with a
case-seeded generator. Tweedie uses $\hat x_0 = x + v\,s(x,v)$. Every AUROC is a mean over
the 12 development cases with 100-sample bootstrap intervals. Full per-case output in
`results/sensitivity_taxonomy/`.
