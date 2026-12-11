# Does a learned score change the conclusion? (M5)

> [!NOTE]
> Regenerate every number and figure here with `PYTHONPATH=src python -m experiments.learned_score_experiment`.
> Training all 12 networks and evaluating them takes about 4 minutes on a laptop CPU.
> Checkpoints are saved to `results/learned_score/checkpoints/` and reused on later runs (pass `--retrain` to refit).
> Results go to `results/learned_score/` and the two figures to `figures/learned_score_*.png`.

> [!WARNING]
> Development cases only. The final cases are refused unless `--frozen` is passed, which should happen only after the freeze doc is committed.

## The question

Every result so far used the exact score, a formula that knows the three blob centres.
A real diffusion model has to learn the score from data, so its arrows are slightly wrong.
That adds a second error source on top of taking too few steps.
The course asks whether this changes the conclusion, and to explain the two errors separately.

## What was done

For each of the 12 development cases, one network was trained on that case's 6,000 training points and nothing else.

- **Network.** An MLP with 3 hidden layers of 128 units and SiLU activations.
  The input is the noisy point divided by $\sqrt{\hat\sigma^2_{\text{data}} + v}$, plus $\log v$ and four sine/cosine features of it.
  $\hat\sigma^2_{\text{data}}$ is the variance of the training points.
  The output is a noise prediction $\hat\varepsilon$, and the score is $-\hat\varepsilon / \sqrt{v}$.
- **Training.** Denoising score matching as the course README specifies.
  Each step takes a clean training point $x_0$, a variance $v$ and $\varepsilon \sim \mathcal N(0, I)$, forms $x = x_0 + \sqrt{v}\,\varepsilon$, and minimises $\lVert \hat\varepsilon - \varepsilon \rVert^2$.
  That equals $v \cdot \lVert \hat s - (-\varepsilon/\sqrt v) \rVert^2$, which is the README's target $-\varepsilon/\sqrt v$ with the usual weight $\lambda(v) = v$ (Song et al., 2021).
  Adam, learning rate $2\times10^{-3}$ with cosine decay, batch 512, 20,000 steps, and an exponential moving average of the weights (decay 0.999).
  The seed is the case's seed.
- **Smallest variance.** Training draws $v$ log-uniformly from $[10^{-3}, 16]$.
  At sampling time any $v < 10^{-3}$ is raised to $10^{-3}$, in both the network input and the division by $\sqrt v$.
  The noisy data's score depends on $0.1225 + v$, so this changes the true score by under 1%.
- **Overfitting check.** 10% of the training points were held out and only used to watch the loss.
  The held-out loss falls and then stays flat in all 12 cases (final values 1.10 to 1.18), with no upturn.
- **One fixed checkpoint.** The same saved network is used for every schedule and budget below.
- **Comparison.** Each case's 5,000 supplied starting points go through the same Euler sampler with the exact score and with the learned score.
  This uses both starter schedules ("uniform", equal in $v$; "quadratic", equal in $\sigma$) at 4, 8, 16, 32, 64, 128 and 1,024 steps.
  Because the starting points are shared, every difference is paired.
  Its 95% interval is $\bar d \pm 1.96\,\mathrm{sd}(d)/\sqrt{5000}$, where $d$ is the per-point difference in the 0/1 rare label.
- **Reference.** Errors are measured against the rare-region share of the case's 50,000 reference points.
  The careful baseline is always the quadratic schedule at 1,024 steps; the docs say "1,024 quadratic steps" wherever it is used.

## Short answer

- **The network is accurate.** Its score is within 0.3% (relative squared error) of the exact score for $v \ge 0.1$, and within 6% at the smallest variance $v = 10^{-3}$ (Figure 2).
- **Score error is tiny next to step error.** With 1,024 quadratic steps, swapping the exact score for the learned one moves the rare-region probability by −0.11 to +0.13 pp.
  With 8 uniform steps, the step error is 5.6 to 13.5 pp, about 40 to 130 times larger.
- **The conclusion does not change.** With the learned score, quadratic spacing still beats uniform spacing at equal steps in every geometry and every seed, at 4 to 128 steps.
  The paired 95% interval lies below zero in all 3 of 3 seeds each time, and the size of the gain matches the exact score to within 0.4 pp.
- **The over-production is still one-sided.** The learned sampler over-produces the rare region in every geometry at 4 to 128 steps, just as the exact one does.

## The four-box table

Rare-region error in pp (generated share minus reference share), mean over seeds 940, 941 and 942.

The simple version, for one layout (rare 2%, sep 0.8):

