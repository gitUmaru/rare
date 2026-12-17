# Does the detector pay for itself on a good schedule?

> [!NOTE]
> Regenerate every number here with
> `PYTHONPATH=src python -m experiments.sensitivity_experiment --schedule two_piece --out-dir results/sensitivity_twopiece`.
> It takes a few minutes on a laptop CPU and gives the same answer every time.
> Output goes to `results/sensitivity_twopiece/`.
> The original uniform-schedule run (`1_sensitivity/SENSITIVITY_DIAGNOSTIC.md`) is in `results/sensitivity/`.

> [!WARNING]
> Development cases only. The final cases stay locked; the code refuses to run on them
> unless `frozen=True`. Exact score, explicit Euler steps, 12 development cases (4
> geometries × 3 seeds), 5,000 starting points each.

## The question

`1_sensitivity/SENSITIVITY_DIAGNOSTIC.md` ended on a negative result: the early-warning detector works
as a signal, but it loses to simply redoing every rare point, and both lose to a better
step schedule. That note ran everything on the **uniform** schedule, the worst of the
eight in `0_foundations/FACTOR_SWEEP.md`. Two follow-ups are natural, and we run both here.

1. **Fix the schedule first.** `0_foundations/FACTOR_SWEEP.md` and `0_foundations/LEARNED_SCHEDULE.md` found
   `two_piece` is the best hand-made schedule. On a good schedule the remaining errors
   are fewer and concentrated, so brute-force redo-everything gets relatively more
   expensive and the detector has its best chance to win. We rerun the whole comparison
   with `two_piece` as the fast walk, the refine, and the matched-cost baselines.
2. **Make the redo cheaper.** `1_sensitivity/SENSITIVITY_DIAGNOSTIC.md` Result 4 showed the damage for
   overlapping blobs is made in the last stretch ($v < 0.25$). So instead of refining a
   flagged point over its whole remaining range, we refine only that tail with a short
   fine grid, which cuts the cost of each redo and could tip the gate's arithmetic.

We keep everything else identical to the original note: the same checkpoint ($v_0$ at
the 4th step), the same nudge size (20%), the same thresholds $\tau \in \{0.25, 0.5,
0.75\}$, and the same cost accounting (a flagged point is charged 80 evaluations to
score plus the refine cost; the detector is charged for every rare point it scores).

## The datasets

We run on the same three-Gaussian mixtures the whole project uses. Each panel below is
one case: two common blobs (blue) and one rare blob (red), where "red" is the
rare-region label, the points closer to the rare mean than to either common mean. The
stars mark the three component means. The development geometries we use here are the
top row (separation 0.8, blobs overlapping) and the far-apart rows (separation 2.0),
each at rare weight 2% and 8%. Left and down in the grid is harder: rarer and more
overlapping.

![The 18 mixture cases: two common blobs (blue) and one rare blob (red), with the rare region marked in red and the three means starred](../../figures/overview_all_cases.png)

The figure makes the two dials concrete. In the overlap row the red region is a wedge
that eats into the blue blobs, so the rare label is ambiguous near the seam and the fast
sampler has room to over-produce it. In the far-apart rows the red blob stands clear of
the blue ones, so the same label is nearly unambiguous. This is the geometry the error
results below track.

## How the two changes are defined

We first state what changed in the code.

- **Schedule.** The fast 8-step walk, the sensitivity scorer's finish, the matched-cost
  baselines, and the refine all use `two_piece` instead of `uniform`. The 1,024-step
  reference that stands in for the truth stays on the uniform grid, so the yardstick is
  unchanged and the comparison is honest.
- **Tail-refine.** A flagged point is refined by a grid that takes a few coarse steps
  down to $v = 0.25$ and then `tail_steps` fine steps over $v < 0.25$. Its cost is the
  length of that short grid, about 12 evaluations here, against 128 for the full refine.
  We add it as `refine_all_tail` (redo every rare point, cheap tail) and
  `gate_tail_{\tau}` (gate, cheap tail).

## Short answer

- **Fixing the schedule halves the problem before any detector runs.** Over the 12
  cases, switching the fast walk from uniform to `two_piece` cuts the spurious-rare count
  from 5,410 to 2,235, and the fast rare-rate error at 8 steps from 9.02 pp to 4.55 pp.
  The detector now has far less to catch.
