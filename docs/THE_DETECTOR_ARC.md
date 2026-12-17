# The detector story, start to finish, in plain words

We spent seven experiments chasing one idea: can we build a cheap test that spots when a
fast sampler has invented a fake "rare" point? This note tells that whole story simply,
in order, so you can read it without opening any of the detailed docs. Each step states
what we tried, the one number that mattered, and what we learned. The full write-ups are
linked at each step.

If you have not read `EXPLAIN_SIMPLY.md`, the one-paragraph background is: we generate 2D
points from three Gaussian blobs, two common and one rare. A fast sampler (few steps) is
cheap but sloppy and tends to over-produce the rare blob. We can grade it exactly because
the data is a known recipe.

## The thing we are trying to catch

We first need the target. When the fast sampler finishes a point, we label it "rare" if it
lands closest to the rare blob. The problem: the fast sampler says "rare" far too often.
Most of those calls are **false alarms**, common-blob points it wrongly shoved into the
rare region. The dream is a cheap test that, for each point the sampler called rare, tells
us whether to trust it.

> **Takeaway.** The job is not "find rare points." It is "among the points the sampler
> called rare, flag the fakes." The sampler's own cheap guess is the starting pool; the
> detector sorts real from fake inside it.

## The detector idea: sensitivity

The test we built is the **sensitivity score**: nudge a half-finished point a little and
see if its final label flips. A point balanced on the knife-edge between two blobs flips
easily, and those are the ones the fast sampler gets wrong. A point deep inside a blob
never flips. Counting flips over a few nudged copies gives a score from 0 (stable) to 1
(always flips).

This is the detector we carried through every experiment. The whole story is about *when*
it helps and *when* it does not.

## Step 1: it works, but it does not pay for itself (`1_sensitivity/SENSITIVITY_DIAGNOSTIC.md`)

We first ran it on the plain (uniform) sampler. Good news: the score really does rank fake
rares above real ones, beating a coin flip in all 12 cases. Bad news: it costs too much.
Scoring a point costs about 80 sampler steps, and simply redoing every suspicious point
carefully is cheaper and more accurate. Changing the step schedule beats both.

> **Takeaway.** The sensitivity score is a real signal, but as a cost-saving gate it loses
> to just redoing suspects, and to a better schedule. First honest setback.

## Step 2: fix the schedule first, and it still loses (`1_sensitivity/SENSITIVITY_BEST_SCHEDULE.md`)

Maybe the detector lost only because the sampler was so bad there was too much to fix. So
we switched to the best schedule (`two_piece`), which halves the errors on its own. Now the
detector has fewer, harder mistakes to catch, its best shot.

It still loses. At the same cost, spending the budget on more sampling steps beats the
detector (67 mistakes vs 116). The reason is simple arithmetic: scoring is a fixed 80-step
tax per point, and that budget removes more error if spent on steps instead.

> **Takeaway.** Even on the best schedule, more steps beat the detector at equal cost. The
> detector ranks well; it just is not worth its price against the exact score.

## Step 3: a real learned model does not change the verdict (`1_sensitivity/SENSITIVITY_LEARNED_SCORE.md`)

So far the sampler used a perfect score formula. A real diffusion model learns the score
and gets it slightly wrong. We swapped in the trained M5 network to see if that changes
anything.

It does not. M5 is so accurate (its error is 40 to 130 times smaller than the step error)
that the result is a near-copy of the exact-score one. The detector still loses to more
steps.

> **Takeaway.** With an accurate learned model, nothing changes. We argued the detector's
> real chance is a *worse* model, where more steps cannot rescue you. So we built one.

## Step 4: a deliberately weak model, where steps cannot save you (`1_sensitivity/SENSITIVITY_WEAK_SCORE.md`)

We trained a deliberately bad network. It over-produces the rare region by 13 percentage
points *even with unlimited steps* , a "floor" of error that no amount of sampling fixes.
This is exactly the regime where a detector should finally matter.

