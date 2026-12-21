# Learning where the steps go

> [!NOTE]
> Regenerate every number and figure here with `PYTHONPATH=src python -m experiments.learned_schedule_experiment`.
> The first run trains everything and takes about 25 minutes on a laptop CPU.
> Later runs reuse `results/learned_schedule/schedules.json` and `networks/`, and only re-evaluate (pass `--retrain` to refit).
> Results go to `results/learned_schedule/` and the two figures to `figures/learned_schedule_*.png`.

> [!WARNING]
> This uses the exact score and explicit Euler steps, as in `0_foundations/FACTOR_SWEEP.md`.
> Training uses the closed-form rare-region probability as its target, which exists only because this is a toy with a known answer.
> No final-case data is read.

## The question

`0_foundations/FACTOR_SWEEP.md` showed that where the steps go matters about as much as how many there are.
It compared eight hand-made schedules.
Here the computer chooses the schedule instead: can a learned schedule beat all eight at the same number of steps, and does it need to know the layout?

## How a schedule is learned

A schedule with $N$ steps is a decreasing list of noise variances $16 = v_0 > v_1 > \dots > v_N = 0$.
It is built from $N$ free numbers $\theta$: a softmax turns them into $N$ positive step sizes in $\sigma = \sqrt v$ that add to $\sigma_{\max} = 4$.
Every $\theta$ therefore gives a valid grid, and $\theta = 0$ gives equal steps in $\sigma$, which is the starter's quadratic schedule.
Training starts from there.

The sampler is the same Euler update as everywhere else, written in PyTorch, so the gradient of the output with respect to $\theta$ is available.
The loss for one layout is $(\tilde q - p)^2$, where:
- $p$ is the closed-form rare-region probability;
- $\tilde q$ is the share of samples in the rare region, using a smooth label in place of the hard one.

The smooth label is $\mathrm{sigmoid}(m/\tau)$, where $m$ is how much closer a point is (in squared distance) to the rare mean than to the nearest common mean.
$\tau$ shrinks from $0.2 s^2$ to $0.02 s^2$ during training, so the label gets closer to the hard one.
All results below are graded with the hard label.

There are three levels.

| Level | What is learned | Needs the layout? | Training |
|---|---|---|---|
| **Per layout** | one $\theta$ for each of the 60 factor-sweep layouts | yes, and a separate fit for each | 300 Adam steps, 8,192 starting points each |
| **Shared** | one $\theta$ for every layout | no | 1,500 Adam steps, 4 random layouts × 4,096 points each |
| **Network** | an MLP from (separation, rare weight) to $\theta$ | yes, as input | 1,500 Adam steps, 4 random layouts × 4,096 points each |

The random training layouts draw separation log-uniformly from $[0.4, 4]$ and rare weight log-uniformly from $[0.005, 0.2]$, the range of the factor sweep.
The network has two hidden layers of 64 units, and its last layer starts at zero, so it begins at the quadratic schedule for every layout.
Each budget $N \in \{4, 8, 16, 32\}$ gets its own shared schedule and its own network.

**Tuning cost (counted as the course asks).**
With $N = 8$, the shared schedule and the network each used $1500 \times 4 \times 4096 \times 8 \approx 1.97 \times 10^8$ score evaluations once.
Each per-layout schedule used $\approx 2.0 \times 10^7$.
After that, sampling costs $N$ evaluations per point, the same as any hand-made schedule.
The one-time cost equals generating about 25 million samples at 8 steps.

## How it is graded

- **60 layouts, fresh points.** Umar's 10 separations × 6 rare weights.
  Each layout uses 100,000 new starting points from a seed that training never used.
  It reports the hard rare-region error in pp and the sliced Wasserstein distance to 20,000 clean draws (32 projections).
  This compares 11 schedules: the 8 hand-made ones and the 3 learned ones.
- **12 development cases.** The course's own files, with their 5,000 supplied starting points, graded against each file's 50,000 reference points.
  Each case is run with the exact score and with the M5 learned score (`docs/LEARNED_SCORE.md`).
  Paired 95% intervals use the shared starting points.

## Short answer

- **Learned schedules beat every hand-made schedule at every budget.** Over the 60 layouts at 8 steps, the mean absolute error is 2.91 pp for the best hand-made schedule (`two_piece`), 2.67 pp shared, and 2.43 pp for the network, a 17% cut.
  The worst error goes from 5.51 to 4.88 pp.
- **The network matches custom tuning.** Its error is within 0.02 pp of the per-layout schedules on average at every budget.
  So one network replaces 60 separate fits.
- **It even beats picking the best hand-made schedule layout by layout.** At 8 steps, the network is more than 0.2 pp better than the best of the 8 hand-made schedules for that layout in 46 of 60 layouts, and worse in 1.
- **The shared schedule needs no layout and still helps.** It has the lowest mean error of any schedule that does not use the layout at every budget, and the lowest sliced Wasserstein distance of all 11 schedules at every budget.
- **It holds on the course data and with the learned score.** On all 12 development cases at 4, 8 and 16 steps, the network's error is significantly smaller than the best of four hand-made schedules chosen per case.
  That holds with the exact score and with the M5 network score.
- **No schedule fixes 8 steps.** Even the per-layout optimum leaves a worst error of 4.88 pp at 8 steps.
  The rest is the limit of 8 straight Euler moves, not of where they go.

## Figure 1: error and quality against budget

![Worst and median rare-region error, and median sliced Wasserstein, for 8 hand-made and 3 learned schedules](../../figures/learned_schedule_performance.png)

Dashed lines are the hand-made schedules and solid lines the learned ones.
The network and per-layout lines lie on top of each other in the first two panels.

| Steps | Best hand-made schedule: mean error over 60 layouts (pp) | Shared learned schedule: mean error (pp) | Network schedule: mean error (pp) | Per-layout learned schedule: mean error (pp) | Layouts where the network beats the best hand-made schedule for that layout by > 0.2 pp | Layouts where the network loses by > 0.2 pp |
|---|---|---|---|---|---|---|
| 4 | 5.46 (`two_piece`) | 5.22 | 4.78 | 4.76 | 50 of 60 | 1 |
| 8 | 2.91 (`two_piece`) | 2.67 | 2.43 | 2.42 | 46 of 60 | 1 |
| 16 | 1.49 (`two_piece`) | 1.39 | 1.20 | 1.19 | 26 of 60 | 1 |
| 32 | 0.75 (`two_piece`) | 0.68 | 0.60 | 0.60 | 0 of 60 | 1 |

"Beats" and "loses" mean a difference of more than 0.2 pp, about 1.5 standard errors of one layout's estimate.
The gain shrinks as the budget grows, because every reasonable schedule gets close to zero.

This table shows only mean errors. Worst and median errors, under-production, sliced Wasserstein, and the error in every single layout for all 11 schedules are in the appendix at the end of this note and in `results/learned_schedule/summary.json` and `layout_records.json`.

## Figure 2: where the learned steps go

![Noise level at each of the 8 steps for hand-made, shared and network schedules](../../figures/learned_schedule_grids.png)

The network learned a pattern without being told it:
- **Overlapping blobs** (separation 0.8) get most steps at low noise.
- **Far-apart blobs with a common rare component** (separation 4.0, rare 20%) get steps spread through the noisy start, close to the quadratic schedule.
- The shared schedule sits in between, close to `two_piece` at low noise.

This matches Result 4 in `1_sensitivity/SENSITIVITY_DIAGNOSTIC.md`, from a different method: damage happens late when blobs overlap, and is spread over the early part when they are far apart.

## Course development cases

Mean absolute rare-region error over the 12 cases, in pp. The numbers in parentheses are (cases significantly better than quadratic / cases significantly worse than quadratic), out of 12.

| Steps | Score used by the sampler | Quadratic schedule (hand-made) | `two_piece` schedule (hand-made) | Shared learned schedule | Network schedule |
|---|---|---|---|---|---|
| 8 | exact score (the formula) | 4.77 | 3.94 (6/2) | 3.60 (9/1) | **3.39 (12/0)** |
| 8 | learned score (M5 network) | 4.80 | 4.03 (6/3) | 3.68 (9/0) | **3.44 (12/0)** |
| 16 | exact score (the formula) | 2.58 | 2.10 (6/3) | 1.92 (10/0) | **1.75 (12/0)** |
| 16 | learned score (M5 network) | 2.69 | 2.17 (6/4) | 1.98 (10/0) | **1.79 (12/0)** |

Against the best of quadratic, `power_2`, `geometric` and `two_piece` chosen separately for each case (an optimistic baseline), the network is significantly better in 12 of 12 cases at 4, 8 and 16 steps with both scores.
At 32 steps it is better in 11 of 12 cases with the exact score and 7 of 12 with the learned score, and worse in none.
The development layouts were not used to train anything, but they lie inside the training range.

This table shows only 4 of the 7 schedules at 8 and 16 steps. All 7 schedules at 4, 8, 16 and 32 steps, with both scores, are in the appendix and in `results/learned_schedule/summary.json`.

## What this does and does not show

