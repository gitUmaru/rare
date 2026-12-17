# RARE

<p align="center">
    <img align="center" alt="RARE: rare-event analysis of reverse-diffusion error" src="assets/rare.jpeg" width="35%" height="auto"/>
</p>

<p align="center">
A controlled study of how fast diffusion samplers distort rare outcomes.
</p>

## About

RARE asks a simple question:

> If a diffusion sampler uses very few steps, does a rare kind of generated sample appear at the correct rate?

The project studies this question on distributions where the answer can be checked exactly. We begin with mixtures of Gaussian blobs, whose score function is known in closed form. This lets us separate numerical sampling error from neural-network error. We then train learned score networks, generalize the geometry to five Gaussian components, and repeat the core experiment on an MNIST-derived latent space where digit 7 is rare.

The main finding is:

> Rare-event error separates into two parts: discretization error from taking too few sampler steps, and model bias from an inaccurate score. The two parts are approximately additive. More steps remove the first part, but cannot remove the second.

The project also derives a ground-truth-free budget predictor and constructs a cancellation regime where a biased fast sampler reports the correct rare rate for the wrong reasons.

## Results at a glance

- A fast Euler sampler over-produces a rare region when it uses too few steps.
- Step placement matters as much as step count. Schedules that place more steps near low noise work better at the same score-evaluation budget.
- A learned schedule improves over hand-designed schedules.
- A regular learned score behaves almost like the exact score in this controlled setting.
- A deliberately weak score network leaves a model-bias floor that more sampler steps cannot remove.
- A sensitivity detector ranks sampler mistakes, but does not pay for itself at matched cost.
- The same rare-rate effect appears with four common Gaussians plus one rare Gaussian.
- On an MNIST-derived 2D latent, fast sampling produces digit 7 nearly eight times too often at four steps: 2.54% versus a 0.32% many-step reference.

## Start reading

The documentation is organized by reading order. Start here:

1. [`docs/VISUAL_TOUR.md`](docs/VISUAL_TOUR.md), the illustrated overview.
2. [`docs/RELATED_WORK.md`](docs/RELATED_WORK.md), an honest discussion of prior work and the project's contribution.
3. [`docs/THE_DETECTOR_ARC.md`](docs/THE_DETECTOR_ARC.md), the complete detector story in simple terms.
4. [`docs/README.md`](docs/README.md), the full documentation map.

The final contribution is developed through these notes:

- [`docs/1_sensitivity/CONFOUND_TWO_AXIS.md`](docs/1_sensitivity/CONFOUND_TWO_AXIS.md)
- [`docs/1_sensitivity/SAFE_BUDGET_AND_CANCELLATION.md`](docs/1_sensitivity/SAFE_BUDGET_AND_CANCELLATION.md)
- [`docs/2_generalization/MNIST_ADDITIVITY.md`](docs/2_generalization/MNIST_ADDITIVITY.md)

## Quick start

The starter experiment uses NumPy and SciPy and runs on Python 3.7 or newer:

```bash
pip install -r requirements.txt
python src/starter/check_data.py
python src/starter/starter.py --quick
python src/starter/starter.py --steps 8 16 32
python src/starter/starter.py --steps 8 16 32 --schedule quadratic --output quadratic.json
```

The starter creates a deterministic probability-flow ODE sample from noise variance 16
down to zero. The two starter schedules use the same number of score evaluations:

- `uniform`: equal spacing in noise variance $v$.
- `quadratic`: equal spacing in noise standard deviation $\sqrt{v}$, which places more steps near the clean end.

## Running the research experiments

The PyTorch experiments expect `src` on `PYTHONPATH`:

```bash
PYTHONPATH=src python -m experiments.factor_sweep_experiment
PYTHONPATH=src python -m experiments.learned_schedule_experiment
PYTHONPATH=src python -m experiments.learned_score_experiment
PYTHONPATH=src python -m experiments.sensitivity_experiment
```

The main research runners write JSON results to `results/` and figures to `figures/`. Final cases remain locked in the experiment code until the protocol is deliberately frozen.

## MNIST experiment

The MNIST replication uses a small GPU-friendly stack:

1. An autoencoder maps MNIST images into a 2D latent space.
2. A class-center objective makes each digit form a latent blob.
3. Only 2% of digit 7 examples are retained, making 7 the rare class.
4. A small score network is trained in the latent space.
5. The latent diffusion sampler is evaluated at multiple step counts.
6. Samples are decoded back to images for inspection.

The raw MNIST download is ignored by Git and is downloaded automatically by torchvision.

```bash
# Use the Python environment with torch and torchvision installed.
PYTHONPATH=src python -m experiments.mnist_latent --epochs 12
PYTHONPATH=src python -m experiments.latent_diffusion
PYTHONPATH=src python -m experiments.mnist_additivity
```

See [`docs/2_generalization/MNIST_REPLICATION.md`](docs/2_generalization/MNIST_REPLICATION.md) and [`docs/2_generalization/MNIST_ADDITIVITY.md`](docs/2_generalization/MNIST_ADDITIVITY.md) for the protocol and results.

## Project structure

```text
rare/
├── data/                  Course-provided three-component Gaussian cases
├── data5/                 Four-common-plus-one-rare Gaussian cases
├── docs/                  Numbered documentation and research notes
├── figures/               Generated figures
├── report/                LaTeX report template and report material
├── results/               Reproducible JSON results and checkpoints
├── src/
│   ├── models/            Mixtures, score networks, schedules, and MNIST autoencoder
│   ├── experiments/       Experiment runners and data-generation scripts
│   ├── starter/           Course-provided starter code
│   └── utils/             Plotting and evaluation utilities, including TID
├── assets/                Project artwork
├── requirements.txt
└── LICENSE.txt
```

## Technical foundations

The project uses:

- score-based diffusion and the probability-flow ODE from Song et al. (2021),
- explicit Euler integration as the deliberately simple baseline,
- denoising score matching for learned scores,
- Wilson intervals and bootstrap intervals for uncertainty,
- sliced Wasserstein distance for overall distribution quality,
- Tail Index Difference as a cross-check against the collapse-error literature.

The code also includes deliberate negative results. In particular, the detector can rank suspicious samples while still losing economically to spending the same budget on more sampler steps. Those results remain part of the project rather than being omitted.

## Reproducibility

The Gaussian experiments use fixed datasets, fixed starting points, fixed seeds, and saved JSON outputs. The MNIST experiments save the learned autoencoder, latent arrays, score-network checkpoints, and summaries under `results/mnist/`.

The repository uses multiple Python environments because the original starter code and the GPU MNIST experiment have different requirements. The CPU starter path only needs the packages in `requirements.txt`; the MNIST GPU path uses Python 3.11 with a CUDA-compatible PyTorch installation.

## License

See [`LICENSE.txt`](LICENSE.txt).
