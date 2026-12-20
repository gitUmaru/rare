# src/ layout

- `starter/` — course-provided starter files, unchanged. numpy/scipy. Run from the
  project root, for example `python src/starter/starter.py --quick`.
- `models/` — torch reimplementation of the mixture, score, and probability-flow ODE
  sampler (`mixture.py`). Matches the starter numerics to machine precision.
- `experiments/` — `Experiment` base class (`experiment_abc.py`) plus two torch
  experiments that replicate the starter results and the figures. No training is
  needed since the score is exact, so `train()` is a no-op.
- `experiments/sensitivity_experiment.py` — per-trajectory early-warning score for
  spurious rare labels, with matched-cost baselines. Writes `results/sensitivity/`.
  Final cases stay locked until `frozen=True`. See `docs/SENSITIVITY_DIAGNOSTIC.md`.
- `experiments/factor_sweep_experiment.py` — sweeps separation, rare weight, step budget and
  step spacing (eight schedules) with the exact score and no network. Writes `results/factor_sweep/` and
  `figures/factor_sweep_*.png`. See `docs/FACTOR_SWEEP.md`.
- `experiments/posterior_blobs_experiment.py` — fits a three-component Gaussian mixture to
  each denoised output with `models/blob_em.py`. EM starts from the ground-truth mixture,
  keeps the means fixed and estimates weights and variances for posterior label draws.
  Saves fitted parameters, points, counts and variances to
  `results/posterior_blobs/` and plots all 500 runs in [the report](../docs/POSTERIOR_BLOBS.md).
- `experiments/schedule_variance_experiment.py` — applies 100 sampled four-step schedules
  to its original 30 layouts. The [report](../docs/SCHEDULE_VARIANCE.md) compares the variance
  of each blob's EM variance across layouts and links to the per-schedule heatmaps.
- `models/score_net.py` — small noise-conditioned MLP trained by denoising score matching on the
  training points only, plus `LearnedScore`, a drop-in replacement for `GaussianMixture`.
- `experiments/learned_score_experiment.py` — M5: trains one network per case, saves the checkpoint,
  and reruns the schedule comparison with exact vs learned score. Writes `results/learned_score/` and
  `figures/learned_score_*.png`. Final cases stay locked until `--frozen`. See `docs/LEARNED_SCORE.md`.
- `models/learned_schedule.py` — trainable step schedules (softmax over step sizes in sigma), a
  smooth rare-region label for gradients, and `ScheduleNet`, which maps (separation, rare weight) to a schedule.
- `experiments/learned_schedule_experiment.py` — learns per-layout, shared and network schedules and
  compares them with the eight hand-made ones on the 60 factor-sweep layouts and the 12 development
  cases (exact and learned score). Writes `results/learned_schedule/` and `figures/learned_schedule_*.png`.
  See `docs/LEARNED_SCHEDULE.md`.
- `plot_data.py` — the original numpy/matplotlib figure script.

## Running the torch replica

Put `src` on the path, then run either experiment:

```
PYTHONPATH=src python -m experiments.sampling_experiment --case development_r0.02_s0.8_seed940 --steps 8 16 32
PYTHONPATH=src python -m experiments.figures_experiment
```

The sampling experiment writes a results JSON that matches the starter's numbers; the
figures experiment writes `figures/torch_*.png`, replicas of the numpy figures.

## Backend notes

The torch code defaults to CPU and float64 to match the numpy starter exactly. It runs
on Apple Silicon (MPS is available) by passing `device="mps"`, though float64 on MPS is
limited, so CPU float64 is the default for numerical parity.

```
PYTHONPATH=src python -m experiments.sensitivity_experiment
```
