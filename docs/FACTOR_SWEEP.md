# What breaks the rare-region probability: separation or rarity?

> [!NOTE]
> Regenerate every number and figure here with `PYTHONPATH=src python -m experiments.factor_sweep_experiment`.
> Pass `--reuse` to reuse evaluation records for the same settings and compute any missing runs.
> The sweep loads the fitted schedules from `results/learned_schedule/` and writes evaluation results to `results/factor_sweep/` and plots to `figures/factor_sweep/`.

> [!WARNING]
> Every sampler uses the exact Gaussian-mixture score and explicit Euler steps, with 2D data, $\sigma = 0.35$, and starting noise variance 16.
> Each geometry uses 100,000 starting points shared across the schedules and budgets. The runs use synthetic data from the factor grid.
> The standard error of one cell is at most about 0.14 percentage points (pp).

## The question

The data is a mixture of three Gaussians.
Two common blobs sit at $(\pm s, 0)$ and one rare blob sits at $(0, s)$ with weight $w$.
A point counts as rare when it lies closer to the rare mean than to the other two means.
Let $p$ be the true probability of that region and $q$ the probability the sampler produces with a budget of $N$ NFE.
The sweep varies separation, rare weight, budget, and step spacing.

| Factor | Values |
|---|---|
| Separation $s$ | 0.4, 0.6, 0.8, 1.0, 1.2, 1.6, 2.0, 2.4, 3.2, 4.0 |
| Rare weight $w$ | 0.005, 0.01, 0.02, 0.05, 0.1, 0.2 |
| Starter schedules | equal in $v$ (`uniform`) or equal in $\sigma = \sqrt{v}$ (`quadratic`), at 4, 8, 16, 32, 64, 128, 256, 512 NFE |
| Six other hand-designed schedules | 4, 8, 16, 32, 64, 128 NFE |
| Shared, network, and per-layout learned schedules | 4, 8, 16, 32 NFE |

That is 60 geometries and 3,840 runs, including 720 for the learned schedules.
The target needs no reference sampler, because $p$ has a closed form, where $\Phi$ is the standard normal CDF and $a = s / (\sqrt{2}\,\sigma)$:

$$
p = (1 - w)\,\Phi(a)\,\Phi(-a) + w\,\Phi(a)^2 .
$$

As a check, 2,000,000 clean draws at four geometries matched this formula with z-scores of -2.10, 1.24, 0.85 and -0.44.
The -2.10 is the one borderline value.
Two re-runs at that geometry with other seeds and 8,000,000 draws gave z-scores of -0.04 and -0.48, but those runs were interactive and are not saved.

> [!IMPORTANT]
> The region probability $p$ is not the weight $w$ unless the blobs are far apart.
> For $s \ge 2.0$ the two agree to two decimals.
> At $s = 1.0$ and $w = 0.005$ the region has $p = 2.6\%$, and at $s = 0.4$ it has $p \ge 16.8\%$ whatever $w$ is.
> So at small separation the "rare" blob is not a rare event, and the weight axis measures rarity only for large $s$.

The signed error $q - p$ is reported in pp. The absolute error $|q - p|$ measures its magnitude.
The relative error $(q - p)/p$ is reported in percent, or equivalently via the ratio $q/p$ with 1 as the reference.

## Short answer

- **Separation sets how large the absolute error gets.** With 8 NFE the error reaches 15.1 pp at $s = 1.0$, and it is 12 pp or more for $0.8 \le s \le 1.2$ whenever $w \le 0.05$. It is not worst at the smallest separation. It falls again below $s \approx 0.8$ to $1.0$ and is about 1 pp or less by $s = 4$.
- **Rarity barely changes the absolute error until $w$ is large.** At $s = 1.0$ with 8 NFE, going from $w = 0.005$ to $w = 0.05$ moves the error from 15.1 to 12.8 pp, while $p$ grows 2.6-fold, from 2.6% to 6.8%.
- **Rarity matters a lot for the ratio $q/p$.** The absolute error is nearly flat in $w$ while $p$ shrinks with $w$, so the sampler's rate becomes many times the true rate. With 8 NFE the ratio is 19.2 at $w = 0.005$ and $s = 1.6$, and never exceeds 1.28 at $w = 0.2$.
- **Step spacing helps more than a moderate increase in the budget.** The worst error over the 60 geometries is 2.2 pp with equal spacing in $\sigma$ at 32 NFE, against 2.9 pp with equal spacing in $v$ at 128 NFE. At 128 NFE with equal spacing in $\sigma$, no geometry has an error above 1 pp, while 29 do with equal spacing in $v$.
- **The placement of the low-noise steps matters.** Six hand-designed schedules lower the worst error at 32 NFE from 2.2 pp for equal spacing in $\sigma$ to between 1.4 and 2.1 pp. Small separations tend to favor more steps at low noise.
- **The learned schedules reduce the worst error at all four fitted budgets.** At 8 NFE the best hand-designed schedule reaches 5.42 pp, the shared schedule reaches 4.90 pp, and the network and per-layout schedules both reach about 4.77 pp. The shared schedule has the lowest median sliced Wasserstein distance at every fitted budget.