- **Shown.** Gradient descent through the sampler finds step placements that beat all eight hand-made schedules at equal cost.
  A small network learns to give each layout its own placement, as well as tuning each layout separately.
  The advantage survives the switch to a learned score.
- **The network needs the layout.** It takes separation and rare weight as input.
  Real data does not hand those over, which is the "unsupervised" problem from the meeting.
  The shared schedule is the honest deployable result: it needs nothing and still beats every hand-made schedule on mean error.
- **The target needs the answer.** Training used the closed-form $p$.
  With real data, $p$ is unknown and would have to come from a slow, careful reference sampler, whose cost would count as tuning cost.
- **A small trade-off.** The network and per-layout schedules aim only at the rare-region share.
  At 4 steps their sliced Wasserstein distance (0.29) is a little worse than `two_piece` (0.26), and they slightly under-produce in one layout (−0.76 pp at separation 0.4, rare weight 0.2, where the "rare" region holds 26% of the mass).
  The shared schedule does not show this: it is best on sliced Wasserstein at every budget.
  Adding a distribution-quality term to the loss would be the fix.
- **Not tested.** Other solvers (Heun), layouts of another shape (for example the rare blob off to the side), and the final cases.

## Appendix: every schedule, step count and layout

Every number the experiment produced, so nothing above is a hand-picked subset.
All errors are in pp (generated share minus the true share).

### A. Summary over the 60 layouts, every schedule and step count

"Beats" and "loses" compare each schedule with the best of the 8 hand-made schedules chosen separately for each layout, counting differences larger than 0.2 pp.

#### 4 steps

| Schedule | Worst absolute error over 60 layouts (pp) | Median absolute error (pp) | Mean absolute error (pp) | Most negative error, i.e. worst under-production (pp) | Median sliced Wasserstein | Layouts where it beats the best hand-made schedule | Layouts where it loses to the best hand-made schedule |
|---|---|---|---|---|---|---|---|
| uniform (hand-made) | 18.06 | 8.77 | 9.40 | +0.57 | 0.5272 | 0 | 59 |
| quadratic (hand-made) | 13.01 | 5.68 | 6.42 | +0.48 | 0.3161 | 0 | 39 |
| power_1.5 (hand-made) | 10.24 | 4.88 | 5.53 | -0.03 | 0.2698 | 0 | 44 |
| power_2 (hand-made) | 10.78 | 5.26 | 5.85 | -0.11 | 0.2992 | 0 | 57 |
| power_4 (hand-made) | 13.55 | 7.81 | 7.76 | -0.23 | 0.4522 | 0 | 60 |
| edm_7 (hand-made) | 15.05 | 10.20 | 9.48 | -0.40 | 0.5971 | 0 | 60 |
| geometric (hand-made) | 12.03 | 7.60 | 7.27 | -0.47 | 0.4114 | 0 | 57 |
| two_piece (hand-made) | 9.61 | 5.05 | 5.46 | -0.19 | 0.2648 | 0 | 19 |
| shared (learned) | 9.06 | 4.77 | 5.22 | -0.30 | 0.2603 | 34 | 17 |
| network (learned) | 8.97 | 4.23 | 4.78 | -0.76 | 0.2892 | 50 | 1 |
| per layout (learned) | 8.97 | 4.23 | 4.76 | -0.08 | 0.2912 | 50 | 0 |

#### 8 steps

| Schedule | Worst absolute error over 60 layouts (pp) | Median absolute error (pp) | Mean absolute error (pp) | Most negative error, i.e. worst under-production (pp) | Median sliced Wasserstein | Layouts where it beats the best hand-made schedule | Layouts where it loses to the best hand-made schedule |
|---|---|---|---|---|---|---|---|
| uniform (hand-made) | 15.08 | 6.50 | 7.13 | +0.76 | 0.3431 | 0 | 56 |
| quadratic (hand-made) | 7.56 | 2.97 | 3.55 | +0.28 | 0.1460 | 0 | 38 |
| power_1.5 (hand-made) | 6.32 | 2.64 | 3.07 | -0.04 | 0.1332 | 0 | 35 |
| power_2 (hand-made) | 6.28 | 2.80 | 3.19 | -0.16 | 0.1418 | 0 | 56 |
| power_4 (hand-made) | 7.82 | 3.89 | 4.41 | -0.34 | 0.2130 | 0 | 60 |
| edm_7 (hand-made) | 8.67 | 4.71 | 5.04 | -0.42 | 0.2531 | 0 | 60 |
| geometric (hand-made) | 6.01 | 3.11 | 3.46 | -0.53 | 0.1643 | 0 | 49 |
| two_piece (hand-made) | 5.51 | 2.57 | 2.91 | -0.25 | 0.1273 | 0 | 22 |
| shared (learned) | 4.99 | 2.36 | 2.67 | -0.30 | 0.1175 | 32 | 15 |
| network (learned) | 4.88 | 2.11 | 2.43 | -0.75 | 0.1283 | 46 | 1 |
| per layout (learned) | 4.88 | 2.11 | 2.42 | -0.27 | 0.1298 | 46 | 1 |

#### 16 steps

| Schedule | Worst absolute error over 60 layouts (pp) | Median absolute error (pp) | Mean absolute error (pp) | Most negative error, i.e. worst under-production (pp) | Median sliced Wasserstein | Layouts where it beats the best hand-made schedule | Layouts where it loses to the best hand-made schedule |
|---|---|---|---|---|---|---|---|
| uniform (hand-made) | 11.58 | 4.28 | 5.02 | +0.23 | 0.2069 | 0 | 53 |
| quadratic (hand-made) | 4.23 | 1.62 | 1.86 | +0.09 | 0.0739 | 0 | 31 |
| power_1.5 (hand-made) | 3.41 | 1.28 | 1.59 | -0.11 | 0.0644 | 0 | 26 |
| power_2 (hand-made) | 3.34 | 1.32 | 1.63 | -0.20 | 0.0670 | 0 | 37 |
| power_4 (hand-made) | 4.31 | 1.98 | 2.26 | -0.35 | 0.1001 | 0 | 60 |
| edm_7 (hand-made) | 4.47 | 2.14 | 2.43 | -0.40 | 0.1100 | 0 | 60 |
| geometric (hand-made) | 2.93 | 1.45 | 1.62 | -0.42 | 0.0724 | 0 | 27 |
| two_piece (hand-made) | 2.93 | 1.30 | 1.49 | -0.23 | 0.0609 | 0 | 11 |
| shared (learned) | 2.86 | 1.11 | 1.39 | -0.17 | 0.0555 | 0 | 1 |
| network (learned) | 2.53 | 1.01 | 1.20 | -0.58 | 0.0612 | 26 | 1 |
| per layout (learned) | 2.53 | 1.02 | 1.19 | -0.12 | 0.0629 | 29 | 0 |

#### 32 steps

| Schedule | Worst absolute error over 60 layouts (pp) | Median absolute error (pp) | Mean absolute error (pp) | Most negative error, i.e. worst under-production (pp) | Median sliced Wasserstein | Layouts where it beats the best hand-made schedule | Layouts where it loses to the best hand-made schedule |
|---|---|---|---|---|---|---|---|
| uniform (hand-made) | 8.16 | 2.82 | 3.24 | +0.08 | 0.1289 | 0 | 48 |
| quadratic (hand-made) | 2.29 | 0.82 | 0.96 | -0.04 | 0.0372 | 0 | 29 |
| power_1.5 (hand-made) | 1.77 | 0.72 | 0.80 | -0.15 | 0.0324 | 0 | 18 |
| power_2 (hand-made) | 1.73 | 0.73 | 0.82 | -0.20 | 0.0335 | 0 | 11 |
| power_4 (hand-made) | 2.24 | 0.99 | 1.14 | -0.28 | 0.0478 | 0 | 58 |
| edm_7 (hand-made) | 2.24 | 1.04 | 1.18 | -0.32 | 0.0505 | 0 | 58 |
| geometric (hand-made) | 1.46 | 0.74 | 0.79 | -0.31 | 0.0342 | 0 | 16 |
| two_piece (hand-made) | 1.54 | 0.68 | 0.75 | -0.22 | 0.0308 | 0 | 0 |
| shared (learned) | 1.31 | 0.61 | 0.68 | -0.28 | 0.0288 | 0 | 5 |
| network (learned) | 1.29 | 0.52 | 0.60 | -0.44 | 0.0312 | 0 | 1 |
| per layout (learned) | 1.29 | 0.51 | 0.60 | -0.30 | 0.0330 | 1 | 1 |

### B. The 12 course development cases, every schedule, step count and score

Mean absolute rare-region error over the 12 cases (pp). In parentheses: (cases significantly better than the quadratic schedule / cases significantly worse than the quadratic schedule), out of 12, using paired 95% intervals on the shared starting points.

#### Sampler uses the exact score (the formula)

