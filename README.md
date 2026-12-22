# RARE: Rare Outcomes in Fast Diffusion Sampling

<p align="center">
    <img align="center" alt="RARE: rare-event analysis of reverse-diffusion error" src="assets/rare.jpeg" width="35%" height="auto"/>
</p>

<p align="center">
A controlled study of how fast diffusion samplers distort rare outcomes.
</p>

**[Quick start](#reproduce-the-report)** · [Results by report section](#results-by-report-section) · [Full experiments](#rerun-the-full-experiments) · [Build the PDF](#build-the-report-pdf)

The [STAT 940 report](report/main.tex) asks whether a fast diffusion sampler preserves the frequency of a rare outcome. We use a three-component Gaussian mixture to separate sampling error from model error, then test step placement in a two-dimensional MNIST latent space.

**Changing where the sampler takes its steps more than halved the eight-step error on both final Gaussian geometries.** Learning the schedule improved the Gaussian results further, but had no clear advantage over quadratic spacing on MNIST. Checking individual samples for instability cost more than spending the same budget on ordinary sampling. A separate experiment shows how sampling error can hide a deliberately biased model.

## Reproduce the report

Use **Python 3.11** from the repository root. The Gaussian cases, MNIST latents and trained checkpoints are checked in. No GPU, training or dataset download is needed to reproduce the tables below.

```bash
# macOS / Linux (bash or zsh)
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export PYTHONPATH=src
```

```powershell
# Windows PowerShell (alternative setup)
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
```

In a new terminal, repeat the activation and `PYTHONPATH` lines. Then run:

```bash
python src/starter/check_data.py
python -m experiments.reproduce_report final
python -m experiments.reproduce_report pilot
python -m experiments.reproduce_report mnist
```

The data check should print `PASS: 18 cases`. The [report runner](src/experiments/reproduce_report.py) reruns sampling and prints the results without overwriting the archived outputs. Compare them with [the report tables](report/sections/results.tex):

- **`final` — §4.3, Tables 1–2.** Each of the six final cases (seeds 940–942) has 6,000 training points, 50,000 clean reference points and 5,000 shared starting points. A point is rare if it is nearest the rare mean, regardless of which component generated it. Signed error in percentage points (pp) is 100 × (generated fraction − clean reference fraction).

  | Rare weight, separation | 8 uniform steps, exact | 8 quadratic steps, exact | M5 minus exact, uniform |
  |---|---:|---:|---:|
  | 1%, 2.8 | +2.98 pp | +1.36 pp | −0.14 pp |
  | 4%, 1.4 | +10.82 pp | +4.80 pp | −0.05 pp |

  Across all six cases, the eight-step mean absolute error falls from **6.90 pp** (uniform) to **2.26 pp** (SchedulerNet, printed as `network`) with the exact score. With the learned score (`M5`) it falls from **6.80 to 2.30 pp**.
- **`pilot` — §4.7, Figure 4 middle.** The [budget predictor](report/sections/appendix_sensitivity.tex) fits all 12 development cases. It predicts 32 steps for the 1% cases and 64 for the 4% cases. All six predictions are sufficient; three are minimal. Including 24 pilot evaluations brings the mean cost for one fresh batch to 72 per point, more than a fixed 64.
- **`mnist` — §4.4, Figure 3.** The [transfer experiment](report/sections/appendix_anas.tex) uses seeds 0, 1 and 2. Expect **2.57%** at four uniform steps versus **0.30%** at 512. At eight steps, the excess is **0.47 pp** for quadratic and **0.46 pp** for SchedulerNet. The paired difference is −0.007 pp (95% interval −0.054 to +0.040).

## Results by report section

The section numbers follow the [methods](report/sections/methods.tex) and [results](report/sections/results.tex) included by `report/main.tex`. The commands below regenerate the numerical results. The PDF uses separately saved plots.

| Report section | Experiment or output to check |
|---|---|
| §4.1 Geometry and rarity | [Factor sweep](#geometry-and-variance-experiments): at 2% weight, increasing separation from 0.8 to 2.0 reduces eight-step uniform excess from 13.7 to 6.7 pp. The 60-layout sweep uses the analytical target, not the clean sample. |
| §4.2 Fixed step positions | [Variance experiments](#geometry-and-variance-experiments): `results/posterior_blobs/em_parameters.csv` contains fitted variances. `results/schedule_variance/summary.csv` covers 100 random four-step schedules. |
| §4.3 Learned schedules and scores | `final` above prints the final rows of Table 1 and point estimates in Table 2. [Full score runs](#gaussian-scores-schedules-and-uncertainty) supply the 60-layout and development rows, seven-budget M5 comparison and 95% intervals. |
| §4.4 MNIST | `mnist` above compares schedules against the same model's 512-step uniform run, not a known exact score. |
| §4.5 Overall quality | `results/learned_schedule/summary.json` → `layouts.8` → `median_sw`. In the diagnostic summary, `development.tid.mean` falls from 4.32 at four steps to −1.97 at 128. |
| §4.6 Individual refinement | `development.exact.mean_per_5000`: the gate leaves 93.5 disagreements versus 61.2 for ordinary sampling at the same cost (21.79 evaluations per start). |
| §4.7 Batch budget | `pilot` above checks stability against each case's 256-step rate with a 0.5 pp tolerance. This measures convergence, not accuracy against clean data. |
| §4.8 Error cancellation | `development.cancellation` → multiplier `0.5`: the half-weight model's signed error changes from +0.29 pp at 32 steps to −0.96 pp at 512. |

The `development` entries above are in [`results/learned_grid_diagnostics/summary.json`](results/learned_grid_diagnostics/summary.json). For §4.5, the archived shared-schedule median is 0.117476 (the report prints 0.118); SchedulerNet's is 0.128345. The ranking is unchanged.

## Rerun the full experiments

These commands take longer and **write to tracked files** under `results/`, `figures/`, or `report/Figures/`. Use a clean copy if you want to preserve the originals. `--frozen` enables the final cases. As [Appendix A.2](report/sections/details.tex) explains, the original comparisons were [fixed in advance](docs/FREEZE.md). The final SchedulerNet test came later, and the pilot was refitted after inspecting final outcomes.

### Gaussian scores, schedules and uncertainty

Run in order. By default, the first three commands reuse the saved models and rerun evaluation. To train from scratch, append `--retrain` to each of those three commands. Retraining can change the last digits across platforms and PyTorch versions.

```bash
# Development and final M5 scores, then schedules on 60 layouts and both splits
python -m experiments.learned_score_experiment
python -m experiments.learned_score_experiment --frozen
python -m experiments.learned_schedule_experiment --frozen

# SchedulerNet sensitivity, tail index and model-bias cancellation
python -m experiments.learned_grid_diagnostics
python -m utils.summarize_learned_grid_diagnostics

# Original two-piece detector on development and final cases
python -m experiments.sensitivity_experiment --schedule two_piece --frozen --out-dir results/sensitivity_final
```

| Result | Where to check |
|---|---|
| Per-seed score comparisons and geometry means | `results/learned_score/records_final.json` and `summary_final.json` (errors are fractions; multiply by 100 for pp) |
| Schedule comparison and sliced Wasserstein distance | `results/learned_schedule/summary.json` and `summary_final.json` (the final case section is also named `dev`) |
| Final 95% intervals, development sensitivity, tail index and cancellation | `results/learned_grid_diagnostics/summary.json` → `archived_final` and `development` |
| Original two-piece detector | `results/sensitivity_final/summary_final.json` → `totals` (856 false rare labels, 0 missed) |

To **rebuild just the intervals and diagnostic summary** from the checked-in records, run `python -m utils.summarize_learned_grid_diagnostics` alone. Its `development.pilot` entry uses the earlier development-only split; use `reproduce_report pilot` for the final-case table.

### Geometry and variance experiments

```bash
python -m experiments.factor_sweep_experiment
python -m experiments.posterior_blobs_experiment
python -m experiments.schedule_variance_experiment
```

These write to `results/factor_sweep/`, `results/posterior_blobs/` and `results/schedule_variance/`, respectively. To reuse the saved sweep, denoised points and variance fits instead, add `--reuse`, `--reuse-samples` and `--reuse` to the respective commands.

### Optional: train from raw MNIST

Only this path needs `torchvision` and internet access for the first MNIST download to `data_mnist/`. It replaces the autoencoder, latents and score checkpoints. Retrain the scores after changing the latent space.

```bash
python -m pip install torchvision
python -m experiments.mnist_latent --epochs 12 --seed 0
python -m experiments.latent_diffusion --retrain
python -m experiments.reproduce_report mnist
```

The [original single-seed experiment](docs/2_generalization/MNIST_REPLICATION.md) in `results/mnist/diffusion/summary.json` reports 2.54% versus 0.32%. The report averages three seeds instead. The separate [additivity experiment](docs/2_generalization/MNIST_ADDITIVITY.md) runs with `python -m experiments.mnist_additivity` (add `--retrain` if you regenerated the latents).

## Build the report PDF

With a LaTeX installation that includes `latexmk`, `pdflatex` and BibTeX, run this from the repository root:

```bash
cd report
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
cd ..
```

This produces `report/main.pdf` using the checked-in figures. It does not run Python or update the numbers written in the LaTeX tables.

## Starter and additional studies

These examples are separate from the main report runs. The [visual tour](docs/VISUAL_TOUR.md) and [research notes](docs/README.md) include earlier experiments with different settings.

```bash
# One development case: equal spacing in variance vs. standard deviation
python src/starter/starter.py --steps 8 16 32 --output uniform.json
python src/starter/starter.py --steps 8 16 32 --schedule quadratic --output quadratic.json

# Weak-score comparison and five-Gaussian extension using saved inputs
python -m experiments.confound_experiment
python -m experiments.sweep5
```

## Project structure

```text
rare/
├── data/                  Course-provided three-component Gaussian cases
├── data5/                 Four-common-plus-one-rare Gaussian cases
├── docs/                  Numbered documentation and research notes
├── figures/               Generated figures
├── report/                LaTeX report, appendices and plots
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

## License

See [`LICENSE.txt`](LICENSE.txt).