## Figure 1. Where the error is large

### Uniform and learned schedules

![Signed error with labeled values over separation and weight at 8 and 32 NFE for uniform and the three learned schedules](../figures/factor_sweep/factor_sweep_heatmaps.png)

![Relative error with labeled values over separation and weight at 8 and 32 NFE for uniform and the three learned schedules](../figures/factor_sweep/factor_sweep_heatmaps_relative.png)

Columns show $N = 8$ and $N = 32$. Rows show `uniform`, shared, network, and per-layout.
The first grid shows $q - p$ in pp. The second shows $(q - p)/p$ in percent on a symmetric log color scale that is linear within $\pm 1\%$.
Each cell displays its signed error to two decimal places in pp or one decimal place in percent. Each grid uses one color scale across its panels, centered on zero.
At 8 NFE with `uniform`, large signed errors form a band at $0.8 \le s \le 1.2$ for $w \le 0.05$. The largest relative errors appear at lower weights and larger separations.
All three learned schedules shrink this band. Their largest errors at 8 NFE still occur at $s = 0.8$, $w = 0.005$.

### All eight hand-designed schedules

The columns again show 8 and 32 NFE. The first grid shows signed error in pp and the second shows relative error in percent. Both use the same color scales as the corresponding grids above.

![Signed error in percentage points by separation and rare weight for all eight hand-designed schedules at 8 and 32 NFE](../figures/factor_sweep/factor_sweep_heatmaps_hand.png)

![Relative error in percent by separation and rare weight for all eight hand-designed schedules at 8 and 32 NFE](../figures/factor_sweep/factor_sweep_heatmaps_hand_relative.png)

At 8 NFE, the largest signed error occurs at $w = 0.005$ for every schedule, at $s = 1.0$ for `uniform` and $s = 0.8$ for the other seven.
All eight reach their largest relative error at $s = 1.6$, $w = 0.005$, ranging from 404.8% for `two_piece` to 1822.0% for `uniform`.

## Figure 2. How the error varies with separation

Each grid compares all 11 schedules on the same axes. The first eight rows show the hand-designed schedules, followed by shared, network, and per-layout learned schedules.
Columns show $N = 4, 8, 16, 32$. Each color represents one rare weight $w$. Dashed lines mark $q = p$.

### Signed error in percentage points

![Signed error against separation by weight for all eight hand-designed and three learned schedules](../figures/factor_sweep/factor_sweep_curves.png)

With `uniform` at 8 NFE, the signed error for $w \le 0.05$ peaks at 12.8 to 15.1 pp near $s = 1.0$.
For $w = 0.02$ at 8 NFE, the `uniform` error is 13.7 pp at $s = 0.8$, 6.7 pp at $s = 2.0$, and 4.6 pp at $s = 2.4$.
At 32 NFE and $w = 0.005$, all 11 schedules reach their largest signed error at $s = 0.8$.

### Relative error in percent

![Relative error against separation by weight for all eight hand-designed and three learned schedules](../figures/factor_sweep/factor_sweep_curves_relative.png)

The relative error $(q - p)/p$ uses a symmetric log scale that is linear within $\pm 1\%$.
At 32 NFE and $w = 0.005$, relative error peaks at $s = 1.2$ for `quadratic` and `power_1.5` and at $s = 1.6$ for the other nine schedules.
The peaks range from 70.1% to 473.0% for the hand-designed schedules and from 58.1% to 61.1% for the learned schedules.

### Probability ratio

![Ratio of sampled to true rare-region probability against separation by weight for all eight hand-designed and three learned schedules](../figures/factor_sweep/factor_sweep_curves_ratio.png)

