# Does the learned schedule transfer to four common blobs plus one rare?

> [!NOTE]
> Regenerate with `PYTHONPATH=src python -m experiments.learned_schedule_five`.
> It takes about 2 minutes on a laptop CPU.
> It reuses the trained schedules in `results/learned_schedule/` and the five-component data in `data5/` (from `generate_data5.py`).
> Results go to `results/learned_schedule_five/` and the figure to `figures/learned_schedule_five.png`.

> [!WARNING]
> Exact score, explicit Euler, the 12 five-component development cases (2 rare weights × 2 separations × 3 seeds).
> No final-case data is read.

## The question

The learned schedules in `LEARNED_SCHEDULE.md` were trained only on three-component layouts: two common blobs and one rare blob.
`GENERALIZE_FIVE_GAUSSIAN.md` showed that the hand-made schedule findings carry over to a five-component layout: four common blobs on a square, and the rare blob due north.
This note asks the same of the learned schedules.
If you take the shared schedule and the schedule network, unchanged, and use them on five-component data, do they still beat the hand-made schedules at the same number of steps?

## What was compared

On each of the 12 five-component cases, the same 5,000 supplied starting points go through the Euler sampler with the exact score, at 4, 8, 16 and 32 steps.
Eight schedules are compared:

| Schedule | What it is | Trained on five-component data? |
|---|---|---|
| uniform, quadratic, power_2, geometric, two_piece | the hand-made schedules from `FACTOR_SWEEP.md` | not trained |
| shared (learned) | one schedule for every layout, from `LEARNED_SCHEDULE.md` | no, three-component layouts only |
| network (learned) | the schedule network from `LEARNED_SCHEDULE.md`, given the five-component case's separation and rare weight as input | no, three-component layouts only |
| tuned on five (upper bound) | a schedule tuned directly on each five-component layout, with the same method as the per-layout schedules | yes |

The "tuned on five" schedule is the upper bound: the best that tuning can do on this data.
It needs the five-component layout and its true rare-region rate.
There is no closed form for five components, so the target rate comes from 2,000,000 clean draws of the same recipe.
Its training uses fresh starting points, never the case files' supplied ones.
Tuning cost: $300 \times 8{,}192 \times N$ score evaluations per layout and budget $N$, for example about $2.0 \times 10^7$ at 8 steps.

The error is the generated rare-region share minus the share among each case's 50,000 reference points, in percentage points (pp).
"Significantly better / worse" uses the paired 95% interval over the shared starting points, as in the other notes.

## Short answer

- **The shared schedule transfers.** Without any retraining, it has the lowest mean error of every schedule that was not tuned on five-component data at 4, 8 and 32 steps.
  At 8 steps its mean absolute error is 1.32 pp against 1.47 pp for `two_piece`, the best hand-made schedule.
  It is significantly better than `two_piece` in 7 of 12 cases and significantly worse in none.
  At 16 steps it ties `two_piece` (0.88 against 0.86 pp).
- **The schedule network does not transfer.** At 8 steps its mean absolute error is 1.60 pp, worse than `two_piece` (1.47 pp).
  It is significantly better in 4 of 12 cases and significantly worse in 8.
  It is the best transferred schedule at separation 0.8 and the worse one at separation 2.0.
- **Why the two differ.** The network reads "separation" and "rare weight" as if the layout had two common blobs.
  In the five-component layout the same numbers describe a different geometry.
  At separation 2.0, the network expects far-apart blobs where the damage is spread over the noisy start.
  But here the rare region is a small, isolated target, where (as `GENERALIZE_FIVE_GAUSSIAN.md` found) the error is largest.
  The shared schedule takes no input, so it cannot be misled this way.
- **The upper bound shows there is more to gain, at a price.** The schedule tuned on five-component data has the lowest rare-region error at every budget (1.18 pp at 8 steps).
  But its median sliced Wasserstein distance is about twice that of the other learned and hand-made schedules (0.215 against 0.100 for shared at 8 steps).
  It fixes the rare share by distorting the rest of the distribution, because its loss looks only at the rare share.

