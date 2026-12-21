# Two consequences of the decomposition: a safe-budget rule and a cancellation regime

> [!NOTE]
> Regenerate. `PYTHONPATH=src python -m experiments.safe_budget` writes `results/safe_budget/`;
> `PYTHONPATH=src python -m experiments.cancellation` writes `results/cancellation/` and the
> figure. Both run on CPU in a few minutes and are deterministic.

> [!WARNING]
> Development cases only. The safe-budget predictor is validated on held-out Gaussian cases;
> the cancellation model is a deliberately biased exact-score mixture, not a learned network.
> Both are demonstrations of what the two-axis decomposition implies, not full studies.

## The starting point

Earlier notes established that the signed rare-rate error decomposes as

$$\text{error}(\text{score}, N) = D(N) + \text{floor}(\text{score}),$$

with the discretization curve $D(N)$ model-independent and the model-bias floor set by the
score (`1_sensitivity/CONFOUND_TWO_AXIS.md`, `2_generalization/MNIST_ADDITIVITY.md`). That is a description. This note turns
it into two things a description alone is not: a **predictor you can use without ground truth**,
and a **surprising failure mode it explains**.

## Part 1: a safe-budget rule that needs no true rare rate

### The idea

$D(N)$ is model-independent, so a sampler's gap between its rate at $N$ steps and its own
converged rate is $D(N)$, regardless of the model or the (unknown) true rare rate. If we know
the *shape* of $D(N)$ from any reference model, and we read one case's own discretization
*scale* from a cheap pilot, we can predict the smallest budget at which that case's rate has
settled, using only the case's own sampler outputs.

### The protocol (all ground-truth-free)

- Fit $D(N)$ once on a reference half of the Gaussian cases, as the mean of
  $\text{rate}(N) - \text{rate}(256)$.
- Normalise it to a shape $\hat D(N) = D(N)/D(8)$, which is model- and difficulty-independent.
- For a held-out case, read its discretization scale from one pilot pair,
  $\text{scale} = (\text{rate}(8) - \text{rate}(16)) / (\hat D(8) - \hat D(16))$, using only
  that case's rates at 8 and 16 steps.
- Predict the safe budget as the smallest $N$ with $|\text{scale}\cdot\hat D(N)| \le 0.5$ pp.
- Validate against the case's *actual* safe budget, the smallest $N$ beyond which its rate
  stays within 0.5 pp of its 256-step rate (its own rates only, still no true rare rate).

### The result

The fitted discretization shape (relative to 8 steps):

| $N$ | 4 | 8 | 16 | 32 | 64 | 128 | 256 |
|---|---|---|---|---|---|---|---|
| $\hat D(N)$ | 1.71 | 1.00 | 0.52 | 0.25 | 0.11 | 0.04 | 0.00 |

Validation on the 12 held-out cases:

| Predictor | Safe ($\ge$ actual) | Exact | Within one budget tier |
|---|---|---|---|
| Global fixed $N^\*=64$ | 8 / 12 | 3 / 12 | , |
| **Per-case scaled (one pilot pair)** | **11 / 12** | **9 / 12** | **12 / 12** |

The per-case predictor is exact in 9 of 12 and never off by more than one budget tier, using
only the model-independent curve shape plus a two-point pilot. It correctly asks for 128 steps
on the hard overlapping cases and 16 on the easy ones, where the single global budget fails.
The one case where it under-predicts is off by a single tier (64 predicted vs 128 actual).

> **Takeaway.** The decomposition gives a usable rule: measure the discretization shape once,
> read a new case's scale from a cheap pilot, and predict its safe budget with no knowledge of
> the true rare rate. This is the thing Zhang et al.'s setting cannot provide, because they
> cannot isolate $D(N)$ from model bias.

Honest limits: "safe" here means "converged to the model's own answer", not "correct", so on a
biased model the rule tells you when the rate stops changing, not when it is right. That is the
correct and only ground-truth-free guarantee, and it is exactly what Part 2 shows matters.

## Part 2: cancellation, a sampler that is right for the wrong reasons

### The prediction

If $D(N) > 0$ (few steps over-produce) and a model's floor is *negative* (it under-produces the
rare region, a majority pull of the kind the minority-sample literature describes), then the
decomposition forces a zero crossing: at the budget where $D(N) + \text{floor} = 0$, the fast
sampler hits the true rare rate **exactly**, while being wrong at every other budget. All our
learned models had positive floors, so we never saw this; here we construct it.

