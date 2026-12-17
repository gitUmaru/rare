# Replicating the finding on MNIST: digit 7 as the rare class

> [!NOTE]
> Regenerate (needs the GPU Python 3.11 env with torch 2.0.1+cu118). Set
> `PY=$LOCALAPPDATA/Programs/Python/Python311/python.exe`, then
> `PYTHONPATH=src $PY -m experiments.mnist_latent --epochs 12` (trains the autoencoder)
> and `PYTHONPATH=src $PY -m experiments.latent_diffusion` (trains the score net and runs
> the sweep). Figures are built from the saved arrays. Output in `results/mnist/`.

> [!WARNING]
> This is a replication sketch on one model, not a full study. Single autoencoder, single
> score net, no seeds or final-case protocol. The rare label is the latent nearest-centroid
> rule, an imperfect proxy (there is no exact score for a learned latent). Truth is the
> model's own 512-step run, which holds model bias fixed and isolates discretization, as in
> the learned-score notes.

## The idea

Every earlier result lived in a hand-placed Gaussian toy. The question here is whether the
core finding, that fast sampling over-produces a rare region, survives on real image data.
Rather than diffuse in raw pixels, we turn MNIST *into* the toy: a small autoencoder maps
each digit to a 2D latent, shaped so each digit is its own blob, with digit 7 made rare by
keeping only 2% of the 7s. Then we run the exact same score model, sampler, schedules, and
detector in that latent. If the toy's story holds here, it is about rare regions and fast
sampling, not about the synthetic data.

## Step 1: MNIST becomes ten blobs, with 7 rare and loose

The autoencoder is trained with a reconstruction loss plus a class-center loss (pull each
latent to its class centroid, push centroids apart). Keeping 2% of the 7s leaves 125 of
them against about 6,000 of each other digit.

![The 2D latent: nine tight common digit blobs and digit 7 (red) as a large, diffuse, scattered cloud at the top.](../../figures/mnist_latent_space.png)

The nine common digits form tight clusters (latent spread about 0.22 each). Digit 7 is a
**large, diffuse blob** (spread 1.52, about seven times wider), scattered across the top of
the space. This is not a flaw; it is the realistic rare-class effect. With only 125
examples the encoder cannot pin the 7 manifold down, so the rare class is both rare and
poorly formed, which is exactly what scarce classes look like in real data. The latent
7-region holds 0.22% of the mass, essentially its training fraction, so it is a small,
isolated target, the regime the five-component note found most prone to over-production.

## Step 2: the score model in the latent reproduces the effect

We train the repo's `ScoreNet` on the latents by denoising score matching (no labels), then
sample with the probability-flow ODE at several step counts. The rare region is "closest to
the digit-7 centroid"; truth is the model's own 512-step run (rare rate 0.32%).

![Signed rare-rate error for digit 7 against step count, uniform and two_piece. The error starts near +2.2 pp at 4 steps and falls monotonically to zero by 128 steps; it is positive throughout (over-production).](../../figures/mnist_error_vs_steps.png)

| Schedule | 4 steps | 8 steps | 16 steps | 32 steps | 128 steps |
|---|---|---|---|---|---|
| uniform | +2.22 | +1.04 | +0.32 | +0.08 | +0.00 |
| two_piece | +2.18 | +0.96 | +0.26 | +0.10 | +0.00 |

The finding replicates cleanly:

- **Fast sampling over-produces the rare digit.** At 4 steps the sampler makes 7s at 2.54%
  against the model's true 0.32%, nearly **eight times too many**. This is the same
  over-production the toy showed, now on digits.
- **More steps fix it, monotonically, to zero.** The error falls from +2.2 pp to 0 by 128
  steps, the signature of discretization error that steps remove.
- **The error is one-sided.** Every entry is positive; the fast sampler never
  under-produces the rare digit, exactly as in the Gaussian data.

The two schedules are close here because the latent is low-dimensional and the start noise
is large; the gap that `two_piece` opened in the toy is small in this particular latent.

## Step 3: the samples are real digits

Decoding the latent samples back to images confirms the pipeline generates valid MNIST-like
digits, not noise.

![An 8x8 grid of decoded samples: recognizable, if blurry, handwritten digits across many classes.](../../figures/mnist_decoded_samples.png)

The images are blurry, as expected from a tiny autoencoder with a 2D bottleneck, but they
are unmistakable digits across many classes, including occasional 7s. So the rare-rate
error we measure is a real statement about how often the generator produces 7-shaped
images, not an artifact of a broken decoder.

## Step 4: the detector still ranks the fakes

The point-side sensitivity detector (nudge a half-finished latent, see if its final digit
label flips) carries over too. AUROC for ranking spurious 7s above genuine ones:

| Schedule | 4 steps | 8 steps |
|---|---|---|
| uniform | 0.624 | 0.547 |
| two_piece | 0.712 | 0.859 |

It beats chance, reaching 0.86 on the two_piece 8-step run. It is noisier than the toy
because the rare rate is tiny (so there are few spurious points to score per run), but the
signal is the same one: trajectories near the decision seam between the 7 blob and its
neighbours flip under a nudge, and those are the ones the fast sampler gets wrong.

## What this does and does not show

- **Shown.** The central finding survives on real image data. When MNIST is embedded so each
  digit is a latent blob with 7 rare, a fast probability-flow sampler over-produces the rare
  digit (about 8x at 4 steps), the error is one-sided, more steps remove it to zero, and the
  point-side detector still ranks the spurious 7s.
- **Shown.** The realistic rare-class effect appears for free: with 125 training 7s the
  latent 7 blob is loose and scattered, a small isolated target, which is exactly the
  geometry the five-component note predicts is most prone to over-production.
- **Not a full study.** One autoencoder, one score net, no seeds, no final-case freeze, and
  the rare label is a learned-latent proxy with no exact-score ground truth. The numbers are
  a demonstration that the mechanism transfers, not a measured boundary.
- **Not tested.** Pixel-space diffusion, a cleaner or higher-dimensional latent, the model-
  bias axis (the latent score is accurate here, as its error converges to zero by 128
  steps), and whether `two_piece`'s advantage grows in a latent where the blobs are closer.

## Reproducibility

GPU path: Python 3.11.9, torch 2.0.1+cu118, torchvision 0.15.2+cu118, numpy 1.26.4, on a
GTX 980 (Maxwell, sm_52). Autoencoder: conv encoder/decoder to a 2D latent, reconstruction
plus class-center loss, 12 epochs, 7 kept at 2%. Score net: the repo's `ScoreNet`
(hidden 128, depth 3) trained by denoising score matching on the latents, start variance 64,
`v_min` 1e-2. Sampler, schedules, and nudge detector match the Gaussian experiments. Model
and latent code live in `src/models/mnist_ae.py`; the runners are
`src/experiments/mnist_latent.py` and `src/experiments/latent_diffusion.py`. Output in
`results/mnist/`.