The ratio $q/p$ uses a log scale.
At 8 NFE the `uniform` ratio peaks at $s = 1.2$ for $w \ge 0.02$ and at $s = 1.6$ for $w \le 0.01$.
For $w = 0.005$, all 11 schedules peak at $s = 1.6$ at 8 NFE. The peak ratios are 4.46 to 4.49 for the learned schedules, 5.05 for `two_piece`, and 19.2 for `uniform`.

## Figure 3. How many NFE are enough

![NFE needed to stay within the margin of error for uniform, quadratic, shared, network, and per-layout schedules](../figures/factor_sweep/factor_sweep_budget.png)

For each geometry the figure shows the smallest tested budget from which $|q - p|$ stays within the 95% margin $1.96\sqrt{p(1-p)/5000}$ for every larger tested budget.
The 5,000 is the number of starting points in the course data files, so this asks when the error is no bigger than the noise of a course-sized estimate.
With equal spacing in $v$, 9 of 60 geometries never reach the margin by 512 NFE.
They are all at $0.6 \le s \le 1.2$ and $w \le 0.02$, the corner where Figure 1 is worst.
Among the 51 that do, the median is 128 NFE and the maximum is 512.
With equal spacing in $\sigma$, every geometry reaches the margin by 128 NFE, with a median of 64.
The learned schedules were evaluated through 32 NFE. A gray cell labeled $>32$ means no tested budget met the criterion in that geometry.
At 32 NFE, 29 of 60 geometries meet the margin with the shared schedule and 35 with each of the network and per-layout schedules. At that same budget, 16 meet it with `uniform` and 26 with `quadratic`.
The margin shrinks as $p$ falls, so this figure mixes how large the error is with how tight the yardstick is.

## Hand-designed and learned step schedules

Every schedule here is a list of noise variances $v_0 = 16 > v_1 > \dots > v_N = 0$. The six additional hand-designed schedules were selected after a scan over five geometries at 8 and 32 NFE.

| Name | Steps placed at | Note |
|---|---|---|
| `power_1.5`, `power_2`, `power_4` | $v_i = 16\,u_i^{2\rho}$ with $u_i$ equal from 1 to 0 | $\rho = 0.5$ is equal in $v$ and $\rho = 1$ is equal in $\sigma$, so these continue that family |
| `edm_7` | $\sigma_i = (\sigma_{\max}^{1/\rho} + \frac{i}{N-1}(\sigma_{\min}^{1/\rho} - \sigma_{\max}^{1/\rho}))^{\rho}$ with $\rho = 7$, $\sigma_{\min} = 0.002$ | the discretization of Karras et al. (2022), with $\sigma_{\max} = 4$ |
| `geometric` | $\sigma_i$ equally spaced in $\log \sigma$ from 4 down to 0.1, then a last step to 0 | |
| `two_piece` | half the steps equally spaced in $\sigma$ from 4 to 1, half from 1 to 0 | |

The `power`, `geometric`, and `two_piece` names denote parameterizations used in this sweep.

| Learned method | How the grid is chosen |
|---|---|
| Shared (`shared`) | Uses one fitted grid per budget across all geometries |
| Network (`network`) | Uses an MLP to map separation and rare weight to a grid for that budget |
| Per-layout (`per_layout`) | Uses a separate fit for each geometry and budget |

All three learn positive step sizes in $\sigma = \sqrt v$ by differentiating through the exact-score Euler sampler. The training loss is the squared difference between a smooth estimate of the rare-region probability and the closed-form target $p$. Shared and network schedules train on randomly drawn geometries. The per-layout method fits each of the 60 evaluation geometries using separate training draws. Evaluation uses the hard nearest-mean label and the same held-out starting points as the hand-designed schedules. The reported budgets count score evaluations during sampling. [Learned schedule experiment](../src/experiments/learned_schedule_experiment.py) · [Training details and tuning costs](LEARNED_SCHEDULE.md)

Sliced Wasserstein distance measures the distribution of the sampler's output against exact draws using 32 projections of 20,000 points. Two independent sets of clean draws give a median distance of 0.009 over the geometries.

## Figure 4. Where the steps go

![Noise at each step for hand-designed and learned schedules at 8 and 32 NFE](../figures/factor_sweep/factor_sweep_schedules.png)