| | 1,024 steps, quadratic schedule (careful) | 8 steps, uniform schedule (rushed) |
|---|---|---|
| **Exact score** (the formula) | −0.00 | +13.51 |
| **Learned score** (the M5 network) | +0.10 | +13.83 |

All four layouts, with 8 steps shown for both schedules:

| Layout | Exact score, 1,024 steps, quadratic | Learned score, 1,024 steps, quadratic | Exact score, 8 steps, uniform | Learned score, 8 steps, uniform | Exact score, 8 steps, quadratic | Learned score, 8 steps, quadratic |
|---|---|---|---|---|---|---|
| rare 2%, sep 0.8 | −0.00 | +0.10 | +13.51 | +13.83 | +7.22 | +7.36 |
| rare 2%, sep 2.0 | −0.13 | −0.06 | +6.75 | +6.77 | +2.74 | +2.79 |
| rare 8%, sep 0.8 | −0.05 | −0.16 | +10.69 | +10.70 | +5.93 | +5.77 |
| rare 8%, sep 2.0 | +0.38 | +0.51 | +5.98 | +6.06 | +3.21 | +3.29 |

Read across a row:

- **Exact score, 1,024 quadratic steps** is the floor.
  It is not exactly zero because 5,000 starting points estimate the rate with a standard error of 0.2 to 0.5 pp.
  The +0.38 in the last row is about one standard error.
- **Learned score minus exact score, both at 1,024 quadratic steps,** is the **score error** alone: +0.10, +0.07, −0.11 and +0.13 pp.
- **Exact score at 8 steps minus exact score at 1,024 quadratic steps** is the **discretization error** (error from too few steps) alone: 13.5, 6.9, 10.7 and 5.6 pp with uniform spacing, and 7.2, 2.9, 6.0 and 2.8 pp with quadratic.
- **Learned score at 8 steps** carries both.
  It is within 0.32 pp of the exact score at 8 steps (same schedule), so the two errors roughly add, with no sign that they amplify each other.

Over all 4 geometries, 2 schedules and 7 budgets, the largest gap between learned and exact is 0.31 pp (rare 2%, sep 0.8, 8 uniform steps).
Its interval excludes zero in 2 of 3 seeds.
The gap is statistically visible in some cells, most consistently at rare 8%, sep 2.0.
There it averages +0.13 to +0.23 pp at 16 to 128 quadratic steps, and the interval excludes zero in all 3 seeds.
It is never large.

## Figure 1: error against steps, exact and learned

![Rare-region error against steps for exact and learned score, both schedules, four geometries](../figures/learned_score_error_vs_steps.png)

Solid lines are the exact score and dashed lines are the learned score.
In every panel each dashed line lies on top of its solid line.
The visible gap is between the colours (schedules), not between solid and dashed (scores).

## Figure 2: where the network is least accurate

![Relative score error against noise variance, one line per geometry](../figures/learned_score_score_error.png)

The error is $\lVert \hat s - s \rVert^2 / \lVert s \rVert^2$ on noisy reference points, averaged over the 3 seeds.
It is largest at small $v$, which is where the course README warns the denoising target is hardest.
That is also the region Umar's Result 4 (`SENSITIVITY_DIAGNOSTIC.md`) found matters most for overlapping blobs.
Even there it stays under 6%.

## Distribution quality

The sliced Wasserstein distance (32 random projections, 5,000 points) shows the same thing.
At 1,024 quadratic steps the learned score sits slightly above the exact score: 0.019 against 0.015 for rare 2%, sep 0.8, with a floor of 0.015 between two reference subsets.
At 8 steps (uniform or quadratic) the two are within 0.005 of each other in every layout, because step error dominates.

## What this does and does not show

- **Shown.** For these four geometries, a small network trained on 6,000 points learns the score well enough that the sampler's rare-region error is almost all discretization error.
  The finding that step spacing matters, and that quadratic beats uniform at equal cost, holds with the learned score.
- **Why it might not generalise.** This is a 2D problem with smooth Gaussian blobs and 6,000 training points, which is easy for an MLP.
  In image models the score error is much larger, and it could interact with step placement.
- **Not tested: a weaker network.** A natural follow-up is to shrink the training set or the training budget until score error becomes comparable to step error.
  That would show where the learned score starts to change the conclusion, a failure boundary of the kind the agenda asks for.
- **Not tested: other schedules or Umar's factor-sweep geometries.** Only the two starter schedules and the 12 supplied development cases were used.
- **The clamp at $v = 10^{-3}$.** It only affects grids that evaluate the score below $10^{-3}$, which here means the last step of the quadratic 128- and 1,024-step runs.
  At that level the true score changes by under 1%.