| Steps | uniform (hand-made) | quadratic (hand-made) | power_2 (hand-made) | geometric (hand-made) | two_piece (hand-made) | shared (learned) | network (learned) |
|---|---|---|---|---|---|---|---|
| 4 | 12.12 (0/12) | 8.27 | 7.54 (6/2) | 9.06 (6/6) | 7.10 (7/1) | 6.72 (9/0) | 6.44 (12/0) |
| 8 | 9.23 (0/12) | 4.77 | 4.24 (6/2) | 4.57 (6/6) | 3.94 (6/2) | 3.60 (9/1) | 3.39 (12/0) |
| 16 | 6.63 (0/12) | 2.58 | 2.27 (6/3) | 2.26 (6/6) | 2.10 (6/3) | 1.92 (10/0) | 1.75 (12/0) |
| 32 | 4.33 (0/12) | 1.35 | 1.18 (6/3) | 1.13 (6/6) | 1.10 (6/2) | 0.95 (6/2) | 0.86 (11/0) |

#### Sampler uses the learned score (M5 network)

| Steps | uniform (hand-made) | quadratic (hand-made) | power_2 (hand-made) | geometric (hand-made) | two_piece (hand-made) | shared (learned) | network (learned) |
|---|---|---|---|---|---|---|---|
| 4 | 12.16 (0/12) | 8.24 | 7.65 (6/6) | 9.26 (6/6) | 7.07 (6/3) | 6.68 (8/0) | 6.31 (12/0) |
| 8 | 9.34 (0/12) | 4.80 | 4.41 (6/4) | 4.69 (6/6) | 4.03 (6/3) | 3.68 (9/0) | 3.44 (12/0) |
| 16 | 6.63 (0/12) | 2.69 | 2.38 (6/4) | 2.36 (6/6) | 2.17 (6/4) | 1.98 (10/0) | 1.79 (12/0) |
| 32 | 4.34 (0/12) | 1.42 | 1.23 (6/4) | 1.20 (6/6) | 1.14 (6/3) | 1.01 (7/1) | 0.96 (9/0) |

### C. Every layout, every schedule and step count

Signed rare-region error (pp) on 100,000 fresh starting points per layout. Separation is the distance of each blob from the centre; rare weight is the share of real points that come from the rare blob; true share is the closed-form rare-region probability.

#### 4 steps

| Separation | Rare weight | True share | uniform (hand-made) | quadratic (hand-made) | power_1.5 (hand-made) | power_2 (hand-made) | power_4 (hand-made) | edm_7 (hand-made) | geometric (hand-made) | two_piece (hand-made) | shared (learned) | network (learned) | per layout (learned) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.4 | 0.5% | 16.79% | +7.42 | +6.01 | +4.69 | +4.80 | +5.59 | +5.95 | +4.94 | +4.39 | +4.19 | +3.97 | +3.98 |
| 0.4 | 1.0% | 17.02% | +7.44 | +6.16 | +4.84 | +4.96 | +5.78 | +6.09 | +5.13 | +4.54 | +4.35 | +4.14 | +4.14 |
| 0.4 | 2.0% | 17.48% | +6.81 | +5.57 | +4.33 | +4.45 | +5.17 | +5.48 | +4.55 | +4.06 | +3.86 | +3.67 | +3.67 |
| 0.4 | 5.0% | 18.86% | +6.24 | +5.23 | +4.11 | +4.18 | +4.78 | +5.01 | +4.21 | +3.87 | +3.68 | +3.47 | +3.48 |
| 0.4 | 10.0% | 21.15% | +4.49 | +3.80 | +2.91 | +2.93 | +3.27 | +3.40 | +2.86 | +2.70 | +2.55 | +2.29 | +2.30 |
| 0.4 | 20.0% | 25.75% | +0.57 | +0.48 | -0.03 | -0.11 | -0.23 | -0.40 | -0.47 | -0.19 | -0.30 | -0.76 | -0.08 |
| 0.6 | 0.5% | 10.35% | +12.88 | +10.32 | +8.24 | +8.56 | +10.08 | +10.77 | +9.03 | +7.73 | +7.35 | +7.20 | +7.19 |
| 0.6 | 1.0% | 10.69% | +12.86 | +10.28 | +8.22 | +8.53 | +10.04 | +10.75 | +9.02 | +7.69 | +7.34 | +7.12 | +7.12 |
| 0.6 | 2.0% | 11.38% | +12.31 | +9.84 | +7.98 | +8.27 | +9.60 | +10.20 | +8.67 | +7.49 | +7.16 | +6.98 | +6.97 |
| 0.6 | 5.0% | 13.44% | +10.99 | +8.85 | +7.14 | +7.35 | +8.56 | +9.08 | +7.70 | +6.70 | +6.38 | +6.21 | +6.21 |
| 0.6 | 10.0% | 16.87% | +8.52 | +7.01 | +5.75 | +5.86 | +6.65 | +6.95 | +5.99 | +5.37 | +5.10 | +4.95 | +4.94 |
| 0.6 | 20.0% | 23.75% | +3.02 | +2.55 | +1.79 | +1.75 | +1.76 | +1.67 | +1.41 | +1.53 | +1.37 | +1.01 | +0.95 |
| 0.8 | 0.5% | 5.44% | +16.69 | +12.80 | +10.24 | +10.71 | +12.88 | +14.02 | +11.51 | +9.61 | +9.06 | +8.95 | +8.94 |
| 0.8 | 1.0% | 5.87% | +16.26 | +12.51 | +9.99 | +10.48 | +12.60 | +13.68 | +11.39 | +9.36 | +8.88 | +8.75 | +8.75 |
| 0.8 | 2.0% | 6.71% | +16.15 | +12.35 | +10.00 | +10.41 | +12.49 | +13.56 | +11.24 | +9.42 | +8.93 | +8.82 | +8.82 |
| 0.8 | 5.0% | 9.25% | +14.05 | +10.79 | +8.82 | +9.15 | +10.86 | +11.79 | +9.85 | +8.27 | +7.87 | +7.81 | +7.81 |
| 0.8 | 10.0% | 13.49% | +11.01 | +8.61 | +7.22 | +7.39 | +8.58 | +9.21 | +7.83 | +6.79 | +6.46 | +6.42 | +6.41 |
| 0.8 | 20.0% | 21.95% | +4.87 | +3.85 | +3.01 | +3.01 | +3.25 | +3.32 | +2.83 | +2.68 | +2.44 | +2.25 | +2.21 |
| 1.0 | 0.5% | 2.59% | +18.06 | +13.01 | +10.15 | +10.78 | +13.55 | +15.05 | +12.03 | +9.43 | +8.85 | +8.77 | +8.78 |
| 1.0 | 1.0% | 3.06% | +17.78 | +12.86 | +10.19 | +10.75 | +13.44 | +14.98 | +12.01 | +9.51 | +8.92 | +8.84 | +8.85 |
| 1.0 | 2.0% | 3.99% | +17.28 | +12.57 | +10.19 | +10.69 | +13.21 | +14.69 | +11.94 | +9.58 | +8.99 | +8.97 | +8.97 |
| 1.0 | 5.0% | 6.80% | +15.37 | +11.34 | +9.44 | +9.77 | +11.95 | +13.22 | +10.91 | +8.92 | +8.44 | +8.44 | +8.44 |
| 1.0 | 10.0% | 11.48% | +12.27 | +9.14 | +7.83 | +8.05 | +9.59 | +10.60 | +8.85 | +7.42 | +7.02 | +7.01 | +7.01 |
| 1.0 | 20.0% | 20.84% | +5.84 | +4.42 | +3.61 | +3.61 | +4.03 | +4.33 | +3.59 | +3.31 | +3.01 | +2.93 | +2.90 |
| 1.2 | 0.5% | 1.25% | +18.03 | +11.98 | +9.37 | +9.94 | +13.05 | +15.02 | +11.49 | +8.68 | +8.05 | +8.03 | +8.04 |
| 1.2 | 1.0% | 1.74% | +17.46 | +11.60 | +9.21 | +9.74 | +12.81 | +14.73 | +11.34 | +8.58 | +8.02 | +8.01 | +8.01 |
| 1.2 | 2.0% | 2.72% | +17.02 | +11.50 | +9.50 | +9.92 | +12.78 | +14.62 | +11.57 | +8.92 | +8.37 | +8.38 | +8.37 |
| 1.2 | 5.0% | 5.65% | +15.18 | +10.55 | +9.05 | +9.35 | +11.78 | +13.54 | +10.84 | +8.61 | +8.13 | +8.12 | +8.12 |
| 1.2 | 10.0% | 10.53% | +12.34 | +8.68 | +7.66 | +7.87 | +9.66 | +11.02 | +9.03 | +7.40 | +6.99 | +6.96 | +6.95 |
| 1.2 | 20.0% | 20.30% | +6.36 | +4.60 | +3.93 | +3.93 | +4.57 | +5.03 | +4.19 | +3.67 | +3.36 | +3.34 | +3.32 |
| 1.6 | 0.5% | 0.56% | +15.30 | +8.48 | +6.67 | +7.09 | +10.45 | +13.11 | +9.24 | +6.17 | +5.64 | +5.61 | +5.61 |
| 1.6 | 1.0% | 1.06% | +14.68 | +8.38 | +6.91 | +7.28 | +10.52 | +13.27 | +9.50 | +6.54 | +6.02 | +5.93 | +5.92 |
| 1.6 | 2.0% | 2.06% | +14.41 | +8.41 | +7.28 | +7.63 | +10.77 | +13.49 | +9.90 | +7.07 | +6.55 | +6.40 | +6.41 |
| 1.6 | 5.0% | 5.05% | +13.19 | +8.07 | +7.34 | +7.66 | +10.42 | +12.98 | +9.89 | +7.30 | +6.88 | +6.57 | +6.57 |
| 1.6 | 10.0% | 10.04% | +10.80 | +7.00 | +6.51 | +6.79 | +8.83 | +10.76 | +8.47 | +6.57 | +6.18 | +5.93 | +5.95 |
| 1.6 | 20.0% | 20.02% | +6.17 | +4.14 | +3.82 | +3.89 | +4.72 | +5.57 | +4.49 | +3.80 | +3.45 | +3.36 | +3.34 |
| 2.0 | 0.5% | 0.50% | +12.03 | +5.65 | +4.84 | +5.09 | +8.26 | +11.72 | +7.54 | +4.67 | +4.25 | +3.96 | +3.96 |
| 2.0 | 1.0% | 1.00% | +11.53 | +5.71 | +5.14 | +5.46 | +8.45 | +11.83 | +7.94 | +5.19 | +4.77 | +4.38 | +4.38 |
| 2.0 | 2.0% | 2.00% | +11.46 | +6.13 | +5.78 | +6.13 | +9.08 | +12.48 | +8.72 | +5.94 | +5.55 | +4.98 | +5.00 |
| 2.0 | 5.0% | 5.00% | +10.26 | +5.89 | +5.74 | +6.13 | +8.87 | +11.91 | +8.71 | +6.06 | +5.74 | +5.05 | +5.05 |
| 2.0 | 10.0% | 10.00% | +8.72 | +5.47 | +5.46 | +5.81 | +7.94 | +10.20 | +7.85 | +5.81 | +5.58 | +4.94 | +4.93 |
| 2.0 | 20.0% | 20.00% | +5.21 | +3.37 | +3.29 | +3.43 | +4.42 | +5.52 | +4.33 | +3.41 | +3.19 | +2.94 | +2.93 |
| 2.4 | 0.5% | 0.50% | +8.98 | +3.80 | +3.63 | +3.91 | +6.70 | +10.57 | +6.46 | +3.83 | +3.49 | +2.96 | +2.97 |
| 2.4 | 1.0% | 1.00% | +8.81 | +4.18 | +4.14 | +4.50 | +7.29 | +11.02 | +7.18 | +4.48 | +4.18 | +3.47 | +3.47 |
| 2.4 | 2.0% | 2.00% | +8.56 | +4.35 | +4.39 | +4.85 | +7.67 | +11.39 | +7.67 | +4.91 | +4.66 | +3.76 | +3.76 |
| 2.4 | 5.0% | 5.00% | +8.15 | +4.74 | +4.91 | +5.43 | +8.06 | +11.23 | +8.14 | +5.55 | +5.39 | +4.32 | +4.32 |
| 2.4 | 10.0% | 10.00% | +6.62 | +4.13 | +4.33 | +4.78 | +6.93 | +9.35 | +7.03 | +4.85 | +4.76 | +3.79 | +3.79 |
| 2.4 | 20.0% | 20.00% | +4.22 | +2.75 | +2.82 | +3.06 | +4.19 | +5.40 | +4.24 | +3.12 | +2.97 | +2.48 | +2.48 |
| 3.2 | 0.5% | 0.50% | +4.58 | +2.00 | +2.19 | +2.66 | +4.90 | +8.73 | +5.11 | +2.80 | +2.66 | +1.73 | +1.73 |
| 3.2 | 1.0% | 1.00% | +4.72 | +2.44 | +2.69 | +3.21 | +5.62 | +9.19 | +5.91 | +3.37 | +3.34 | +2.18 | +2.18 |
| 3.2 | 2.0% | 2.00% | +4.61 | +2.66 | +3.02 | +3.60 | +6.10 | +9.45 | +6.40 | +3.76 | +3.80 | +2.42 | +2.42 |
| 3.2 | 5.0% | 5.00% | +4.54 | +3.04 | +3.42 | +4.00 | +6.48 | +9.19 | +6.76 | +4.13 | +4.32 | +2.85 | +2.85 |
| 3.2 | 10.0% | 10.00% | +4.13 | +2.97 | +3.35 | +3.90 | +6.01 | +8.13 | +6.22 | +3.99 | +4.22 | +2.83 | +2.85 |
| 3.2 | 20.0% | 20.00% | +2.61 | +1.96 | +2.17 | +2.49 | +3.73 | +4.82 | +3.85 | +2.56 | +2.68 | +1.81 | +1.81 |
| 4.0 | 0.5% | 0.50% | +2.34 | +1.31 | +1.59 | +2.00 | +4.05 | +7.06 | +4.43 | +2.12 | +2.23 | +1.17 | +1.18 |
| 4.0 | 1.0% | 1.00% | +2.51 | +1.63 | +1.91 | +2.39 | +4.45 | +7.27 | +4.78 | +2.52 | +2.70 | +1.46 | +1.46 |
| 4.0 | 2.0% | 2.00% | +2.52 | +1.84 | +2.19 | +2.72 | +4.98 | +7.48 | +5.30 | +2.80 | +3.18 | +1.67 | +1.66 |
| 4.0 | 5.0% | 5.00% | +2.54 | +2.06 | +2.46 | +2.97 | +5.17 | +7.22 | +5.43 | +3.01 | +3.49 | +1.89 | +1.89 |
| 4.0 | 10.0% | 10.00% | +2.43 | +2.12 | +2.51 | +2.98 | +4.82 | +6.35 | +5.03 | +2.97 | +3.49 | +1.94 | +1.93 |
| 4.0 | 20.0% | 20.00% | +1.61 | +1.43 | +1.69 | +1.99 | +3.10 | +3.99 | +3.24 | +1.98 | +2.28 | +1.32 | +1.31 |