The left panel shows 8 steps and the right shows 32. Both panels overlay the hand-designed and learned schedules on the same log scale for $\sigma$ at the start of a step, beginning at $10^{-5}$. Dashed lines show the hand-designed grids and solid lines show the learned grids. For the network and per-layout schedules, the lines show the stepwise medians across the 60 geometries and the shaded bands span the minimum to maximum starting noise at each step.
With 8 steps, equal spacing in $v$ takes its last step from $\sigma = 1.41$ straight to 0, and none of its steps starts below $\sigma = 1$.
Equal spacing in $\sigma$ has one such step, the powers 1.5 and 2 and the two-piece schedule have three, and the log-spaced and $\rho = 4$ schedules have five.
`edm_7` has six, so it places the most steps at small $\sigma$, and the first of its steps is already coarse (Figure 5).
The shared schedule starts four of its eight steps below $\sigma=1$. At $s=0.8$, $w=0.02$, both geometry-specific schedules also start four steps below 1. At $s=4.0$, $w=0.2$, both start all eight steps at or above 1.

## Figure 5. Error and distribution quality by budget

![Worst, median and mean absolute errors and median sliced Wasserstein distance for all schedules from 4 to 32 NFE](../figures/factor_sweep/factor_sweep_schedule_performance.png)

All 11 schedules are shown at 4, 8, 16 and 32 NFE. The top row shows the worst and median absolute rare-region errors across the 60 geometries. The bottom row shows the mean absolute error (left) and median sliced Wasserstein distance (right).
With 8 NFE the worst error falls from 15.1 pp for equal spacing in $v$ to 7.7 pp for equal spacing in $\sigma$, and to between 5.4 and 6.3 pp for `two_piece`, `geometric`, `power_1.5` and `power_2`.
With 32 NFE the worst error is 8.2 pp for equal spacing in $v$, 2.2 pp for equal spacing in $\sigma$, and 1.4 to 1.7 pp for `two_piece`, `geometric`, `power_2` and `power_1.5`.
At 32 NFE the lowest mean absolute error among the hand-designed schedules is 0.72 pp for `two_piece`. The shared schedule reaches 0.65 pp, and the network and per-layout schedules both reach 0.57 pp.
The two that do worst of the new ones are `power_4` and `edm_7`, at 8.0 and 8.8 pp at 8 NFE, which is no better than equal spacing in $\sigma$ (7.7 pp).
These are also the two with the most steps at small $\sigma$, so more low-noise steps help up to a point, and past it the remaining steps are too coarse.
That is my reading and I did not test it directly.
The 7 in `edm_7` is the value Karras et al. (2022) chose for images, and here it is worse than $\rho = 1.5$ and $\rho = 2$.

Worst absolute error over the 60 geometries, in pp.

| NFE | Best hand-designed schedule | Shared | Network | Per-layout |
|---:|---:|---:|---:|---:|
| 4 | 9.64 (`two_piece`) | 9.14 | 8.98 | 8.98 |
| 8 | 5.42 (`two_piece`) | 4.90 | 4.77 | 4.77 |
| 16 | 2.82 (`geometric`) | 2.79 | 2.43 | 2.42 |
| 32 | 1.42 (`geometric`) | 1.30 | 1.29 | 1.29 |

The network and per-layout schedules differ by less than 0.02 pp in mean absolute error at each budget. The shared schedule has the lowest median sliced Wasserstein distance, reaching 0.030 at 32 NFE against a clean-sample floor of 0.009. At 4 NFE the network and per-layout schedules reach about 0.287 on that metric, compared with 0.263 for `two_piece`, alongside their smaller rare-region errors.

## Figure 6: the best schedule depends on the geometry

![Schedule with the smallest error in each geometry at 8 and 32 NFE](../figures/factor_sweep/factor_sweep_schedule_best.png)

Each cell is colored by the hand-designed schedule with the smallest absolute error in that geometry.
No single schedule wins everywhere.
At 8 NFE `two_piece` wins 28 of 60 geometries, mostly at separation 1.6 or below, and equal spacing in $\sigma$ wins 16, mostly at separation 2.4 or above.
At 32 NFE `geometric` wins 25, `quadratic` wins 18, and equal spacing in $v$ wins 4, all at separation 4.0, where every schedule is within 0.1 pp of the others.
The pattern is that small separations favor schedules with many steps at low noise, and large separations favor the milder equal spacing in $\sigma$.
Measured against equal spacing in $\sigma$, the winner beats it by more than 2 standard errors of one cell in 38 of 60 geometries at 8 NFE and 32 of 60 at 32 NFE.
In the rest, 22 and 28 geometries respectively, the winner is within noise of it.
The winners at neighboring cells differ in ways that look like noise, for example `two_piece` against `geometric` at 32 NFE, so read the colored regions and not individual cells.

