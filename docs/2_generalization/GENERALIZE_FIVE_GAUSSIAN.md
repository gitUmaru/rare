# Does it generalize beyond two modes? Four common Gaussians plus one rare

> [!NOTE]
> Regenerate. `PYTHONPATH=src python -m experiments.generate_data5` writes the data to
> `data5/`, then `PYTHONPATH=src python -m experiments.sweep5` runs the sweep and writes
> `results/sweep5/`. A few minutes on a laptop CPU, deterministic.

> [!WARNING]
> Development-style cases only (no final split). 12 cases: 2 rare weights × 2
> separations × 3 seeds. Exact score, explicit Euler, five components. The rare region is
> "closest to the rare mean (component 4)", the same nearest-mean rule as the
> three-component data, generalized to five means.

## The question

Every earlier result used a three-component mixture: two common blobs and one rare. That
is a bimodal common background. We ask whether the findings survive a different, non-
bimodal layout: **four common Gaussians plus one rare**. If the story only held for two
modes, it would be a quirk of that geometry; if it holds here, it is about rare regions
and fast sampling in general.

## The layout

The four common blobs sit on a square at radius `separation` (the compass points NE, NW,
SW, SE). The rare blob sits due north at the same distance from the origin, so it has its
own Voronoi wedge between the two northern common blobs. Blob width is $\sigma = 0.35$ as
before, and we sweep separation (0.8, 2.0) and rare weight (2%, 8%).

A first check confirms the rare region behaves as a rare region should, and already shows
the geometry differs from the bimodal case:

| Separation | Nearest common mean | Rare-region probability (latent weight 2%) |
|---|---|---|
| 0.8 (crowded) | 1.7 $\sigma$ away | 9.8% |
| 2.0 (isolated) | 4.4 $\sigma$ away | 2.6% |

At small separation the four common blobs crowd right up against the rare wedge, so the
rare region swells to 9.8% of the mass. At large separation the rare blob stands alone and
the region holds only 2.6%, close to its latent 2% weight.

![The four geometries: four common blobs (blue, black stars) and one rare blob (red star) with its Voronoi region shaded. At sep 0.8 the blobs merge and the rare region is large; at sep 2.0 the rare blob is isolated and its region is small.](../../figures/five_gaussian_datasets.png)

The figure makes the crowding concrete. In the left two panels (sep 0.8) the five blobs
merge into one cloud and the shaded rare wedge captures a large slice of it; in the right
two panels (sep 2.0) the rare blob sits clear of the four common ones and its wedge is a
thin, lightly populated sliver. That difference in how much mass the rare region holds is
what drives the error, as the next section shows.

## Short answer

- **The sampler-side findings generalize.** More steps shrink the error toward zero in
  every case; `two_piece` beats `uniform` at matched steps everywhere; and the point-side
  sensitivity detector still ranks spurious rares above genuine ones (AUROC 0.68 to 0.77).
  None of these depended on having exactly two modes.
- **The "overlap is worst" slogan does not transfer literally.** In the three-component
  data the error peaked at small separation (overlapping blobs). Here the error is
  *largest at large separation*, the opposite labelling.
- **But the underlying mechanism is the same once stated correctly.** The error is largest
  where the rare region is a **small, isolated target**, because few-step overshoot inflates
  a small true rate a lot. At small separation here the crowding *raises* the true rare
  rate to 9.8%, leaving little room to over-produce; at large separation the rare rate is a
  genuine 2.6%, and the fast sampler inflates it heavily.

> **Takeaway.** The findings generalize beyond two modes. What does not transfer is the
> word "overlap": the real driver is how small and isolated the rare region's true
> probability is, which the four-blob geometry sets differently than the two-blob one.

## The error-vs-steps surface

Signed rare-region error (pp, generated minus the reference rate), mean over 3 seeds, at
rare weight 2%.

