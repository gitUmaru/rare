# Do the learned schedules transfer to the MNIST latent?

> [!NOTE]
> Regenerate with `PYTHONPATH=src python -m experiments.learned_schedule_mnist`.
> It takes about 10 seconds on a laptop CPU, with no GPU and no training.
> It reuses Umar's saved MNIST latents (`results/mnist/ae/latents.npz`), his trained score network (`results/mnist/diffusion/score_net.pt`), and the learned schedules in `results/learned_schedule/`.
> Results go to `results/learned_schedule_mnist/` and the figure to `figures/learned_schedule_mnist.png`.

> [!WARNING]
> The hand-made schedule results on this data are Umar's (`MNIST_REPLICATION.md`).
> They are rerun here only as same-run baselines, so every comparison is paired on the same starting points.
> Seed 0 reproduces Umar's numbers exactly (for example uniform +2.22 pp and `two_piece` +2.18 pp at 4 steps), which confirms the setup matches his.

## The question

`MNIST_REPLICATION.md` turned MNIST into the toy: an autoencoder maps each image to a 2D point, so the ten digits become ten blobs, with digit 7 cut down to make it rare.
Umar showed that fast sampling over-produces 7s there too.
This note asks whether the learned schedules, trained only on three-blob Gaussian layouts with the exact score, still help on this data, where:
- there are ten blobs, not three;
- the blobs are not Gaussian and the 7 blob is about 5 to 10 times more spread out than the others (standard deviation 1 to 2, against 0.2 to 0.3);
- the sampler uses a learned score, not the exact one;
- the walk starts at noise variance 64, not 16.

## What was compared

Five schedules at 4, 8, 16 and 32 steps, from 3 sets of 5,000 starting points (seeds 0, 1, 2).
Seed 0 is Umar's set.

| Schedule | What it is | Trained on MNIST? |
|---|---|---|
| uniform, quadratic, two_piece | the hand-made schedules, defined exactly as in Umar's `latent_diffusion.py` | not trained |
| shared (learned) | one schedule for every layout, from `LEARNED_SCHEDULE.md` | no, three-blob Gaussian layouts only |
| network (learned) | the schedule network from `LEARNED_SCHEDULE.md`, given a best-guess layout | no, three-blob Gaussian layouts only |

Two adaptations were fixed before any MNIST result was looked at:
- **Start variance 64.** A learned schedule is a list of step sizes in $\sigma = \sqrt v$ that add up to $\sigma_{\max}$. It is stretched by building it with $\sigma_{\max} = 8$ instead of 4, which keeps the fraction of the noise range that each step covers.
- **Network input.** The network expects the separation and rare weight of a three-blob layout. Its input here is a best guess:
  - rare weight = the share of 7s in the latent data, 0.23%, raised to 0.5%, the smallest value seen in training;
  - separation = the distance from the 7 centroid to the nearest other centroid (5.42), halved for the $\sigma$ stretch, and divided by $\sqrt 2$ (the rare-to-common distance in a training layout is $s\sqrt2$), giving 1.92.

The error is the generated share of points nearest the 7 centroid minus the reference share, in percentage points (pp).
Following Umar, the reference is the same learned model's own 512-step uniform run from the same starting points (0.32%, 0.22% and 0.36% for the three seeds).
There is no exact score for a learned latent, so this measures discretization error only.

## Short answer

- **Both learned schedules beat `two_piece` and uniform at every budget.** In all 3 seeds at 4, 8, 16 and 32 steps, the difference from `two_piece` is significant (paired 95% interval).
  At 8 steps the error is +0.52 pp for shared and +0.46 pp for the network, against +1.03 pp for `two_piece` and +1.11 pp for uniform.
- **But they only tie quadratic.** Quadratic gets +0.47 pp at 8 steps.
  From 8 steps up, neither learned schedule differs significantly from quadratic in any seed.
  At 4 steps quadratic is better than shared in all 3 seeds (+1.01 against +1.31 pp), and about equal to the network (+1.09 pp).