Choosing the best schedule geometry by geometry would need to know the geometry.
A single schedule loses little against that oracle at 32 NFE, with `two_piece` at 0.07 pp on average and 0.18 pp at worst, and `geometric` at 0.11 pp on average and 0.38 pp at worst.
Equal spacing in $\sigma$ loses 0.28 pp on average and 0.84 pp at worst, and equal spacing in $v$ loses 2.56 pp and 6.89 pp.

## What the schedules show

- **Step placement changes the peak error.** With equal spacing in $v$ the peak of the absolute error sits at separation 1.0 for 4 to 8 NFE and at 0.8 for 16 to 256 NFE. The other seven hand-designed schedules lower the worst error by 6.1 to 6.8 pp at 32 NFE and by 6.4 to 9.7 pp at 8 NFE.
- **The hand-designed schedules cluster after leaving equal spacing in $v$.** At 32 NFE `power_1.5`, `power_2`, `geometric` and `two_piece` all have a worst error of 1.4 to 1.7 pp, against 2.2 pp for equal spacing in $\sigma$ and 8.2 pp for equal spacing in $v$.
- **Rare-region error and sliced distance mostly agree among hand-designed schedules.** Across the eight schedules in one geometry, their ranks have a median Spearman correlation of 0.81 at 4 NFE and 0.69 at 32 NFE. Their two metrics select the same schedule in 10% of geometries at 32 NFE.
- **Limits.** The scan that selected the hand-designed schedules used five geometries and a different random seed from the sweep. The NFE counts are for one Euler step per score evaluation.

## Which factor?

One summary is the share of the variation in the error, across the `uniform` and `quadratic` cells, that one factor explains on its own (a main effect).
The three shares do not add to one, because the remainder is interaction between factors.
The shares move a lot when the grid is restricted, so I report four slices at 8 NFE.

| Grid used | $q - p$: separation | weight | spacing | $\log(q/p)$: separation | weight | spacing |
|---|---|---|---|---|---|---|
| Full grid | 0.54 | 0.11 | 0.20 | 0.27 | 0.48 | 0.07 |
| $0.8 \le s \le 2.4$ | 0.37 | 0.15 | 0.36 | 0.06 | 0.73 | 0.11 |
| $w \le 0.05$ | 0.66 | 0.00 | 0.25 | 0.51 | 0.23 | 0.12 |
| Both restrictions | 0.48 | 0.00 | 0.46 | 0.17 | 0.47 | 0.26 |

For the error in pp, separation comes first or ties with spacing, and weight comes last in all four slices.
At 32 NFE the order is separation, then spacing, then weight in all four.
For the ratio, weight leads in three of the four slices and separation leads only when $w \le 0.05$.
So the answer to "which factor" depends on the yardstick, and I do not give one number for it.

## What this does and does not show

- **Shown.** In this controlled setting, separation sets the size of the absolute error and has a peak near $s = 0.8$ to $1.2$, which is 2.3 to 3.4 standard deviations of a blob. Weight sets how large that error looks relative to the true rate. Over $0.8 \le s \le 2.4$, step spacing explains about as much of the absolute error as separation does, with shares of 0.36 and 0.37 at 8 NFE. That share compares only equal spacing in $v$ with equal spacing in $\sigma$, and the other schedules were not part of it.
- **Corrects `figures/README.md`.** It says the error grows as the blobs overlap and barely depends on the rare weight. The first holds only down to about $s = 0.8$ to $1.0$, and below that the error falls. The second holds for the absolute error when $w \le 0.05$, but not for the ratio $q/p$ and not at $w \ge 0.1$.
- **Not tested: why the error is flat in $w$.** One guess is that most false positives come from the two common blobs crossing the boundary of the rare region, which would make $w$ irrelevant. The sweep does not record where false positives start, so this is a guess.
- **Not tested: why the error falls again at small $s$.**
- **Not tested: other solvers.** All schedules use one Euler step per evaluation.
- **Limits of the numbers.** The shares depend on the range of the grid, the budget map depends on the 5,000-sample yardstick, and each cell is a single run.
