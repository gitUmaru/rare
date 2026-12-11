# Learning where the steps go

> [!NOTE]
> Regenerate every number and figure here with `PYTHONPATH=src python -m experiments.learned_schedule_experiment`.
> The first run trains everything and takes about 25 minutes on a laptop CPU.
> Later runs reuse `results/learned_schedule/schedules.json` and `networks/`, and only re-evaluate (pass `--retrain` to refit).
> Results go to `results/learned_schedule/` and the two figures to `figures/learned_schedule_*.png`.

> [!WARNING]
> This uses the exact score and explicit Euler steps, as in `FACTOR_SWEEP.md`.
> Training uses the closed-form rare-region probability as its target, which exists only because this is a toy with a known answer.
> No final-case data is read.

## The question

`FACTOR_SWEEP.md` showed that where the steps go matters about as much as how many there are.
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

![Worst and median rare-region error, and median sliced Wasserstein, for 8 hand-made and 3 learned schedules](../figures/learned_schedule_performance.png)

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

## Figure 2: where the learned steps go

![Noise level at each of the 8 steps for hand-made, shared and network schedules](../figures/learned_schedule_grids.png)

The network learned a pattern without being told it:
- **Overlapping blobs** (separation 0.8) get most steps at low noise.
- **Far-apart blobs with a common rare component** (separation 4.0, rare 20%) get steps spread through the noisy start, close to the quadratic schedule.
- The shared schedule sits in between, close to `two_piece` at low noise.

This matches Result 4 in `SENSITIVITY_DIAGNOSTIC.md`, from a different method: damage happens late when blobs overlap, and is spread over the early part when they are far apart.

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