#### 8 steps

| Separation | Rare weight | True share | uniform (hand-made) | quadratic (hand-made) | power_1.5 (hand-made) | power_2 (hand-made) | power_4 (hand-made) | edm_7 (hand-made) | geometric (hand-made) | two_piece (hand-made) | shared (learned) | network (learned) | per layout (learned) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.4 | 0.5% | 16.79% | +6.74 | +3.80 | +3.04 | +2.95 | +3.58 | +3.84 | +2.59 | +2.57 | +2.33 | +2.18 | +2.18 |
| 0.4 | 1.0% | 17.02% | +6.81 | +4.03 | +3.22 | +3.14 | +3.75 | +4.00 | +2.82 | +2.80 | +2.57 | +2.43 | +2.43 |
| 0.4 | 2.0% | 17.48% | +6.22 | +3.60 | +2.85 | +2.78 | +3.34 | +3.56 | +2.47 | +2.48 | +2.25 | +2.11 | +2.11 |
| 0.4 | 5.0% | 18.86% | +5.78 | +3.52 | +2.87 | +2.79 | +3.24 | +3.41 | +2.47 | +2.48 | +2.28 | +2.11 | +2.11 |
| 0.4 | 10.0% | 21.15% | +4.27 | +2.61 | +2.07 | +1.97 | +2.24 | +2.34 | +1.67 | +1.75 | +1.59 | +1.40 | +1.40 |
| 0.4 | 20.0% | 25.75% | +0.81 | +0.28 | -0.04 | -0.16 | -0.34 | -0.42 | -0.53 | -0.25 | -0.30 | -0.75 | -0.27 |
| 0.6 | 0.5% | 10.35% | +11.57 | +6.47 | +5.27 | +5.20 | +6.38 | +6.93 | +4.77 | +4.53 | +4.13 | +3.98 | +3.97 |
| 0.6 | 1.0% | 10.69% | +11.51 | +6.48 | +5.34 | +5.25 | +6.42 | +6.92 | +4.85 | +4.64 | +4.22 | +4.07 | +4.07 |
| 0.6 | 2.0% | 11.38% | +11.01 | +6.27 | +5.16 | +5.06 | +6.23 | +6.76 | +4.68 | +4.46 | +4.09 | +3.97 | +3.97 |
| 0.6 | 5.0% | 13.44% | +9.96 | +5.70 | +4.68 | +4.62 | +5.60 | +6.04 | +4.27 | +4.08 | +3.73 | +3.64 | +3.63 |
| 0.6 | 10.0% | 16.87% | +7.90 | +4.79 | +3.94 | +3.88 | +4.56 | +4.86 | +3.53 | +3.50 | +3.19 | +3.06 | +3.07 |
| 0.6 | 20.0% | 23.75% | +3.12 | +1.79 | +1.31 | +1.21 | +1.24 | +1.23 | +0.79 | +1.01 | +0.86 | +0.55 | +0.49 |
| 0.8 | 0.5% | 5.44% | +14.57 | +7.56 | +6.24 | +6.18 | +7.82 | +8.67 | +5.86 | +5.41 | +4.86 | +4.74 | +4.73 |
| 0.8 | 1.0% | 5.87% | +14.17 | +7.45 | +6.14 | +6.09 | +7.73 | +8.47 | +5.82 | +5.36 | +4.85 | +4.75 | +4.75 |
| 0.8 | 2.0% | 6.71% | +14.07 | +7.53 | +6.32 | +6.28 | +7.79 | +8.53 | +6.01 | +5.51 | +4.99 | +4.88 | +4.88 |
| 0.8 | 5.0% | 9.25% | +12.26 | +6.60 | +5.52 | +5.51 | +6.91 | +7.55 | +5.29 | +4.88 | +4.42 | +4.34 | +4.34 |
| 0.8 | 10.0% | 13.49% | +9.81 | +5.65 | +4.76 | +4.73 | +5.83 | +6.25 | +4.53 | +4.28 | +3.89 | +3.81 | +3.81 |
| 0.8 | 20.0% | 21.95% | +4.63 | +2.63 | +2.09 | +2.01 | +2.24 | +2.34 | +1.68 | +1.75 | +1.53 | +1.37 | +1.30 |
| 1.0 | 0.5% | 2.59% | +15.08 | +6.91 | +5.58 | +5.59 | +7.52 | +8.49 | +5.44 | +4.84 | +4.32 | +4.26 | +4.26 |
| 1.0 | 1.0% | 3.06% | +14.88 | +7.02 | +5.77 | +5.75 | +7.71 | +8.59 | +5.58 | +4.97 | +4.45 | +4.38 | +4.38 |
| 1.0 | 2.0% | 3.99% | +14.45 | +7.05 | +5.86 | +5.91 | +7.78 | +8.67 | +5.79 | +5.17 | +4.65 | +4.62 | +4.62 |
| 1.0 | 5.0% | 6.80% | +13.00 | +6.65 | +5.62 | +5.69 | +7.35 | +8.18 | +5.72 | +5.10 | +4.62 | +4.61 | +4.61 |
| 1.0 | 10.0% | 11.48% | +10.51 | +5.63 | +4.83 | +4.89 | +6.22 | +6.84 | +4.93 | +4.45 | +4.02 | +4.01 | +4.01 |
| 1.0 | 20.0% | 20.84% | +5.33 | +2.92 | +2.38 | +2.33 | +2.74 | +2.94 | +2.13 | +2.09 | +1.81 | +1.74 | +1.69 |
| 1.2 | 0.5% | 1.25% | +14.22 | +5.89 | +4.67 | +4.70 | +6.70 | +7.74 | +4.67 | +4.03 | +3.52 | +3.49 | +3.49 |
| 1.2 | 1.0% | 1.74% | +13.84 | +5.80 | +4.70 | +4.78 | +6.75 | +7.77 | +4.83 | +4.12 | +3.63 | +3.61 | +3.61 |
| 1.2 | 2.0% | 2.72% | +13.49 | +6.09 | +5.09 | +5.18 | +7.17 | +8.12 | +5.34 | +4.60 | +4.12 | +4.11 | +4.11 |
| 1.2 | 5.0% | 5.65% | +12.21 | +5.91 | +5.07 | +5.22 | +7.04 | +7.92 | +5.49 | +4.72 | +4.26 | +4.25 | +4.26 |
| 1.2 | 10.0% | 10.53% | +10.02 | +5.29 | +4.62 | +4.78 | +6.20 | +6.86 | +5.02 | +4.41 | +3.95 | +3.94 | +3.94 |
| 1.2 | 20.0% | 20.30% | +5.51 | +2.88 | +2.47 | +2.50 | +3.08 | +3.32 | +2.42 | +2.28 | +2.00 | +1.97 | +1.96 |
| 1.6 | 0.5% | 0.56% | +10.59 | +3.34 | +2.70 | +2.85 | +4.53 | +5.51 | +3.14 | +2.38 | +2.01 | +2.01 | +2.00 |
| 1.6 | 1.0% | 1.06% | +10.28 | +3.64 | +3.04 | +3.23 | +5.01 | +5.91 | +3.66 | +2.83 | +2.46 | +2.42 | +2.42 |
| 1.6 | 2.0% | 2.06% | +10.03 | +3.88 | +3.38 | +3.63 | +5.46 | +6.44 | +4.19 | +3.31 | +2.93 | +2.85 | +2.84 |
| 1.6 | 5.0% | 5.05% | +9.28 | +4.14 | +3.73 | +4.01 | +5.86 | +6.80 | +4.70 | +3.77 | +3.38 | +3.26 | +3.26 |
| 1.6 | 10.0% | 10.04% | +7.78 | +3.81 | +3.50 | +3.76 | +5.37 | +6.10 | +4.40 | +3.61 | +3.26 | +3.08 | +3.09 |
| 1.6 | 20.0% | 20.02% | +4.81 | +2.50 | +2.30 | +2.41 | +3.13 | +3.47 | +2.62 | +2.29 | +2.00 | +1.95 | +1.94 |
| 2.0 | 0.5% | 0.50% | +7.05 | +1.95 | +1.71 | +1.88 | +3.37 | +4.25 | +2.43 | +1.71 | +1.50 | +1.39 | +1.37 |
| 2.0 | 1.0% | 1.00% | +6.81 | +2.26 | +2.05 | +2.30 | +3.85 | +4.74 | +2.95 | +2.15 | +1.89 | +1.72 | +1.72 |
| 2.0 | 2.0% | 2.00% | +6.95 | +2.66 | +2.47 | +2.80 | +4.53 | +5.49 | +3.63 | +2.68 | +2.39 | +2.11 | +2.12 |
| 2.0 | 5.0% | 5.00% | +6.26 | +2.67 | +2.58 | +2.91 | +4.73 | +5.68 | +3.88 | +2.86 | +2.58 | +2.20 | +2.20 |
| 2.0 | 10.0% | 10.00% | +5.62 | +3.01 | +2.98 | +3.29 | +4.78 | +5.51 | +4.11 | +3.26 | +3.00 | +2.65 | +2.65 |
| 2.0 | 20.0% | 20.00% | +3.55 | +1.88 | +1.84 | +2.03 | +2.85 | +3.22 | +2.43 | +2.00 | +1.80 | +1.57 | +1.58 |
| 2.4 | 0.5% | 0.50% | +4.43 | +1.32 | +1.28 | +1.51 | +2.77 | +3.51 | +2.15 | +1.48 | +1.27 | +1.03 | +1.02 |
| 2.4 | 1.0% | 1.00% | +4.52 | +1.64 | +1.64 | +1.88 | +3.32 | +4.17 | +2.66 | +1.87 | +1.69 | +1.33 | +1.33 |
| 2.4 | 2.0% | 2.00% | +4.42 | +1.85 | +1.90 | +2.20 | +3.74 | +4.60 | +3.09 | +2.20 | +2.02 | +1.61 | +1.60 |
| 2.4 | 5.0% | 5.00% | +4.46 | +2.25 | +2.36 | +2.72 | +4.42 | +5.29 | +3.81 | +2.76 | +2.58 | +1.97 | +1.97 |
| 2.4 | 10.0% | 10.00% | +3.79 | +2.05 | +2.17 | +2.52 | +3.93 | +4.68 | +3.41 | +2.56 | +2.43 | +1.82 | +1.82 |
| 2.4 | 20.0% | 20.00% | +2.53 | +1.49 | +1.58 | +1.76 | +2.55 | +2.97 | +2.28 | +1.77 | +1.65 | +1.32 | +1.32 |
| 3.2 | 0.5% | 0.50% | +1.66 | +0.72 | +0.80 | +0.98 | +1.97 | +2.62 | +1.65 | +1.02 | +0.95 | +0.62 | +0.62 |
| 3.2 | 1.0% | 1.00% | +1.92 | +1.02 | +1.14 | +1.38 | +2.53 | +3.23 | +2.17 | +1.43 | +1.38 | +0.89 | +0.89 |
| 3.2 | 2.0% | 2.00% | +1.93 | +1.14 | +1.32 | +1.60 | +2.92 | +3.66 | +2.54 | +1.64 | +1.66 | +1.01 | +1.01 |
| 3.2 | 5.0% | 5.00% | +2.09 | +1.41 | +1.65 | +1.96 | +3.37 | +4.11 | +3.02 | +1.98 | +2.08 | +1.28 | +1.29 |
| 3.2 | 10.0% | 10.00% | +2.07 | +1.53 | +1.76 | +2.07 | +3.33 | +4.02 | +3.02 | +2.10 | +2.21 | +1.39 | +1.38 |
| 3.2 | 20.0% | 20.00% | +1.34 | +1.01 | +1.14 | +1.35 | +2.16 | +2.56 | +1.97 | +1.36 | +1.40 | +0.90 | +0.90 |
| 4.0 | 0.5% | 0.50% | +0.76 | +0.49 | +0.63 | +0.78 | +1.57 | +2.09 | +1.37 | +0.81 | +0.85 | +0.40 | +0.40 |
| 4.0 | 1.0% | 1.00% | +0.94 | +0.71 | +0.87 | +1.07 | +1.95 | +2.52 | +1.75 | +1.07 | +1.16 | +0.65 | +0.64 |
| 4.0 | 2.0% | 2.00% | +0.96 | +0.78 | +0.99 | +1.23 | +2.27 | +2.93 | +2.05 | +1.22 | +1.38 | +0.69 | +0.68 |
| 4.0 | 5.0% | 5.00% | +1.10 | +0.98 | +1.22 | +1.48 | +2.56 | +3.21 | +2.38 | +1.45 | +1.69 | +0.88 | +0.86 |
| 4.0 | 10.0% | 10.00% | +1.14 | +1.05 | +1.29 | +1.56 | +2.63 | +3.21 | +2.45 | +1.52 | +1.78 | +0.92 | +0.91 |
| 4.0 | 20.0% | 20.00% | +0.79 | +0.75 | +0.94 | +1.10 | +1.76 | +2.11 | +1.65 | +1.09 | +1.22 | +0.66 | +0.65 |