### The construction

We bias the exact-score mixture by shrinking the rare component's weight by a factor `bias`
(renormalising the two common weights up), a deliberate under-production. The data, and so the
true rare rate, are unchanged; only the sampler's score is biased.

### The result

![Signed error vs steps for three rare-weight biases: the unbiased curve decays to zero and stays positive, while the under-producing curves cross zero and go negative, with the crossing budget moving earlier as the bias grows.](../../figures/cancellation.png)

Signed rare-rate error (pp), mean over the three overlapping `r0.02_s0.8` seeds:

| Bias | 4 | 8 | 16 | 32 | 64 | 128 | 256 | 512 (floor) |
|---|---|---|---|---|---|---|---|---|
| 1.00 (unbiased) | 11.88 | 7.22 | 4.06 | 2.17 | 0.99 | 0.45 | 0.21 | +0.11 |
| 0.50 | 11.52 | 6.56 | 3.22 | 1.28 | 0.21 | −0.43 | −0.73 | −0.91 |
| 0.25 | 11.39 | 6.15 | 2.82 | 0.79 | −0.29 | −0.89 | −1.21 | −1.34 |

- **The unbiased model** (floor +0.11) decays monotonically to zero and never crosses, the
  familiar case.
- **The under-producing models cross zero.** At bias 0.5 (floor −0.91 pp) the error crosses
  zero between 64 and 128 steps; at bias 0.25 (floor −1.34 pp) it crosses between 32 and 64.
  At the crossing budget the fast, biased sampler reports the true rare rate exactly, for the
  wrong reasons: its over-production from rushing precisely offsets its model under-production.
- **The crossing moves predictably.** A more negative floor crosses earlier, because less
  discretization over-production is needed to cancel it, exactly as $D(N) = -\text{floor}$
  predicts.

> **Takeaway.** Fast plus biased can look better than slow plus biased. A biased sampler can
> hit the right rare rate at one budget and be wrong at every other, and the two-axis
> decomposition says exactly where that budget is. This is a concrete trap: a practitioner who
> tunes the step count to match a target rare rate on a biased model will pick the cancellation
> budget and be badly wrong off it.

## Why these two matter together

Part 1 says you can predict when a sampler has converged to its model's answer with no ground
truth. Part 2 says that answer may be wrong, and that a naive "tune steps to hit the target
rate" procedure lands exactly on the misleading cancellation budget. The decomposition is what
lets you see both: the safe budget is about $D(N)$, the correctness is about the floor, and
confusing them is the failure mode. No prior work separates the two axes, so neither the
predictor nor the trap is visible in their settings.

## What this does and does not show

- **Shown.** The model-independent discretization curve yields a per-case safe-budget predictor
  that is exact in 9/12 held-out cases and within one tier in 12/12, using only a cheap pilot
  and no true rare rate.
- **Shown.** A model with a negative floor produces a rare-rate error that crosses zero, so a
  fast biased sampler is right for the wrong reasons at one budget; the crossing budget tracks
  the floor as the decomposition predicts.
- **Not claimed.** That the predictor guarantees correctness; it guarantees convergence to the
  model's own rate, which Part 2 shows can be biased. The cancellation model is a hand-biased
  exact score, not a learned network, chosen to make the mechanism exact and visible; a learned
  under-producing network (class-imbalanced reweighting) would show the same crossing with more
  noise.
- **Not tested.** Seeds beyond the course three, final cases, and the predictor on MNIST (the
  additivity transfer in `2_generalization/MNIST_ADDITIVITY.md` is the evidence it would carry over; we did not
  run the pilot-scaled predictor there).

## Reproducibility

Python 3.7.9, torch 1.13.1+cpu, CPU float64, quadratic schedule. Safe-budget: reference/held-out
split is odd/even case index, tolerance 0.5 pp, converged budget 256, pilot pair (8, 16).
Cancellation: exact three-Gaussian score with the rare weight scaled by 1.0, 0.5, 0.25 on the
three `r0.02_s0.8` seeds. Runners in `src/experiments/safe_budget.py` and
`src/experiments/cancellation.py`; outputs in `results/safe_budget/` and `results/cancellation/`;
figure `figures/cancellation.png`.
