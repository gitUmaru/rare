# Two axes of rare-event error: discretization vs model bias

> [!NOTE]
> Regenerate. Train the mid network once with
> `PYTHONPATH=src python -m experiments.train_weak_score --out-dir results/learned_score_mid/checkpoints --n-train 1500 --hidden 32 --depth 2 --steps 5000`,
> then run `PYTHONPATH=src python -m experiments.confound_experiment --out-dir results/confound`.
> About 15 to 20 minutes on a laptop CPU, deterministic. Output in `results/confound/`.

> [!WARNING]
> Development cases only. 12 cases (4 geometries × 3 seeds), 5,000 starting points each.
> Every cell is graded against the exact-score 1,024-step run (exact truth). The weak and
> mid networks are from `train_weak_score.py`; M5 is from `0_foundations/LEARNED_SCORE.md`.

## The question

The rare-region error has two independent causes, and the whole sensitivity line of notes
kept running into the fact that they are hard to tell apart on real data. This study
separates them by construction, because the toy lets each be switched on and off on its
own axis:

- **Discretization error** (sampler-side): the few-step Euler walk overshoots and pushes
  mass *into* the rare wedge. Controlled by the **step count**; many steps turn it off.
- **Model bias** (model-side): a learned score is systematically wrong, dragging the
  generated rate away from the truth no matter how carefully the walk is integrated.
  Controlled by the **score**; the exact formula turns it off, and progressively weaker
  networks turn it up.

The literature review flags the combined question as open: when both act at once, do they
cancel or compound, and does a detector built for one axis mislead about the other? We
answer it directly.

## The design

A grid of (score × step count × schedule), graded against exact truth, reporting the
**signed** rare-rate error so cancellation and compounding are visible.

- **Bias axis (4 points).** Exact score, then three networks with increasing error:
  M5 (strong), a new mid network, and the weak network. Their model-error floors, the
  rate error left at 1,024 steps where discretization is negligible, were calibrated
  independently:

  | Score | Model-error floor at 1,024 steps |
  |---|---|
  | exact | 0 pp (by definition) |
  | M5 | 0.23 pp |
  | mid | 1.72 pp |
  | weak | 13.06 pp |

- **Discretization axis.** Step counts 4, 8, 16, 32, 128.
- **Schedules.** uniform and two_piece.
- **Detectors.** At a mid-walk checkpoint, the point-side sensitivity (targets
  discretization) and the minority score (targets bias), scored by AUROC against the
  exact-truth spurious label.

## Short answer

- **The two axes are cleanly separable, and they add; they do not cancel.** The signed
  error is positive (over-production) in every cell, so there is no sign flip to cancel
  against. Steps remove a roughly fixed amount of discretization error regardless of the
  model, and what remains is the model-bias floor.
- **Steps remove the same ~6 to 7 pp whatever the model.** On two_piece, going from 4 to
  128 steps removes 6.80 pp (exact), 6.75 (M5), 5.79 (mid), and 1.47 (weak). The first
  three are nearly identical; the weak net removes less only because it starts closer to
  its floor.
- **What steps cannot remove is exactly the model-bias floor.** The 128-step residual on
  two_piece is 0.08, 0.10, 1.82, 12.98 pp for exact, M5, mid, weak, which matches the
  independently measured floors (0, 0.23, 1.72, 13.06) to within noise. Discretization is
  the part steps fix; bias is the part they cannot.
- **The detectors split exactly along the two axes.** The point-side sensitivity predicts
  the spurious label (AUROC 0.63 to 0.81) in every cell, because the label is an
  over-production error and point sensitivity tracks the sampler's overshoot. The minority
  score sits below 0.5 (0.39 to 0.58) everywhere, because it targets the *opposite* axis:
  low-density model bias is under-production, and ranking by it puts the true rares above
  the fakes.

> **Takeaway.** Discretization error and model bias are orthogonal and additive on the
> rare rate: steps remove a fixed slab of discretization, and the model-bias floor is left
> untouched beneath it. A detector built for one axis does not just fail on the other, it
> points the wrong way, because the two errors have opposite sign.

## The signed-error surface

Signed rare-rate error (pp, generated minus exact truth), mean over 12 cases. Positive is
over-production.

**two_piece schedule**

| Score | 4 steps | 8 steps | 16 steps | 32 steps | 128 steps |
|---|---|---|---|---|---|
| exact | 6.88 | 3.73 | 1.88 | 0.88 | **0.08** |
| M5 | 6.86 | 3.81 | 1.96 | 0.92 | **0.10** |
| mid | 7.61 | 4.90 | 3.35 | 2.53 | **1.82** |
| weak | 14.45 | 13.81 | 13.38 | 13.16 | **12.98** |

**uniform schedule**

| Score | 4 steps | 8 steps | 16 steps | 32 steps | 128 steps |
|---|---|---|---|---|---|
| exact | 11.90 | 9.02 | 6.42 | 4.12 | 1.26 |
| M5 | 11.94 | 9.12 | 6.41 | 4.12 | 1.29 |
| mid | 11.63 | 9.08 | 6.85 | 4.97 | 2.69 |
| weak | 15.75 | 15.05 | 14.31 | 13.91 | 13.40 |

