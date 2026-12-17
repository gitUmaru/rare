# Rare-region error after translating blobs from separation 4

**The error still peaks near separation 0.8 to 1.0.** At 8 score evaluations (NFE), translating the blobs reduced the worst absolute error for `uniform` from 15.10 to 12.94 percentage points (pp). The shared schedule had the smallest worst error after translation, 6.81 pp. The network and per-layout schedules rose from about 4.77 pp in the [original sweep](FACTOR_SWEEP.md) to 10.58 and 10.23 pp.

[All 960 measurements](../results/translated_factor_sweep/records.csv) · [Experiment code](../src/experiments/translated_factor_sweep_experiment.py)

## How the samples were reused

For each of six rare weights, I used the original 100,000 starting points at $s=4$, shared across four schedules and four budgets. The sampler used the exact Gaussian-mixture score, explicit Euler steps, starting noise variance 16 and component standard deviation $\sigma=0.35$. The network and per-layout schedules used the grid for **the source layout** $(4,w)$ throughout.

For each of the 96 output batches, I sampled one label $Z$ per point $x$ from the clean mixture posterior at $s=4$. The means are $(-s,0)$, $(s,0)$ and $(0,s)$ in left, right, rare order, with weights $\pi=((1-w)/2,(1-w)/2,w)$. Writing $\mu_k(s)$ for the mean of blob $k$, I used

$$
P(Z=k\mid x)\propto \pi_k \exp\left(-\frac{\lVert x-\mu_k(4)\rVert^2}{2\sigma^2}\right),
\qquad
x_s=x+\mu_Z(s)-\mu_Z(4).
$$

Each point keeps its sampled label and offset from its assigned mean across all ten separations. This preserves each blob's count, shape and spread, including any sampling errors at $s=4$. Only the centers move. Estimates along a curve therefore share sampling noise.

At each separation I counted points nearest the rare mean, equivalently $y>|x|$ in two dimensions. This gives the sampled region probability $q$. The target $p$ is the exact region probability at the **destination** separation. With $A=\Phi(s/(\sqrt{2}\sigma))$, the common and rare blobs contribute the first and second terms respectively in

$$
p=(1-w)A(1-A)+wA^2.
$$

## Figure 1. Where the error is large

Rows show uniform, shared, network and per-layout schedules. Columns show 8 and 32 NFE. Each cell covers one separation and rare weight.

![Signed error in percentage points for the translated samples at 8 and 32 NFE](../figures/translated_factor_sweep/factor_sweep_heatmaps.png)

At 8 NFE the largest signed error for `uniform` occurs at $s=1.0$, $w=0.005$. All three learned schedules peak at $s=0.8$. At 32 NFE all four schedules peak at $s=0.8$.

![Relative error in percent for the translated samples at 8 and 32 NFE](../figures/translated_factor_sweep/factor_sweep_heatmaps_relative.png)

Relative error is $100(q-p)/p$ in percent. The color scale is symmetric logarithmic and linear within $\pm1\%$. At 8 NFE and $w=0.005$, relative error peaks at a larger separation than error in pp for every schedule. They reach 1,388.6% for uniform, 365.2% for shared, 804.4% for network and 746.7% for per-layout.

## Figure 2. How the error varies with separation

Columns show 4, 8, 16 and 32 NFE. Each line follows one weight. The dashed lines mark exact agreement.

![Signed error by separation and weight with four schedules and four budgets](../figures/translated_factor_sweep/factor_sweep_curves.png)

The table compares the **worst absolute error in pp** over all 60 layouts for each schedule and budget. Each entry shows [original sampling at each separation](../results/factor_sweep/records.json) → translation from $s=4$.

| NFE | Uniform | Shared | Network | Per-layout |
|---:|---:|---:|---:|---:|
| 4 | 17.98 → 14.95 | 9.14 → 11.46 | 8.98 → 13.53 | 8.98 → 13.13 |
| 8 | 15.10 → 12.94 | 4.90 → 6.81 | 4.77 → 10.58 | 4.77 → 10.23 |
| 16 | 11.58 → 9.94 | 2.79 → 3.40 | 2.43 → 7.13 | 2.42 → 7.19 |
| 32 | 8.22 → 6.66 | 1.30 → 1.90 | 1.29 → 5.16 | 1.29 → 4.73 |

Uniform's absolute error fell in all 216 comparisons at $s<4$. The shared schedule had the lowest worst error after translation at every budget. For network and per-layout, the comparison also includes the effect of using the grid chosen at $s=4$ instead of adapting it to each destination.

![Sampled to true probability ratio on a logarithmic axis by separation and weight](../figures/translated_factor_sweep/factor_sweep_curves_ratio.png)

For uniform at 8 NFE and $w=0.005$, the error in pp peaks at $s=1.0$, while $q/p$ peaks at $s=1.6$. Between those separations, $q$ falls from 15.53% to 8.34%, but $p$ falls faster, from 2.59% to 0.56%. The ratio rises from 6.00 to 14.89. At the same weight and budget, the peak ratios are 4.65 for shared, 9.04 for network and 8.47 for per-layout.

### Which blobs contribute to the peaks?

The same 100,000 uniform samples at 8 NFE and $w=0.005$ have 1,137 posterior labels assigned to the rare blob. The table counts only points that land in the rare region. Expected counts use the two terms of $p$ above, rounded to the nearest point.

| Separation | From common blobs | Expected from common | From rare blob | Expected from rare | Total observed |
|---:|---:|---:|---:|---:|---:|
| 1.0 | 15,285 | 2,110 | 243 | 479 | 15,528 |
| 1.6 | 7,998 | 61 | 344 | 499 | 8,342 |

At both peaks the excess comes from the common blobs. At $s=1.6$ alone, they contribute 7,937 more hits than expected, while the rare blob contributes about 155 fewer. This breakdown describes the translated samples. The original sweep did not track these labels.

## Reproduction and checks

Run the following from the repository root with the saved [learned schedules](../results/learned_schedule/).

```bash
OMP_NUM_THREADS=4 PYTHONPATH=src python3 -m experiments.translated_factor_sweep_experiment
```

The starting seeds are 9000 through 9005 in increasing weight order. Within each weight, the same uniform random numbers sample from each batch's own posterior. The CSV records the three label counts, total rare-region hits and hits from the rare blob. I verified that all 96 batches kept their label counts across separations and that all 96 hit counts at $s=4$ matched the original sweep exactly.
