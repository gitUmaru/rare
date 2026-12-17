# Sensitivity reading order

Read these files in order. This is the main detector and decomposition arc.

1. [`SENSITIVITY_DIAGNOSTIC.md`](SENSITIVITY_DIAGNOSTIC.md) , first point-side sensitivity detector; it ranks mistakes but does not pay for itself.
2. [`SENSITIVITY_BEST_SCHEDULE.md`](SENSITIVITY_BEST_SCHEDULE.md) , reruns the gate with the best schedule and a localized tail-refine.
3. [`SENSITIVITY_LEARNED_SCORE.md`](SENSITIVITY_LEARNED_SCORE.md) , tests the gate with the regular learned score.
4. [`SENSITIVITY_WEAK_SCORE.md`](SENSITIVITY_WEAK_SCORE.md) , weak score; shows that more steps cannot fix model bias.
5. [`SENSITIVITY_MODEL_SIDE.md`](SENSITIVITY_MODEL_SIDE.md) , weight perturbation; parameter variance is not model bias.
6. [`SENSITIVITY_RECONSTRUCTION.md`](SENSITIVITY_RECONSTRUCTION.md) , ground-truth bias residual and published minority score.
7. [`CONFOUND_TWO_AXIS.md`](CONFOUND_TWO_AXIS.md) , separates discretization error from model bias and shows they add.
8. [`TID_CROSSCHECK.md`](TID_CROSSCHECK.md) , validates the effect using Zhang et al.'s collapse metric.
9. [`SAFE_BUDGET_AND_CANCELLATION.md`](SAFE_BUDGET_AND_CANCELLATION.md) , derives a ground-truth-free budget predictor and constructs the cancellation regime.

For the project-wide route, return to [`../README.md`](../README.md).