## Results

Mean absolute rare-region error over the 12 five-component cases (pp).
In parentheses: (cases significantly better than `two_piece` / cases significantly worse than `two_piece`), out of 12.

| Steps | uniform (hand-made) | quadratic (hand-made) | power_2 (hand-made) | geometric (hand-made) | two_piece (hand-made) | shared (learned on 3 blobs) | network (learned on 3 blobs) | tuned on five (upper bound) |
|---|---|---|---|---|---|---|---|---|
| 4 | 4.55 (2/10) | 3.63 (1/11) | 2.81 (0/6) | 2.74 (4/8) | 2.41 | **2.26 (8/0)** | 2.64 (4/8) | 1.97 (9/1) |
| 8 | 4.33 (0/12) | 2.33 (0/12) | 1.76 (0/9) | 1.55 (3/5) | 1.47 | **1.32 (7/0)** | 1.60 (4/8) | 1.18 (7/1) |
| 16 | 3.60 (0/12) | 1.33 (1/11) | 1.03 (0/8) | **0.82 (4/2)** | 0.86 | 0.88 (1/3) | 0.90 (4/6) | 0.64 (9/1) |
| 32 | 2.60 (0/12) | 0.77 (1/11) | 0.56 (0/5) | 0.45 (3/2) | 0.48 | **0.39 (8/1)** | 0.49 (3/3) | 0.32 (7/2) |

Bold marks the lowest error among the schedules that were not tuned on five-component data.

Median sliced Wasserstein distance to the reference points (lower means the whole distribution matches better):

| Steps | uniform | quadratic | power_2 | geometric | two_piece | shared | network | tuned on five |
|---|---|---|---|---|---|---|---|---|
| 4 | 0.399 | 0.245 | 0.245 | 0.356 | 0.218 | 0.220 | 0.235 | 0.338 |
| 8 | 0.251 | 0.114 | 0.117 | 0.139 | 0.105 | **0.100** | 0.110 | 0.215 |
| 16 | 0.151 | 0.060 | 0.057 | 0.065 | 0.053 | **0.049** | 0.057 | 0.149 |
| 32 | 0.089 | 0.035 | 0.034 | 0.036 | 0.032 | 0.032 | 0.034 | 0.061 |

## Figure: error against steps in each five-component layout

![Signed rare-region error against steps, one panel per five-component layout, for three hand-made and three learned schedules](../../figures/learned_schedule_five.png)

Each panel is one layout, averaged over its 3 seeds.
Dashed lines are hand-made schedules, solid lines are the schedules learned on three-component data, and the dotted line is the upper bound tuned on five-component data.
In the two separation-2.0 panels (the right two), the network (red) sits above `two_piece` (green dashed), while the shared schedule (black) sits below it.
In the separation-0.8 rare-8% panel, every schedule except uniform and quadratic is within 0.4 pp of zero, and several slightly under-produce.

## What this does and does not show

- **Shown.** A single learned schedule, trained only on three-component data, still beats every hand-made schedule on a five-component layout at 4, 8 and 32 steps.
  So what it learned about where to put the steps is not tied to having two common blobs.
- **Shown.** The schedule network does not transfer.
  Its inputs only mean what they meant in training, so a new geometry gives it misleading inputs.
  This makes the shared schedule the more robust choice, which agrees with `LEARNED_SCHEDULE.md`: the shared schedule needs no information about the layout, and that is also why it generalizes.
- **Shown.** Retuning on the new geometry would gain more rare-region accuracy (the upper bound), but tuning only on the rare share then harms the overall distribution.
  A loss that also includes a distribution-quality term would be needed before retuning is worth it.
- **Not tested.** The learned score (M5) on five-component data, retraining the network on mixed three- and five-component layouts, and other geometries (for example a rare blob outside the ring of common ones).
