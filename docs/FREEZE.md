# Freeze: claims, method, and settings (committed before any final-case run)

This document is committed **before** the final-case data is used, as the project brief
requires. It fixes the claims, the method, and every setting. After this commit we run the
final cases once and report the outcomes in `FINAL_RESULTS.md` without changing anything
here.

Final-case data lives in `data/final/` (weight/separation pairs `(4%, 1.4)` and
`(1%, 2.8)`, three seeds each: 940, 941, 942). Until this freeze, no result in `results/`
was computed on those files; every committed number so far is a development-case result.

## The frozen claims

We freeze three claims, from narrow to broad.

### Claim 1: sampler-side over-production and step placement

A fast probability-flow Euler sampler using the exact score **over-produces** the rare
region (signed rare-rate error is positive), and the error shrinks toward zero as the step
count grows. At a matched score-evaluation budget, a schedule that places more steps near
low noise (`quadratic`, and more so `two_piece`) gives a smaller rare-rate error than
equal spacing in variance (`uniform`).

Prediction on final cases: at a fixed small budget, `quadratic` error < `uniform` error,
in both final geometries, averaged over the three seeds, and the signed error is positive
and decreasing in step count.

### Claim 2: the learned score does not change the conclusion

Replacing the exact score with the trained M5 network (one network per case, denoising
score matching, the settings below) leaves the sampler's rare-rate error almost unchanged.
The paired difference between learned and exact score at a matched budget is small relative
to the discretization error.

Prediction on final cases: at 8 uniform steps, the learned-minus-exact paired difference in
rare-rate error is under 1 percentage point in magnitude, while the discretization error
(exact score, 8 uniform steps, relative to the 1024-step reference) is several percentage
points.

### Claim 3: the two-axis additive decomposition

The signed rare-rate error decomposes as

$$\text{error}(\text{score}, N) \approx D(N) + \text{floor}(\text{score}),$$

with the discretization term $D(N)$ approximately independent of the score and the model-bias
floor approximately independent of the step count. On the final cases we test the
exact-vs-learned instance of this: the learned-minus-exact difference (the model term) should
be approximately constant across step counts, and each score's error should fall toward its
own floor as steps grow.

Prediction on final cases: for each final geometry, after subtracting the learned score's
floor (its error at 1024 steps), the learned-score error curve lies within about 1 percentage
point of the exact-score error curve at every budget.

## The method and settings (fixed)

- **Data.** The six final `.npz` files in `data/final/`. Each provides 6,000 training
  points, 50,000 reference points, and 5,000 fixed starting points. The true rare-region
  rate is the reference-set share of points closest to the rare mean. All three seeds are
  used; we report the mean over seeds and the Monte Carlo uncertainty.
- **Sampler.** The probability-flow ODE with explicit Euler steps, start variance 16, as in
  the starter.
- **Schedules.** `uniform` (equal in variance $v$) and `quadratic` (equal in $\sqrt{v}$),
  the two starter schedules, for the learned-score comparison. The hand-made schedule claim
  (Claim 1) uses the same two.
- **Budgets.** 4, 8, 16, 32, 64, 128, and 1024 steps. The 1024-step run is the careful
  reference (the sampler's own converged answer for each score).
- **Learned score (M5).** One `ScoreNet` per case (hidden 128, depth 3), trained by denoising
  score matching on that case's 6,000 training points, Adam at $2\times10^{-3}$ with cosine
  decay, batch 512, 20,000 steps, EMA decay 0.999, $v$ drawn log-uniformly from
  $[10^{-3}, 16]$, $v$ clamped up to $10^{-3}$ at sampling. The checkpoint is frozen across
  all comparisons.
- **Rare label.** A generated point is rare if it is closest to the rare component's mean.
- **Uncertainty.** Rare-rate Wilson 95% intervals per run; paired learned-minus-exact 95%
  intervals from the shared starting points; mean and spread over the three seeds. A
  rare-rate difference is called real only if its interval excludes zero.

## Which experiments read the final data

- `experiments/learned_score_experiment.py --frozen`: the main final-case test. It reads
  `data/final/`, trains one M5 network per final case, and runs exact-vs-learned at every
  budget and both schedules. This covers Claims 1, 2, and 3.
- `experiments/sensitivity_experiment.py --frozen`: runs the detector gate on the final
  cases (exact score), for the detector-economics claim.
- `experiments/factor_sweep_experiment.py` `test()`: a closed-form sanity check on fresh
  geometries; it does **not** read the course final files, so it is a check, not a final-case
  result. We note this honestly.
- `experiments/learned_schedule_experiment.py` `test()`: as written, re-evaluates the
  development cases and the factor-sweep layouts; it does **not** switch to `data/final/`.
  So the learned-schedule claim is **not** tested on held-out final data here. We state this
  as a limitation rather than overclaiming.

## A condition that could contradict the claims (falsifier)

The decomposition would be contradicted if, on the final cases, the learned-minus-exact
difference were **not** approximately constant across step counts, for example if it grew
with the step count or changed sign. That would mean model bias and discretization interact
rather than add, breaking Claim 3.

A sharper falsifier, noted from the five-component study (`2_generalization/`): the
"separation sets the error" slogan already failed there, because the real driver is the rare
region's true probability, not separation. If a final geometry had a rare-region probability
far from its latent weight (overlap), the absolute error could behave unlike the simpler
cases, and Claim 1's schedule ordering could be within sampling noise rather than clear.

## Sampling-noise caveat (fixed in advance)

With 5,000 starting points, a rare-rate estimate has a standard error of roughly
$\sqrt{p(1-p)/5000}$, about 0.2 to 0.5 percentage points for the final rare rates. We will
not call any rare-rate difference below its 95% interval a success; small visually-close gaps
will be reported as within sampling noise.

## Protocol

1. Commit this document.
2. Run the final-case experiments once with the settings above.
3. Report outcomes in `FINAL_RESULTS.md`, including all three seeds, Monte Carlo
   uncertainty, and the falsifier check. No edits to this freeze after step 2.