- **The shared schedule keeps the whole distribution in better shape.** At 8 steps its median sliced Wasserstein distance is 0.245, the lowest of the five, against 0.333 for quadratic.
  So it matches quadratic on the rare digit while matching `two_piece` on overall quality, which no hand-made schedule does.
- **The ordering of the hand-made schedules flips.** On the Gaussian data `two_piece` beats quadratic, but here quadratic wins and `two_piece` is barely better than uniform.
  The learned schedules land with the better of the two in each setting, so a single learned schedule is the safer choice when you do not know in advance which hand-made one suits the data.
- **The network gives no advantage.** It needed a clamped, hand-converted input, and it performs about the same as quadratic.
  As on the five-blob data, the shared schedule is the one that transfers without needing a layout description.

## Results

Signed rare-region error (pp), mean over 3 seeds; per-seed values in brackets.

| Steps | uniform (hand-made) | quadratic (hand-made) | two_piece (hand-made) | shared (learned on 3 blobs) | network (learned on 3 blobs) |
|---|---|---|---|---|---|
| 4 | +2.27 [2.22, 2.58, 2.00] | **+1.01** [0.90, 1.24, 0.88] | +2.24 [2.18, 2.54, 2.00] | +1.31 [1.36, 1.48, 1.08] | +1.09 [1.02, 1.30, 0.94] |
| 8 | +1.11 [1.04, 1.30, 1.00] | +0.47 [0.34, 0.62, 0.44] | +1.03 [0.96, 1.22, 0.90] | +0.52 [0.44, 0.66, 0.46] | **+0.46** [0.36, 0.64, 0.38] |
| 16 | +0.45 [0.32, 0.62, 0.42] | **+0.16** [0.10, 0.18, 0.20] | +0.38 [0.26, 0.56, 0.32] | +0.17 [0.10, 0.18, 0.22] | +0.17 [0.12, 0.18, 0.22] |
| 32 | +0.11 [0.08, 0.10, 0.16] | +0.04 [0.02, 0.04, 0.06] | +0.15 [0.10, 0.14, 0.20] | +0.06 [0.02, 0.06, 0.10] | **+0.03** [0.02, 0.04, 0.04] |

Seeds (out of 3) where the schedule is significantly better / worse than `two_piece`: shared 3/0 and network 3/0 at every budget; quadratic 3/0 at every budget; uniform 0/0 at 4, 8 and 32 steps and 0/1 at 16 steps.

Median sliced Wasserstein distance to 5,000 latent data points (lower means the whole distribution matches better):

| Steps | uniform | quadratic | two_piece | shared | network |
|---|---|---|---|---|---|
| 4 | 0.637 | 0.498 | 0.433 | **0.419** | 0.436 |
| 8 | 0.512 | 0.333 | 0.249 | **0.245** | 0.274 |
| 16 | 0.435 | 0.224 | **0.162** | 0.176 | 0.192 |
| 32 | 0.359 | 0.151 | **0.122** | 0.124 | 0.148 |

![Signed digit-7 region error against steps for three hand-made and two learned schedules](../../figures/learned_schedule_mnist.png)

The two learned lines (solid) and quadratic (orange dashed) lie on top of each other from 8 steps on, well below `two_piece` and uniform.

## What this does and does not show

- **Shown.** Schedules learned on three Gaussian blobs with the exact score transfer to a ten-blob, non-Gaussian latent with a learned score, and beat the two hand-made schedules Umar tested.
- **Not shown: that learning beats every hand-made choice here.** Quadratic ties the learned schedules and is better than shared at 4 steps.
  The honest claim is that a learned schedule is never far from the best hand-made one, across three-blob, five-blob and MNIST data, while the best hand-made one changes from dataset to dataset.
- **Why `two_piece` does badly here is a guess.** Its cut at $\sigma = 1$ is fixed and was not rescaled for the larger start variance, so half its steps cover only the last eighth of the $\sigma$ range.
  A rescaled `two_piece` (cut at $\sigma = 2$) was not tested.
- **Small numbers.** The 7 region holds 0.2 to 0.4% of the reference points, so the errors are fractions of a percentage point and only 125 sevens shape that blob.
- **The reference is the model's own long run**, so this measures discretization error only, not how well the learned score matches real MNIST.