Two surprises. Against the weak sampler's own careful run, the detector ranks better than
ever (its best score yet). But against the *true* answer, nothing helps: 8 steps and 128
steps are both wrong by the same ~13 points, and the detector's score drops. The error is
now **model bias**, and the sensitivity test cannot see it.

> **Takeaway.** A big model error does not rescue the detector. It changes the failure from
> "steps are cheap, so scoring is wasted" to "the error is model bias, which neither steps
> nor this detector can touch."

## Step 5: can we make the detector model-side? (`1_sensitivity/SENSITIVITY_MODEL_SIDE.md`)

The sensitivity test nudges the *point*. The natural fix for catching model bias is to
nudge the *model* instead: jiggle the network's weights and see if the label flips. If a
point is unstable when the model wobbles, maybe the model is unsure there.

It does not work either. Nudging the weights measures the model's **variance** (how shaky
its training was), not its **bias** (how consistently wrong it is). A confidently-wrong
model is not shaky, so weight-nudging misses it. The score lands below the ordinary
point-nudge it was meant to beat.

> **Takeaway.** Perturbing the weights measures variance, not bias. A model that is
> confidently wrong looks perfectly stable, so this cannot catch it either.

## Step 6: a proper bias detector, and a twist (`1_sensitivity/SENSITIVITY_RECONSTRUCTION.md`)

To catch bias you must compare the model against the data, not against a jiggled copy of
itself. We used the published **minority score** (denoise a point, re-noise it, denoise
again, measure the drift), which flags points the model fits badly. We also built a
ground-truth bias map using the exact score, as a yardstick.

The twist: both rank the fakes **backwards**. Even the perfect bias map does. The reason is
clean and important. The minority score correctly finds genuinely low-density points, and
those are the **true** rares. The **fakes** are common-blob points pushed into the rare
wedge, which sit in high-density territory, so they score low. The detector answers "is
this point in a badly-modeled region?" but the task asks "was this point wrongly pushed
into the rare region?" Opposite questions.

> **Takeaway.** A bias detector finds low-density points, which are the true rares, not the
> fakes. It is correct and useful, but pointed at the opposite of what we needed.

## Step 7: why nothing worked, in one picture (`1_sensitivity/CONFOUND_TWO_AXIS.md`)

The finale ties it together. There are two separate kinds of error, and we dialed each one
independently (step count for one, model quality for the other):

- **Discretization error** from rushing the sampler. It pushes mass *into* the rare wedge
  (over-production). More steps fix it.
- **Model bias** from a bad score. It is a fixed floor. More steps cannot fix it.

We found the two simply **add up**. More steps remove a fixed slab of discretization error
no matter the model (~6 to 7 points), and whatever is left equals the model-bias floor
exactly (0.1, 1.8, 13.0 points for the three networks, matching their measured floors).
They never cancel, because both push the rare region the same way.

And the detectors split perfectly along the two axes. The point-nudge score predicts the
error on every model (it tracks the over-production). The minority score ranks backwards on
every model (it tracks low density, the opposite sign).

> **Takeaway.** The error has two orthogonal parts that add. The point-side detector sees
> one part, the minority detector sees the other with the wrong sign, and no single
> sampler-side test sees both. That is why every detector attempt came up short.

## The one-line story

A cheap nudge test can rank the sampler's mistakes, but it never pays for itself: with a
good model the error is discretization, which buying more steps fixes more cheaply than
scoring; with a bad model the error is model bias, which the nudge test cannot see and a
bias detector sees only with the wrong sign. The two errors are separate, additive, and
caught by different tools.

## What this is good for

- **Practical advice.** If a fast sampler is distorting a rare rate, spend your budget on
  a better step schedule and more steps, not on a per-point detector, as long as the model
  is accurate. If the model is biased, no sampler-side fix helps; you need a better model.
- **The honest open door.** A detector could still win if scoring were near-free (for
  example reusing steps the sampler already took), or in a real-data setting where "just
  take more exact-score steps" is not an option. Those are the untested next steps.
- **Where to read more.** Each step above links its full doc; `1_sensitivity/CONFOUND_TWO_AXIS.md` has the
  summarizing grid, and `EXPLAIN_SIMPLY.md` has the project background.