- **The detector still does not pay for itself.** At matched cost the best option is a
  longer plain run, not the gate. At about 22 evaluations, a single `two_piece` sampler
  given that many steps (no detector) leaves 67 disagreements, while the gate at the same
  cost leaves 116 and redoing every rare point leaves 103.
- **The cheaper tail-refine does not rescue it.** The tail redo costs about 12
  evaluations instead of 128, but it leaves more errors (123 vs 103 for redo-all, 133 vs
  116 for the gate), so the saving buys worse accuracy rather than a win.
- **The detector is still a real selector.** Within the rare group the cheap sensitivity
  score beats chance in all 12 cases at every checkpoint (AUROC 0.67 to 0.79), and the
  gate still beats refining the same number of points at random. It is a good ranker that
  is simply not worth its scoring cost against these baselines.

> **Takeaway.** On the best hand-made schedule the detector still loses. Spending the
> budget on a longer plain `two_piece` run beats gating, and making the redo cheaper
> trades accuracy away rather than flipping the verdict.

## What fixing the schedule did on its own

Before any detection, the schedule swap changes the problem size. We compare the two
runs on the whole 12-case set.

| Quantity | Uniform fast walk | `two_piece` fast walk |
|---|---|---|
| Fast-rare points (of 60,000) | 9,834 | 6,660 |
| Spurious rare (false alarms) | 5,410 | 2,235 |
| Missed rare | 1 | 0 |
| Fast rare-rate error at 8 steps (pp) | 9.02 | 4.55 |

The `two_piece` walk still over-produces the rare region and still almost never misses a
true rare (0 of 60,000), so the shape of the problem is the same; it is just smaller. The
detector's job, telling real rares from false alarms inside the flagged group, is now a
smaller job.

## The matched-cost comparison

We report every strategy at its true cost, as means over the 12 cases, measured against
the 1,024-step answer. "Disagreements" counts labels that differ from that reference, out
of 5,000 per case. "Rate error" is the generated rare percentage minus the reference's,
in percentage points.

| Strategy | Cost (evals) | Disagreements | Rate error (pp) |
|---|---|---|---|
| Fast walk, 8 `two_piece` steps | 8.0 | 227.7 | 4.55 |
| 16 `two_piece` steps | 16.0 | 118.1 | 2.36 |
| 32 `two_piece` steps | 32.0 | 56.8 | 1.14 |
| 128 `two_piece` steps | 128.0 | 7.1 | 0.14 |
| **Redo every rare point, full refine** | **22.2** | **103.2** | **2.05** |
| Redo every rare point, cheap tail refine | 12.0 | 122.8 | 2.45 |
| Gate, $\tau = 0.25$, full refine | 22.4 | 115.7 | 2.30 |
| Gate, $\tau = 0.25$, cheap tail refine | 18.4 | 133.4 | 2.66 |
| Refine the same count, picked at random, $\tau = 0.25$ | 22.4 | 147.8 | 2.95 |
| **Plain `two_piece` run at the gate's cost (no detector), $\tau = 0.25$** | **22.2** | **67.0** | **1.34** |
| Gate, $\tau = 0.5$, full refine | 19.8 | 139.7 | 2.78 |
| Gate, $\tau = 0.5$, cheap tail refine | 17.7 | 152.8 | 3.05 |
| Plain `two_piece` run at the gate's cost (no detector), $\tau = 0.5$ | 19.7 | 75.6 | 1.51 |
| Gate, $\tau = 0.75$, full refine | 18.0 | 166.4 | 3.31 |
| Gate, $\tau = 0.75$, cheap tail refine | 17.2 | 172.8 | 3.45 |
| Plain `two_piece` run at the gate's cost (no detector), $\tau = 0.75$ | 17.9 | 82.8 | 1.66 |

We read three things from this table.

- **The longer plain run wins at every budget.** This row (`matched_{\tau}` in the code)
  takes the gate's total evaluations and spends all of them on one `two_piece` sampler
  with that many steps, no detector and no refining. At the $\tau = 0.25$ cost of about
  22 evaluations it leaves 67 disagreements, against 116 for the gate and 103 for redoing
  everything. The same holds at the other two thresholds (76 vs 140, 83 vs 166). Spending
  evaluations on more sampling steps beats spending them on scoring.
