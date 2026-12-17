# The two-axis decomposition transfers to MNIST (Option A)

> [!NOTE]
> Regenerate (GPU Python 3.11 env). After the autoencoder and main diffusion run, do
> `PYTHONPATH=src $PY -m experiments.mnist_additivity --schedule two_piece`. It trains a
> mid and a weak latent score net (reusing the strong one from the main run), measures each
> floor, and sweeps steps. Output in `results/mnist/additivity/`.

> [!WARNING]
> One autoencoder, one latent, three score nets, no seeds. This is a transfer check, not a
> full study. Truth is the strongest model's 512-step rare rate, the best available proxy
> for the true latent rare rate (there is no exact score for a learned latent).

## Why this matters

The headline result of the toy (`1_sensitivity/CONFOUND_TWO_AXIS.md`) is that the rare-rate error splits
into two orthogonal, additive parts:

$$\text{signed error}(\text{score}, \text{steps}) \approx \text{discretization}(\text{steps}) + \text{model-bias floor}(\text{score}).$$

That was clean, but it used the exact score, which real models never have. Zhang et al.
(2025) say plainly that on a trained model they *cannot* separate sampler error from model
misfit. So the honest question is whether the toy's separation is a fact about rare-event
sampling, or an artefact of having the exact score. This note tests it where the score is
learned from real images: the MNIST latent, with three score nets of decreasing quality on
the model-bias axis and the step count on the discretization axis.

## The setup

- **Model-bias axis.** Three latent score nets: strong (the main run, hidden 128, depth 3,
  20k steps), mid (hidden 32, depth 2, 4k steps), weak (hidden 8, depth 1, 1.2k steps).
- **Discretization axis.** Step counts 4, 8, 16, 32, 128, two_piece schedule.
- **One common ruler.** Every score is graded against the same truth, the strongest model's
  512-step rare rate (0.32%), so the three scores' biases are measured on one scale.
- **Floor of a score** = its rare-rate error at 512 steps, where discretization is
  negligible, so what remains is its model bias.

The three floors come out well separated:

| Score | Model-bias floor (pp) |
|---|---|
| strong | 0.00 |
| mid | −0.18 |
| weak | +5.84 |

The weak latent score over-produces digit 7 by 5.84 pp even at 512 steps, a real bias
floor; the strong and mid nets have essentially none.

## The result: the curves collapse after subtracting the floor

![Left: raw signed error, the weak score offset up by its 5.84 pp floor. Right: after subtracting each score's floor, all three curves collapse onto one discretization curve.](../../figures/mnist_additivity.png)

Signed rare-rate error for digit 7 (pp), by score and step count:

| Score | 4 steps | 8 steps | 16 steps | 32 steps | 128 steps |
|---|---|---|---|---|---|
| strong | 2.18 | 0.96 | 0.26 | 0.10 | 0.00 |
| mid | 1.36 | 0.56 | 0.20 | −0.02 | −0.16 |
| weak | 7.92 | 7.12 | 6.58 | 6.10 | 5.88 |

The weak row sits about 6 pp above the strong row at every step count, the constant offset
a bias floor predicts. Subtracting each score's own floor should, if the decomposition
holds, collapse the three rows onto one discretization curve:

| Score (minus its floor) | 4 steps | 8 steps | 16 steps | 32 steps | 128 steps |
|---|---|---|---|---|---|
| strong | 2.18 | 0.96 | 0.26 | 0.10 | 0.00 |
| mid | 1.54 | 0.74 | 0.38 | 0.16 | 0.02 |
| weak | 2.08 | 1.28 | 0.74 | 0.26 | 0.04 |

They do. The spread across the three scores at each step count, after removing the floor,
is the additivity error:

| | 4 steps | 8 steps | 16 steps | 32 steps | 128 steps |
|---|---|---|---|---|---|
| spread across scores (pp) | 0.64 | 0.54 | 0.48 | 0.16 | 0.04 |

The decomposition holds to within 0.64 pp at the worst (4 steps) and tightens to 0.04 pp as
steps grow. On a learned latent built from real MNIST images, the rare-rate error is still,
to a fraction of a percentage point, a sum of a discretization term that depends only on the
step count and a model-bias floor that depends only on the score.

## What this adds, honestly

- **The separation is not an artefact of the exact score.** The toy showed discretization
  and model bias are additive; here we show the same decomposition survives when every score
  is learned and the floor is a real, a-priori-unknown property of a network trained on
  real-image-derived data. This is the one result that lifts the project from "clean in a
  toy" to "the decomposition transfers".
- **It answers the gap Zhang et al. name.** They cannot separate sampler error from model
  misfit on a trained model. We show that if you can estimate the model's floor (its error at
  a large budget), the few-step error is predictable as floor plus a model-independent
  discretization curve. That is a usable decomposition on a learned model, which their
  setting lacks.
- **Honest limits.** It is one latent, one seed, three hand-set network sizes, and the
  "truth" is the strongest model's own long run, not a real ground-truth rare rate (none
  exists for a learned latent). The floors are measured, not predicted from first
  principles. So the claim is "the additive structure transfers", not "we can predict the
  floor without measuring it". A full version would use several seeds and a held-out
  estimate of the floor.

## Reproducibility

Python 3.11.9, torch 2.0.1+cu118 on a GTX 980. Three latent score nets trained by denoising
score matching on the 2D MNIST latents, start variance 64, `v_min` 1e-2, two_piece schedule,
5,000 shared start points. Floors and signed errors are against the strong model's 512-step
rare rate. Runner in `src/experiments/mnist_additivity.py`, output in
`results/mnist/additivity/`, figure `figures/mnist_additivity.png`.
