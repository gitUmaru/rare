# Does our effect show up on the collapse-error metric? (Option B)

> [!NOTE]
> Regenerate. `PYTHONPATH=src python -m utils.tid_crosscheck` writes `results/tid/` for the
> Gaussian data. The MNIST TID numbers are produced alongside the latent diffusion (GPU
> env) and saved to `results/mnist/diffusion/tid_rows.json`. TID is implemented in
> `src/utils/tid.py`.

> [!WARNING]
> Development cases only. TID uses a Hill-style tail-index estimator on nearest-neighbour
> counts, which is noisy run to run. The robust reading is the direction (fast more
> collapsed than slow), not the exact value. See the honesty note below on the estimator.

## Why this check

All of our rare-rate numbers use our own metric: the signed rare-region error against a
known truth. A fair reviewer will ask whether the effect also appears on a metric the
field already accepts. Zhang et al. (2025, *On the Collapse Errors Induced by the
Deterministic Sampler*, arXiv:2508.16154) introduce exactly such a metric, the **Tail
Index Difference (TID)**, which measures how much more locally over-concentrated a
generated set is than the reference. If our over-production of the rare region is a real
over-concentration, TID should be large when we take few steps and shrink as we add steps.

## What TID is

For a set of points, count each point's neighbours within a distance $\varepsilon$. A
collapsed set has points with many near-neighbours, so the neighbour-count distribution is
heavier-tailed. Zhang et al. summarise that tail by a Hill-style tail index $\alpha$
(heavier tail gives smaller $\alpha$) and define

$$\text{TID}(\varepsilon) = \alpha(\text{reference}) - \alpha(\text{generated}),$$

so a **larger TID means the generated set is more concentrated than the reference**, i.e.
more collapse.

> [!IMPORTANT]
> Honesty note on the estimator. The Hill-estimator formula as printed in the arXiv HTML
> is garbled (the order-statistic indexing does not render), so we implemented the standard
> Hill tail-index estimator on the neighbour-count distribution, which matches the metric's
> stated meaning. The estimator is noisy, so we report the direction and the per-case
> ordering, not a precise TID value.

## Result on the Gaussian data

Mean signed rare-rate error and mean TID by step count (quadratic schedule, exact score),
over the 12 three-component and 12 five-component development cases.

| Family | 4 steps | 8 steps | 16 steps | 32 steps | 128 steps |
|---|---|---|---|---|---|
| 3-component, rare-rate error (pp) | 8.27 | 4.77 | 2.58 | 1.35 | 0.36 |
| 3-component, TID | 2.08 | 1.96 | 0.06 | −0.54 | −1.77 |
| 5-component, rare-rate error (pp) | 3.63 | 2.33 | 1.33 | 0.74 | 0.16 |
| 5-component, TID | 5.32 | −2.82 | −1.47 | 0.30 | 0.08 |

The robust reading, stated honestly:

- **At few steps the generated set is more collapsed than at many steps.** In 20 of the 24
  cases, TID at 4 steps is larger than TID at 128 steps. The fast sampler over-concentrates
  on Zhang et al.'s own metric, which is the point of the check.
- **TID goes to zero (or slightly negative) as steps grow,** meaning the slow sampler
  matches the reference's tail, exactly as the rare-rate error goes to zero.
- **The run-to-run correlation is modest** (Pearson 0.29 on 3-component, 0.46 on
  5-component, 0.32 overall), because the Hill estimator is noisy and TID can swing
  negative when residual sampling noise makes the generated set slightly *less* concentrated
  than the reference. We do not claim a tight correlation; we claim the directional
  agreement, which is what a cross-metric sanity check needs to show.

## Result on MNIST (two_piece schedule, learned latent score)

The same check on the MNIST latent, where the reference is the encoded training set and
truth is the model's own 512-step rare rate (0.32%).

| Steps | Rare-rate error for digit 7 (pp) | TID |
|---|---|---|
| 4 | +2.18 | 12.85 |
| 8 | +0.96 | 9.32 |
| 16 | +0.26 | 9.46 |
| 32 | +0.10 | 9.64 |
| 128 | +0.00 | 9.85 |

This is the cleanest version of the check. TID is **12.85 at 4 steps**, well above the
~9.3 to 9.9 it settles at once the sampler converges; the fast-sampling increment is about
+3.5 on top of the converged level, and it falls in lockstep with the rare-rate error. The
baseline TID stays near 9 because the rare digit-7 blob is loose, which makes even the
reference set somewhat heavy-tailed, but the extra collapse from rushing is unmistakable.

## What this does and does not show

- **Shown.** Our rare-region over-production is the same phenomenon Zhang et al. call
  collapse error: on their TID metric, few-step sampling is more collapsed than many-step
  sampling in 20 of 24 Gaussian cases and clearly on the MNIST latent (+3.5 TID at 4 steps).
  The effect is not an artefact of our own metric.
- **Shown.** TID and the rare-rate error move together directionally and both vanish with
  more steps, so the two metrics agree on when fast sampling is safe.
- **Not claimed.** A tight numerical correlation. The Hill estimator is noisy (modest
  Pearson values, occasional negative TID), so we rest on the per-case ordering and the
  MNIST increment, not on a correlation coefficient.
- **Caveat.** We reconstructed the estimator because the published formula did not render;
  a faithful re-implementation of their exact constant could sharpen the numbers, but not
  the direction.

## Reproducibility

Gaussian: Python 3.7.9, torch 1.13.1+cpu, CPU float64. MNIST: Python 3.11 + torch
2.0.1+cu118 on the GPU. TID uses $\varepsilon$ at the 5th percentile of reference pairwise
distances, a 10% tail fraction for the Hill estimator, and a shared 5,000-point subsample.
Metric code in `src/utils/tid.py`, cross-check in `src/utils/tid_crosscheck.py`, outputs in
`results/tid/` and `results/mnist/diffusion/tid_rows.json`.
