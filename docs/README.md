# Documentation map

Read the documentation in this order. Enumeration starts at `0`.

## Project-level summaries

These remain directly in `docs/` because they explain the whole project rather than one
experiment.

1. [`VISUAL_TOUR.md`](VISUAL_TOUR.md) , the best visual introduction. It walks through the
   main question, the data, the sampler, the schedules, the detector arc, the five-Gaussian
   extension, and the MNIST replication.
2. [`RELATED_WORK.md`](RELATED_WORK.md) , the honest literature positioning: what we adopted,
   what was already known, and what this project actually adds.
3. [`THE_DETECTOR_ARC.md`](THE_DETECTOR_ARC.md) , the complete detector investigation in simple
   terms, from the first sensitivity score through the two-axis confound.

## `0_foundations/`

Start with [`0_foundations/README.md`](0_foundations/README.md), which lists the
files in this folder in reading order.

This section covers the core sampler and schedule results.

1. [`LITERATURE_REVIEW.md`](0_foundations/LITERATURE_REVIEW.md) , relevant diffusion, minority-sample,
   fast-sampler, and discretization-error work.
2. [`RESEARCH_DIRECTIONS.md`](0_foundations/RESEARCH_DIRECTIONS.md) , the project hypotheses,
   proposed mechanisms, diagnostics, and open questions.
3. [`FACTOR_SWEEP.md`](0_foundations/FACTOR_SWEEP.md) , controlled sweep over separation, rarity,
   step count, and schedules.
4. [`LEARNED_SCHEDULE.md`](0_foundations/LEARNED_SCHEDULE.md) , learns step placement by
   differentiating through the sampler.
5. [`LEARNED_SCORE.md`](0_foundations/LEARNED_SCORE.md) , replaces the exact score with a trained
   denoising-score network.

## `1_sensitivity/`

Start with [`1_sensitivity/README.md`](1_sensitivity/README.md), which lists the
files in this folder in reading order.

This section covers the detector experiments and the final error decomposition.

1. [`SENSITIVITY_DIAGNOSTIC.md`](1_sensitivity/SENSITIVITY_DIAGNOSTIC.md) , first
   point-side sensitivity detector; it works as a ranker but does not pay for itself.
2. [`SENSITIVITY_BEST_SCHEDULE.md`](1_sensitivity/SENSITIVITY_BEST_SCHEDULE.md) , reruns
   the gate with the best hand-made schedule and a localized tail-refine.
3. [`SENSITIVITY_LEARNED_SCORE.md`](1_sensitivity/SENSITIVITY_LEARNED_SCORE.md) , tests the
   gate with the regular M5 learned score.
4. [`SENSITIVITY_WEAK_SCORE.md`](1_sensitivity/SENSITIVITY_WEAK_SCORE.md) , deliberately
   weak score; shows that more steps cannot fix a model-bias floor.
5. [`SENSITIVITY_MODEL_SIDE.md`](1_sensitivity/SENSITIVITY_MODEL_SIDE.md) , perturbs model
   weights; shows parameter variance is not model bias.
6. [`SENSITIVITY_RECONSTRUCTION.md`](1_sensitivity/SENSITIVITY_RECONSTRUCTION.md) , tests
   the ground-truth bias residual and published minority score.
7. [`CONFOUND_TWO_AXIS.md`](1_sensitivity/CONFOUND_TWO_AXIS.md) , separates discretization
   error from model bias and shows that they add.
8. [`TID_CROSSCHECK.md`](1_sensitivity/TID_CROSSCHECK.md) , checks the result using Zhang
   et al.'s Tail Index Difference collapse metric.
9. [`SAFE_BUDGET_AND_CANCELLATION.md`](1_sensitivity/SAFE_BUDGET_AND_CANCELLATION.md) ,
   derives a ground-truth-free safe-budget predictor and constructs the “right for the wrong
   reasons” cancellation regime.

## `2_generalization/`

Start with [`2_generalization/README.md`](2_generalization/README.md), which lists
the files in this folder in reading order.

Read this section after the core and sensitivity results.

1. [`GENERALIZE_FIVE_GAUSSIAN.md`](2_generalization/GENERALIZE_FIVE_GAUSSIAN.md) , tests
   the sampler-side findings on four common Gaussians plus one rare Gaussian.
2. [`MNIST_REPLICATION.md`](2_generalization/MNIST_REPLICATION.md) , turns MNIST into a
   2D latent with digit 7 as the rare blob and repeats the fast-sampling experiment.
3. [`MNIST_ADDITIVITY.md`](2_generalization/MNIST_ADDITIVITY.md) , tests whether the
   discretization-plus-model-bias decomposition transfers to the learned MNIST latent.

## Suggested reading paths

- **Fastest understanding:** `VISUAL_TOUR.md` → `RELATED_WORK.md` →
  `THE_DETECTOR_ARC.md`.

- **Technical core:** `0_foundations/FACTOR_SWEEP.md` →
  `0_foundations/LEARNED_SCHEDULE.md` → `1_sensitivity/CONFOUND_TWO_AXIS.md`.
- **Final contribution:** `1_sensitivity/CONFOUND_TWO_AXIS.md` →
  `1_sensitivity/SAFE_BUDGET_AND_CANCELLATION.md` →
  `2_generalization/MNIST_ADDITIVITY.md`.
- **Detector experiments:** read `1_sensitivity/` in its listed order.