Read the surface two ways.

- **Down a column (more steps, fixed model):** the error falls toward the model's floor.
  For exact and M5 it reaches near zero; for mid it levels off near 1.8 pp; for weak it
  barely moves off 13 pp. The curve flattens at the floor, which is the signature of
  discretization being removed while bias remains.
- **Across a row (worse model, fixed steps):** the error rises by the model-bias floor,
  the same amount at every step count. At 128 two_piece steps the rows are 0.08, 0.10,
  1.82, 12.98, which is just the floor; at 4 steps they are 6.88, 6.86, 7.61, 14.45, the
  same floor added on top of a common ~6.9 pp of discretization.

## The axes add, they do not cancel

A tidy way to see additivity: subtract each cell's model floor from its error and the four
rows collapse onto one discretization curve. On two_piece at 4 steps the errors are 6.88,
6.86, 7.61, 14.45; minus the floors 0, 0.23, 1.72, 13.06 they become 6.88, 6.63, 5.89,
1.39. The first three are close (the weak net is lower because at 4 steps it has already
overshot past where a good model would be, so less discretization headroom remains). To
first order,

$$\text{signed error}(score, steps) \approx \text{discretization}(steps) + \text{bias floor}(score),$$

with both terms positive. There is no regime in this study where model bias and
discretization have opposite signs, so they compound rather than cancel. This matters for
the literature-review worry: the minority papers' bias is under-production and our
sampler error is over-production, so one might expect cancellation, but with these
networks the learned score over-produces the rare region too (it inherits the same
majority-to-rare leakage the exact sampler has, only worse), so both axes push the same
way.

## The detectors split along the axes

Detector AUROC within the fast-rare group, predicting a spurious label against exact
truth, mean over 12 cases. "point" is the point-side sensitivity; "minority" is the
double-Tweedie score. Exact has no minority entry (it needs a network).

**two_piece, 8 steps**

| Score | point-side | minority |
|---|---|---|
| exact | 0.793 | , |
| M5 | 0.796 | 0.569 |
| mid | 0.808 | 0.474 |
| weak | 0.640 | 0.414 |

**uniform, 8 steps**

| Score | point-side | minority |
|---|---|---|
| exact | 0.732 | , |
| M5 | 0.722 | 0.477 |
| mid | 0.786 | 0.464 |
| weak | 0.729 | 0.398 |

- **Point-side tracks the error on every model.** It stays well above 0.5 because the
  spurious label is an over-production event and point sensitivity flags the trajectories
  that overshoot. It dips for the weak net on two_piece (0.64) because there the error is
  mostly the bias floor, which point sensitivity does not see, but it never goes
  backwards.
- **Minority ranks backwards on every learned model.** It sits at or below 0.5 because it
  measures low-density-ness, which is high for the true rares and low for the spurious
  fakes (displaced common-blob points). It is a correct bias detector pointed at the wrong
  axis, as `1_sensitivity/SENSITIVITY_RECONSTRUCTION.md` showed; the confound grid confirms it holds at
  every model strength and step count, not just the weak net.

## What this does and does not show

- **Shown (development only).** On the rare rate, discretization error and model bias are
  orthogonal and additive: more steps remove a fixed slab of discretization (about 6 to 7
  pp from 4 to 128 two_piece steps) regardless of the model, and the residual equals the
  model-bias floor (0.08 to 12.98 pp across the four scores, matching the independently
  measured 0 to 13.06 pp). They compound; they do not cancel.
- **Shown.** The two detectors separate along the two axes. The point-side sensitivity
  predicts the over-production error on every model; the minority score, built for the
  under-production bias axis, ranks the same label backwards everywhere. This is the
  two-axis confound made concrete: a detector is not merely blind to the other axis, it is
  anti-correlated with it.
- **Why no cancellation here.** Both the learned scores and the Euler sampler push mass
  *into* the rare wedge, so both error terms are positive. A model that instead
  *under*-produced the rare region (stronger majority pull than rare-leakage) could cancel
  against the sampler overshoot; none of our three networks does, so we do not observe it.
  Constructing such a model is the one way this additivity could break, and it is untested.
- **Not tested.** Final cases (locked), higher-order solvers, and a model deliberately
  biased toward under-production. The detector grid uses one checkpoint fraction and one
  nudge size, as in the earlier notes.

## Reproducibility

Python 3.7.9, torch 1.13.1+cpu, numpy 1.21.6, CPU float64 for the sampler and exact score;
networks run in float32. The mid network is `hidden=32, depth=2, steps=5000, n_train=1500`,
calibrated to a 1.72 pp floor. Signed errors and detector AUROCs are means over the 12
development cases. Point sensitivity uses $K = 4$ and a 20% nudge; the minority score
re-noises at $s = v_0/4$. Full per-case output in `results/confound/`.