#### 16 steps

| Separation | Rare weight | True share | uniform (hand-made) | quadratic (hand-made) | power_1.5 (hand-made) | power_2 (hand-made) | power_4 (hand-made) | edm_7 (hand-made) | geometric (hand-made) | two_piece (hand-made) | shared (learned) | network (learned) | per layout (learned) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.4 | 0.5% | 16.79% | +5.67 | +2.12 | +1.60 | +1.53 | +1.91 | +1.96 | +1.22 | +1.35 | +1.35 | +1.08 | +1.08 |
| 0.4 | 1.0% | 17.02% | +5.84 | +2.37 | +1.86 | +1.80 | +2.19 | +2.22 | +1.49 | +1.60 | +1.61 | +1.34 | +1.34 |
| 0.4 | 2.0% | 17.48% | +5.31 | +2.07 | +1.62 | +1.55 | +1.86 | +1.90 | +1.25 | +1.35 | +1.36 | +1.14 | +1.13 |
| 0.4 | 5.0% | 18.86% | +5.09 | +2.19 | +1.76 | +1.69 | +1.96 | +1.98 | +1.41 | +1.54 | +1.55 | +1.29 | +1.29 |
| 0.4 | 10.0% | 21.15% | +3.81 | +1.62 | +1.28 | +1.20 | +1.37 | +1.37 | +0.94 | +1.08 | +1.10 | +0.83 | +0.83 |
| 0.4 | 20.0% | 25.75% | +0.90 | +0.09 | -0.11 | -0.20 | -0.35 | -0.40 | -0.42 | -0.23 | -0.17 | -0.58 | -0.12 |
| 0.6 | 0.5% | 10.35% | +9.58 | +3.64 | +2.85 | +2.76 | +3.52 | +3.62 | +2.29 | +2.43 | +2.39 | +2.03 | +2.03 |
| 0.6 | 1.0% | 10.69% | +9.56 | +3.71 | +2.99 | +2.91 | +3.60 | +3.71 | +2.48 | +2.60 | +2.57 | +2.22 | +2.22 |
| 0.6 | 2.0% | 11.38% | +9.22 | +3.62 | +2.90 | +2.82 | +3.52 | +3.62 | +2.39 | +2.51 | +2.47 | +2.08 | +2.08 |
| 0.6 | 5.0% | 13.44% | +8.32 | +3.31 | +2.67 | +2.60 | +3.20 | +3.29 | +2.19 | +2.30 | +2.28 | +1.95 | +1.95 |
| 0.6 | 10.0% | 16.87% | +6.78 | +2.98 | +2.45 | +2.35 | +2.80 | +2.83 | +2.00 | +2.13 | +2.12 | +1.80 | +1.80 |
| 0.6 | 20.0% | 23.75% | +2.92 | +1.13 | +0.79 | +0.69 | +0.72 | +0.66 | +0.38 | +0.57 | +0.64 | +0.22 | +0.11 |
| 0.8 | 0.5% | 5.44% | +11.58 | +4.12 | +3.30 | +3.24 | +4.18 | +4.31 | +2.79 | +2.84 | +2.79 | +2.39 | +2.40 |
| 0.8 | 1.0% | 5.87% | +11.32 | +4.12 | +3.26 | +3.18 | +4.16 | +4.35 | +2.77 | +2.80 | +2.73 | +2.40 | +2.40 |
| 0.8 | 2.0% | 6.71% | +11.20 | +4.23 | +3.41 | +3.34 | +4.31 | +4.47 | +2.93 | +2.93 | +2.86 | +2.53 | +2.53 |
| 0.8 | 5.0% | 9.25% | +9.76 | +3.71 | +2.99 | +2.94 | +3.77 | +3.92 | +2.60 | +2.62 | +2.55 | +2.27 | +2.27 |
| 0.8 | 10.0% | 13.49% | +8.01 | +3.33 | +2.69 | +2.67 | +3.32 | +3.44 | +2.35 | +2.39 | +2.32 | +2.06 | +2.06 |
| 0.8 | 20.0% | 21.95% | +4.03 | +1.62 | +1.21 | +1.14 | +1.33 | +1.33 | +0.83 | +0.98 | +0.99 | +0.73 | +0.66 |
| 1.0 | 0.5% | 2.59% | +11.27 | +3.51 | +2.81 | +2.78 | +3.71 | +3.89 | +2.41 | +2.38 | +2.27 | +2.00 | +2.00 |
| 1.0 | 1.0% | 3.06% | +11.15 | +3.53 | +2.80 | +2.78 | +3.76 | +3.95 | +2.46 | +2.41 | +2.34 | +2.07 | +2.07 |
| 1.0 | 2.0% | 3.99% | +10.88 | +3.65 | +3.00 | +2.98 | +3.93 | +4.16 | +2.70 | +2.64 | +2.50 | +2.25 | +2.25 |
| 1.0 | 5.0% | 6.80% | +9.88 | +3.60 | +2.99 | +2.98 | +3.97 | +4.18 | +2.74 | +2.67 | +2.56 | +2.35 | +2.34 |
| 1.0 | 10.0% | 11.48% | +8.13 | +3.22 | +2.69 | +2.69 | +3.52 | +3.69 | +2.49 | +2.41 | +2.31 | +2.13 | +2.13 |
| 1.0 | 20.0% | 20.84% | +4.34 | +1.65 | +1.29 | +1.25 | +1.58 | +1.62 | +1.04 | +1.10 | +1.05 | +0.87 | +0.85 |
| 1.2 | 0.5% | 1.25% | +9.90 | +2.69 | +2.13 | +2.12 | +2.93 | +3.10 | +1.88 | +1.82 | +1.74 | +1.54 | +1.54 |
| 1.2 | 1.0% | 1.74% | +9.60 | +2.67 | +2.16 | +2.17 | +3.03 | +3.24 | +1.98 | +1.88 | +1.76 | +1.59 | +1.59 |
| 1.2 | 2.0% | 2.72% | +9.50 | +2.98 | +2.44 | +2.46 | +3.46 | +3.72 | +2.34 | +2.18 | +2.03 | +1.87 | +1.87 |
| 1.2 | 5.0% | 5.65% | +8.69 | +3.04 | +2.54 | +2.59 | +3.61 | +3.88 | +2.53 | +2.35 | +2.19 | +2.07 | +2.07 |
| 1.2 | 10.0% | 10.53% | +7.29 | +2.89 | +2.50 | +2.57 | +3.43 | +3.65 | +2.53 | +2.35 | +2.19 | +2.09 | +2.09 |
| 1.2 | 20.0% | 20.30% | +4.21 | +1.67 | +1.41 | +1.41 | +1.80 | +1.87 | +1.30 | +1.30 | +1.22 | +1.11 | +1.08 |
| 1.6 | 0.5% | 0.56% | +6.01 | +1.28 | +1.06 | +1.10 | +1.69 | +1.85 | +1.08 | +0.96 | +0.85 | +0.79 | +0.79 |
| 1.6 | 1.0% | 1.06% | +5.92 | +1.48 | +1.25 | +1.33 | +2.05 | +2.27 | +1.38 | +1.20 | +1.03 | +0.98 | +0.98 |
| 1.6 | 2.0% | 2.06% | +5.79 | +1.74 | +1.57 | +1.66 | +2.53 | +2.74 | +1.80 | +1.54 | +1.35 | +1.29 | +1.29 |
| 1.6 | 5.0% | 5.05% | +5.56 | +2.03 | +1.88 | +2.00 | +2.92 | +3.20 | +2.23 | +1.92 | +1.69 | +1.64 | +1.64 |
| 1.6 | 10.0% | 10.04% | +4.93 | +1.89 | +1.77 | +1.90 | +2.83 | +3.09 | +2.16 | +1.83 | +1.58 | +1.53 | +1.52 |
| 1.6 | 20.0% | 20.02% | +3.13 | +1.34 | +1.25 | +1.32 | +1.83 | +1.95 | +1.40 | +1.26 | +1.11 | +1.05 | +1.05 |
| 2.0 | 0.5% | 0.50% | +3.16 | +0.70 | +0.66 | +0.72 | +1.26 | +1.44 | +0.85 | +0.67 | +0.55 | +0.50 | +0.50 |
| 2.0 | 1.0% | 1.00% | +3.23 | +0.87 | +0.83 | +0.93 | +1.59 | +1.81 | +1.13 | +0.89 | +0.73 | +0.68 | +0.69 |
| 2.0 | 2.0% | 2.00% | +3.42 | +1.15 | +1.13 | +1.24 | +2.03 | +2.29 | +1.51 | +1.19 | +1.02 | +0.93 | +0.93 |
| 2.0 | 5.0% | 5.00% | +3.15 | +1.12 | +1.13 | +1.31 | +2.17 | +2.48 | +1.67 | +1.30 | +1.02 | +0.91 | +0.91 |
| 2.0 | 10.0% | 10.00% | +3.25 | +1.53 | +1.57 | +1.77 | +2.62 | +2.88 | +2.13 | +1.76 | +1.45 | +1.33 | +1.33 |
| 2.0 | 20.0% | 20.00% | +2.04 | +0.99 | +1.01 | +1.10 | +1.59 | +1.76 | +1.29 | +1.11 | +0.93 | +0.85 | +0.85 |
| 2.4 | 0.5% | 0.50% | +1.72 | +0.50 | +0.51 | +0.59 | +1.04 | +1.22 | +0.78 | +0.60 | +0.47 | +0.41 | +0.40 |
| 2.4 | 1.0% | 1.00% | +1.83 | +0.68 | +0.72 | +0.82 | +1.39 | +1.63 | +1.06 | +0.83 | +0.68 | +0.57 | +0.58 |
| 2.4 | 2.0% | 2.00% | +1.91 | +0.84 | +0.89 | +1.03 | +1.69 | +1.92 | +1.34 | +1.04 | +0.84 | +0.72 | +0.72 |
| 2.4 | 5.0% | 5.00% | +2.07 | +1.04 | +1.12 | +1.29 | +2.14 | +2.45 | +1.73 | +1.31 | +1.08 | +0.92 | +0.93 |
| 2.4 | 10.0% | 10.00% | +1.83 | +0.93 | +1.04 | +1.21 | +1.99 | +2.30 | +1.64 | +1.24 | +1.01 | +0.82 | +0.82 |
| 2.4 | 20.0% | 20.00% | +1.34 | +0.77 | +0.82 | +0.92 | +1.43 | +1.60 | +1.19 | +0.95 | +0.78 | +0.69 | +0.68 |
| 3.2 | 0.5% | 0.50% | +0.58 | +0.31 | +0.36 | +0.42 | +0.76 | +0.89 | +0.61 | +0.44 | +0.36 | +0.27 | +0.27 |
| 3.2 | 1.0% | 1.00% | +0.74 | +0.47 | +0.54 | +0.65 | +1.11 | +1.31 | +0.90 | +0.66 | +0.53 | +0.42 | +0.43 |
| 3.2 | 2.0% | 2.00% | +0.75 | +0.52 | +0.62 | +0.73 | +1.30 | +1.55 | +1.07 | +0.75 | +0.63 | +0.44 | +0.44 |
| 3.2 | 5.0% | 5.00% | +0.88 | +0.65 | +0.78 | +0.95 | +1.66 | +1.92 | +1.41 | +0.97 | +0.79 | +0.57 | +0.58 |
| 3.2 | 10.0% | 10.00% | +0.97 | +0.76 | +0.90 | +1.07 | +1.79 | +2.06 | +1.53 | +1.08 | +0.92 | +0.68 | +0.69 |
| 3.2 | 20.0% | 20.00% | +0.59 | +0.48 | +0.56 | +0.68 | +1.14 | +1.32 | +1.00 | +0.70 | +0.58 | +0.41 | +0.41 |
| 4.0 | 0.5% | 0.50% | +0.23 | +0.18 | +0.24 | +0.30 | +0.64 | +0.77 | +0.53 | +0.31 | +0.25 | +0.15 | +0.15 |
| 4.0 | 1.0% | 1.00% | +0.40 | +0.34 | +0.43 | +0.53 | +0.89 | +1.06 | +0.77 | +0.54 | +0.46 | +0.30 | +0.30 |
| 4.0 | 2.0% | 2.00% | +0.35 | +0.33 | +0.43 | +0.55 | +1.05 | +1.24 | +0.89 | +0.53 | +0.47 | +0.28 | +0.28 |
| 4.0 | 5.0% | 5.00% | +0.51 | +0.49 | +0.62 | +0.75 | +1.30 | +1.52 | +1.12 | +0.73 | +0.67 | +0.42 | +0.41 |
| 4.0 | 10.0% | 10.00% | +0.50 | +0.51 | +0.63 | +0.78 | +1.38 | +1.61 | +1.21 | +0.74 | +0.70 | +0.43 | +0.42 |
| 4.0 | 20.0% | 20.00% | +0.37 | +0.38 | +0.46 | +0.57 | +0.99 | +1.12 | +0.88 | +0.55 | +0.51 | +0.33 | +0.32 |