- **The gate still beats random selection.** At $\tau = 0.25$ the gate leaves 116
  disagreements against 148 for refining the same number of points picked at random, so
  the sensitivity score is choosing the right points to redo. It is a real selector; it
  is just not worth its cost.
- **The cheap tail-refine saves evaluations but loses accuracy.** The tail redo costs
  about 12 evaluations instead of 128, so `gate_tail` and `refine_all_tail` are cheaper
  than their full-refine versions, but each leaves more errors (133 vs 116 for the gate,
  123 vs 103 for redo-all). The tail is where the damage concentrates for overlapping
  blobs, but a handful of coarse steps above $v = 0.25$ plus a few fine steps below it is
  still a worse finish than a full 128-step refine, so the saving comes out of accuracy.

> **Takeaway.** None of the four detector variants beats a longer plain `two_piece` run
> at the
> same cost. The gate ranks well and the tail is cheaper, but neither closes the gap to
> simply spending the budget on steps.

## The detector is still a good ranker

Within the fast-rare group, the cheap sensitivity score ($K = 4$, 16-step finishes)
separates spurious from genuine rare points at every checkpoint. The numbers in
parentheses are the cases whose 95% bootstrap interval clears 0.5, out of 12.

| Noise level $v_0$ | Cheap sensitivity AUROC |
|---|---|
| 10.6 | 0.738 (12/12) |
| 6.2 | 0.745 (12/12) |
| 3.1 | 0.779 (12/12) |
| 1.0 | 0.791 (12/12) |
| 0.6 | 0.772 (12/12) |
| 0.2 | 0.738 (12/12) |
| 0.1 | 0.673 (12/12) |

It beats chance in all 12 cases at every checkpoint, which is slightly stronger and
flatter than on the uniform schedule. So the schedule swap did not break the signal; it
only shrank the pool of mistakes the signal is ranking. The detector's weakness is still
cost, not quality.

## Why the gate loses, in arithmetic

We restate the cost balance from the original note with the new numbers. Scoring a rare
point costs $16 \times (1 + 4) = 80$ evaluations. A full refine costs 128. On the
`two_piece` walk the fast sampler calls about 6,660 / 60,000 = 11% of points rare (down
from 16% on uniform), so the gate charges $0.11 \times 80 \approx 9$ evaluations per
starting point just to score, before refining anything. That scoring budget buys more by
being spent on steps: a `two_piece` run at 16 steps already leaves 118 disagreements, and
at 32 steps leaves 57, so a budget of about 22 evaluations spent on steps lands between
them at 67. The gate spends the same budget scoring and refining and lands at 116. The
cheap tail-refine lowers the refine term but cannot lower the 80-per-point scoring term,
which the plain longer run avoids entirely.

## What this does and does not show

- **Shown (development only).** On the best hand-made schedule, the detector still does
  not pay for itself. The ranking is good and beats random selection, but spending the
  same evaluations on a longer plain `two_piece` run beats gating at every threshold, and a
  cheaper tail-refine trades accuracy for its saving rather than winning.
- **Shown.** Fixing the schedule is the single biggest lever: it halves the spurious
  count and the rate error before any detection logic runs.
- **Not tested: a learned schedule.** We used `two_piece`, the best hand-made schedule.
  The learned shared schedule from `0_foundations/LEARNED_SCHEDULE.md` is a little better again and
  would shrink the error pool further, which can only make brute-force cheaper to beat,
  not harder.
- **Not tested: other checkpoints, nudge sizes, or tail cuts.** The tail-refine uses one
  cut ($v < 0.25$) and one fine budget. A different cut or a second-order tail solver
  could change its accuracy, though not the scoring-cost term that sinks the gate.
- **Not tested: a scoring method cheaper than 80 evaluations.** The gate can only win if
  scoring costs much less than a redo. A cheaper signal (for example one that reuses
  steps the fast walk already took) is the remaining way to make a detector pay, and it
  is the natural next experiment.
- **The "truth" is the 1,024-step run, not the real distribution.** As in the original
  note, disagreements are measured against a careful sampler, which is close to but not
  exactly the true distribution.

## Reproducibility

Python 3.7.9, torch 1.13.1+cpu, numpy 1.21.6, CPU float64. Every number is a mean over
the 12 development cases; AUROC intervals are 100-sample bootstraps. The run is
deterministic: seeds are derived from each case's seed, and a rerun gives the same
summary. Full per-case output is in `results/sensitivity_twopiece/`.