| Geometry, schedule | 4 steps | 8 steps | 16 steps | 32 steps | 128 steps |
|---|---|---|---|---|---|
| sep 0.8 (crowded), uniform | 1.53 | 1.71 | 1.80 | 1.73 | 0.96 |
| sep 0.8 (crowded), two_piece | 0.84 | 0.57 | 0.42 | 0.26 | 0.13 |
| sep 2.0 (isolated), uniform | 7.57 | 6.94 | 5.41 | 3.46 | 0.96 |
| sep 2.0 (isolated), two_piece | 3.80 | 2.25 | 1.17 | 0.52 | −0.01 |

![Signed rare-region error against step count, one line per geometry and schedule. Every line falls toward zero as steps grow; the solid two_piece lines sit below the dashed uniform lines; the isolated sep-2.0 case (red) has the largest error.](../../figures/five_gaussian_error_vs_steps.png)

Three things match the three-component story:

- **More steps fix it.** Every row falls toward zero by 128 steps, the signature of
  discretization-driven error that extra steps remove.
- **`two_piece` beats `uniform` at equal steps.** At 8 steps on the isolated geometry the
  error drops from 6.94 to 2.25 pp just by moving the steps to the low-noise end, a free
  improvement at the same cost.
- **The error is one-sided (over-production).** Every entry is positive except one at the
  noise floor, exactly as the three-component sampler over-produced the rare region.

The one difference is *which* geometry is worst, and it is the reverse of before. We take
that up next, because it is the interesting part.

## Why "worst" flips, and why it is still the same mechanism

In the three-component data the absolute error peaked when the two common blobs overlapped
the rare one (small separation). Here it peaks at *large* separation. The resolution is
that separation was never the real variable; it was a proxy for how small and isolated the
rare region is.

- **Three-component case.** Small separation put the rare blob in a cramped, ambiguous
  wedge between two overlapping neighbours, which is a small, hard target, so the error was
  large there.
- **Five-component case.** Small separation crowds four common blobs around the rare one,
  which *inflates* the true rare-region probability to 9.8%. A large true rate is a big,
  well-populated target, so there is little room to over-produce and the error is small
  (around 1.7 pp). Large separation isolates the rare blob at a true rate of 2.6%, a small
  target, and the fast sampler overshoots into it, giving the 7.6 pp error.

So in both layouts the rule is the same: **the fast sampler's over-production is worst when
the rare region's true probability is small.** "Overlap" happened to make the region small
in the two-blob layout and large in the four-blob layout, which is why the separation
labelling flips while the mechanism does not.

## The detector generalizes too

Point-side sensitivity AUROC for predicting a spurious rare, within the fast-rare group,
mean over 3 seeds:

| Geometry, schedule | 4 steps | 8 steps |
|---|---|---|
| sep 0.8, uniform | 0.760 | 0.768 |
| sep 0.8, two_piece | 0.769 | 0.749 |
| sep 2.0, uniform | 0.675 | 0.715 |
| sep 2.0, two_piece | 0.696 | 0.725 |

The nudge test ranks spurious rares above genuine ones in every geometry and schedule
(0.68 to 0.77), the same range as the three-component data. The detector is about
trajectory instability near a decision seam, which exists whenever a rare region has a
boundary, regardless of how many modes surround it.

## What this does and does not show

- **Shown.** The sampler-side findings hold with four common modes instead of one bimodal
  background: steps remove the error, step placement matters at equal cost, the error is
  one-sided over-production, and the point-side detector still ranks the mistakes.
- **Shown.** The driver of the error's *size* is the rare region's true probability, not
  the "overlap" framing. Restating it that way reconciles the three- and five-component
  results, which otherwise look contradictory on the separation axis.
- **Not tested here.** A learned score on the five-component data (we used the exact score
  only, which is enough for the sampler-side question), the final-case protocol, and more
  than five components. The model-bias axis and the detector taxonomy were established on
  the three-component data; this note only checks that the exact-score, sampler-side story
  survives more modes.

## Reproducibility

Python 3.7.9, torch 1.13.1+cpu, numpy 1.21.6, CPU float64. Four common means on a square at
radius `separation`, rare mean due north at the same radius, $\sigma = 0.35$, start
variance 16. Signed errors and AUROCs are means over seeds 940, 941, 942. Data in `data5/`,
results in `results/sweep5/`.