#### 32 steps

| Separation | Rare weight | True share | uniform (hand-made) | quadratic (hand-made) | power_1.5 (hand-made) | power_2 (hand-made) | power_4 (hand-made) | edm_7 (hand-made) | geometric (hand-made) | two_piece (hand-made) | shared (learned) | network (learned) | per layout (learned) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.4 | 0.5% | 16.79% | +4.34 | +1.10 | +0.77 | +0.72 | +0.94 | +0.92 | +0.53 | +0.62 | +0.49 | +0.48 | +0.47 |
| 0.4 | 1.0% | 17.02% | +4.51 | +1.34 | +1.06 | +1.01 | +1.19 | +1.18 | +0.82 | +0.91 | +0.77 | +0.75 | +0.75 |
| 0.4 | 2.0% | 17.48% | +4.08 | +1.16 | +0.86 | +0.83 | +0.99 | +0.98 | +0.64 | +0.72 | +0.61 | +0.57 | +0.58 |
| 0.4 | 5.0% | 18.86% | +4.02 | +1.36 | +1.10 | +1.07 | +1.21 | +1.20 | +0.86 | +0.99 | +0.86 | +0.81 | +0.81 |
| 0.4 | 10.0% | 21.15% | +3.12 | +1.01 | +0.80 | +0.74 | +0.82 | +0.80 | +0.61 | +0.69 | +0.61 | +0.56 | +0.55 |
| 0.4 | 20.0% | 25.75% | +0.80 | -0.04 | -0.15 | -0.20 | -0.28 | -0.32 | -0.31 | -0.22 | -0.28 | -0.44 | -0.30 |
| 0.6 | 0.5% | 10.35% | +7.05 | +1.90 | +1.44 | +1.40 | +1.75 | +1.75 | +1.12 | +1.23 | +1.02 | +1.00 | +1.00 |
| 0.6 | 1.0% | 10.69% | +7.09 | +2.11 | +1.62 | +1.58 | +1.95 | +1.94 | +1.32 | +1.42 | +1.23 | +1.20 | +1.20 |
| 0.6 | 2.0% | 11.38% | +6.90 | +1.98 | +1.47 | +1.41 | +1.83 | +1.82 | +1.14 | +1.24 | +1.04 | +1.01 | +1.01 |
| 0.6 | 5.0% | 13.44% | +6.26 | +1.85 | +1.42 | +1.36 | +1.71 | +1.71 | +1.11 | +1.20 | +1.03 | +1.00 | +1.00 |
| 0.6 | 10.0% | 16.87% | +5.32 | +1.81 | +1.45 | +1.41 | +1.64 | +1.62 | +1.21 | +1.29 | +1.17 | +1.14 | +1.14 |
| 0.6 | 20.0% | 23.75% | +2.40 | +0.64 | +0.40 | +0.34 | +0.36 | +0.32 | +0.17 | +0.28 | +0.18 | +0.10 | -0.08 |
| 0.8 | 0.5% | 5.44% | +8.16 | +2.21 | +1.70 | +1.65 | +2.10 | +2.11 | +1.39 | +1.46 | +1.24 | +1.23 | +1.22 |
| 0.8 | 1.0% | 5.87% | +7.95 | +2.14 | +1.68 | +1.63 | +2.09 | +2.11 | +1.36 | +1.43 | +1.21 | +1.20 | +1.20 |
| 0.8 | 2.0% | 6.71% | +7.96 | +2.29 | +1.77 | +1.73 | +2.24 | +2.24 | +1.46 | +1.54 | +1.31 | +1.29 | +1.29 |
| 0.8 | 5.0% | 9.25% | +6.93 | +1.96 | +1.53 | +1.49 | +1.94 | +1.95 | +1.24 | +1.30 | +1.09 | +1.07 | +1.07 |
| 0.8 | 10.0% | 13.49% | +5.91 | +1.87 | +1.48 | +1.45 | +1.81 | +1.81 | +1.26 | +1.31 | +1.16 | +1.15 | +1.15 |
| 0.8 | 20.0% | 21.95% | +3.12 | +0.87 | +0.62 | +0.58 | +0.69 | +0.67 | +0.44 | +0.50 | +0.39 | +0.37 | +0.32 |
| 1.0 | 0.5% | 2.59% | +7.19 | +1.73 | +1.35 | +1.33 | +1.74 | +1.76 | +1.11 | +1.16 | +0.98 | +0.98 | +0.97 |
| 1.0 | 1.0% | 3.06% | +7.23 | +1.77 | +1.35 | +1.33 | +1.79 | +1.81 | +1.11 | +1.15 | +0.95 | +0.95 | +0.95 |
| 1.0 | 2.0% | 3.99% | +7.11 | +1.92 | +1.49 | +1.47 | +1.97 | +2.00 | +1.29 | +1.31 | +1.14 | +1.14 | +1.15 |
| 1.0 | 5.0% | 6.80% | +6.55 | +1.91 | +1.47 | +1.47 | +2.02 | +2.06 | +1.31 | +1.32 | +1.12 | +1.12 | +1.11 |
| 1.0 | 10.0% | 11.48% | +5.53 | +1.70 | +1.36 | +1.36 | +1.83 | +1.87 | +1.21 | +1.21 | +1.03 | +1.03 | +1.04 |
| 1.0 | 20.0% | 20.84% | +3.06 | +0.82 | +0.60 | +0.57 | +0.80 | +0.79 | +0.46 | +0.49 | +0.37 | +0.36 | +0.35 |
| 1.2 | 0.5% | 1.25% | +5.84 | +1.28 | +1.00 | +0.98 | +1.35 | +1.37 | +0.85 | +0.85 | +0.72 | +0.72 | +0.72 |
| 1.2 | 1.0% | 1.74% | +5.62 | +1.23 | +0.93 | +0.92 | +1.35 | +1.38 | +0.81 | +0.79 | +0.66 | +0.66 | +0.66 |
| 1.2 | 2.0% | 2.72% | +5.77 | +1.42 | +1.16 | +1.16 | +1.63 | +1.67 | +1.06 | +1.04 | +0.89 | +0.90 | +0.90 |
| 1.2 | 5.0% | 5.65% | +5.37 | +1.47 | +1.21 | +1.23 | +1.76 | +1.82 | +1.17 | +1.10 | +0.97 | +0.97 | +0.96 |
| 1.2 | 10.0% | 10.53% | +4.73 | +1.55 | +1.30 | +1.34 | +1.84 | +1.90 | +1.29 | +1.22 | +1.08 | +1.07 | +1.07 |
| 1.2 | 20.0% | 20.30% | +2.76 | +0.91 | +0.76 | +0.78 | +1.01 | +1.02 | +0.69 | +0.69 | +0.59 | +0.59 | +0.58 |
| 1.6 | 0.5% | 0.56% | +2.78 | +0.52 | +0.44 | +0.46 | +0.69 | +0.72 | +0.45 | +0.41 | +0.35 | +0.34 | +0.34 |
| 1.6 | 1.0% | 1.06% | +2.85 | +0.61 | +0.52 | +0.55 | +0.85 | +0.89 | +0.55 | +0.49 | +0.43 | +0.41 | +0.41 |
| 1.6 | 2.0% | 2.06% | +2.95 | +0.79 | +0.70 | +0.75 | +1.15 | +1.24 | +0.80 | +0.70 | +0.63 | +0.60 | +0.60 |
| 1.6 | 5.0% | 5.05% | +3.05 | +1.04 | +0.97 | +1.04 | +1.53 | +1.62 | +1.13 | +0.99 | +0.93 | +0.85 | +0.85 |
| 1.6 | 10.0% | 10.04% | +2.65 | +0.91 | +0.86 | +0.93 | +1.42 | +1.52 | +1.03 | +0.90 | +0.82 | +0.73 | +0.73 |
| 1.6 | 20.0% | 20.02% | +1.88 | +0.78 | +0.73 | +0.75 | +1.00 | +1.05 | +0.79 | +0.74 | +0.67 | +0.61 | +0.61 |
| 2.0 | 0.5% | 0.50% | +1.20 | +0.25 | +0.23 | +0.26 | +0.48 | +0.52 | +0.31 | +0.25 | +0.23 | +0.18 | +0.18 |
| 2.0 | 1.0% | 1.00% | +1.34 | +0.37 | +0.37 | +0.42 | +0.68 | +0.73 | +0.48 | +0.40 | +0.38 | +0.30 | +0.30 |
| 2.0 | 2.0% | 2.00% | +1.52 | +0.46 | +0.48 | +0.53 | +0.94 | +1.03 | +0.66 | +0.53 | +0.51 | +0.38 | +0.37 |
| 2.0 | 5.0% | 5.00% | +1.34 | +0.37 | +0.40 | +0.48 | +0.94 | +1.07 | +0.65 | +0.48 | +0.46 | +0.29 | +0.28 |
| 2.0 | 10.0% | 10.00% | +1.70 | +0.81 | +0.83 | +0.93 | +1.39 | +1.50 | +1.10 | +0.93 | +0.91 | +0.72 | +0.71 |
| 2.0 | 20.0% | 20.00% | +1.12 | +0.54 | +0.56 | +0.62 | +0.89 | +0.94 | +0.72 | +0.63 | +0.60 | +0.46 | +0.47 |
| 2.4 | 0.5% | 0.50% | +0.60 | +0.22 | +0.24 | +0.27 | +0.45 | +0.49 | +0.33 | +0.28 | +0.26 | +0.19 | +0.18 |
| 2.4 | 1.0% | 1.00% | +0.74 | +0.29 | +0.31 | +0.36 | +0.65 | +0.71 | +0.47 | +0.38 | +0.37 | +0.24 | +0.26 |
| 2.4 | 2.0% | 2.00% | +0.85 | +0.37 | +0.41 | +0.48 | +0.81 | +0.90 | +0.61 | +0.49 | +0.49 | +0.31 | +0.31 |
| 2.4 | 5.0% | 5.00% | +0.94 | +0.53 | +0.58 | +0.66 | +1.05 | +1.15 | +0.85 | +0.68 | +0.69 | +0.47 | +0.47 |
| 2.4 | 10.0% | 10.00% | +0.75 | +0.40 | +0.46 | +0.53 | +0.99 | +1.09 | +0.76 | +0.55 | +0.57 | +0.33 | +0.33 |
| 2.4 | 20.0% | 20.00% | +0.67 | +0.37 | +0.42 | +0.49 | +0.77 | +0.84 | +0.63 | +0.51 | +0.49 | +0.32 | +0.32 |
| 3.2 | 0.5% | 0.50% | +0.22 | +0.15 | +0.18 | +0.21 | +0.36 | +0.39 | +0.28 | +0.22 | +0.24 | +0.14 | +0.16 |
| 3.2 | 1.0% | 1.00% | +0.33 | +0.26 | +0.28 | +0.33 | +0.53 | +0.60 | +0.44 | +0.34 | +0.36 | +0.22 | +0.22 |
| 3.2 | 2.0% | 2.00% | +0.31 | +0.23 | +0.26 | +0.34 | +0.62 | +0.70 | +0.50 | +0.35 | +0.38 | +0.19 | +0.20 |
| 3.2 | 5.0% | 5.00% | +0.36 | +0.29 | +0.35 | +0.43 | +0.79 | +0.91 | +0.65 | +0.45 | +0.52 | +0.24 | +0.24 |
| 3.2 | 10.0% | 10.00% | +0.47 | +0.40 | +0.48 | +0.56 | +0.91 | +1.02 | +0.77 | +0.56 | +0.65 | +0.35 | +0.35 |
| 3.2 | 20.0% | 20.00% | +0.27 | +0.22 | +0.28 | +0.33 | +0.58 | +0.65 | +0.47 | +0.35 | +0.38 | +0.19 | +0.19 |
| 4.0 | 0.5% | 0.50% | +0.08 | +0.07 | +0.10 | +0.12 | +0.25 | +0.29 | +0.20 | +0.13 | +0.16 | +0.05 | +0.07 |
| 4.0 | 1.0% | 1.00% | +0.18 | +0.19 | +0.22 | +0.26 | +0.45 | +0.51 | +0.36 | +0.26 | +0.31 | +0.15 | +0.15 |
| 4.0 | 2.0% | 2.00% | +0.16 | +0.15 | +0.20 | +0.23 | +0.46 | +0.54 | +0.38 | +0.24 | +0.30 | +0.13 | +0.13 |
| 4.0 | 5.0% | 5.00% | +0.24 | +0.26 | +0.32 | +0.38 | +0.66 | +0.75 | +0.56 | +0.36 | +0.48 | +0.21 | +0.21 |
| 4.0 | 10.0% | 10.00% | +0.27 | +0.27 | +0.32 | +0.38 | +0.69 | +0.80 | +0.58 | +0.37 | +0.48 | +0.24 | +0.24 |
| 4.0 | 20.0% | 20.00% | +0.19 | +0.21 | +0.25 | +0.29 | +0.49 | +0.58 | +0.41 | +0.28 | +0.36 | +0.17 | +0.25 |
