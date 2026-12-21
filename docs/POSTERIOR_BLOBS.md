# Blob membership and spread after denoising

We fit a separate three-component Gaussian mixture by **expectation-maximization (EM)** to each set of 10,000 denoised points.
Ten separations and five rare weights give 50 layouts. The variance comparison covers 11 schedules at 4 and 32 steps (1,100 fits). The weight plots, region counts and layout tables cover five of those schedules (500 fits). We **fix the three means at their ground-truth positions** and estimate only the weights and variances.

[Fitted weights](#fitted-weights-by-blob) · [Browse layouts](#layouts) · [Variance heatmaps](#relative-variance-by-blob) · [Variance data](../results/posterior_blobs/variance_comparison.csv) · [EM parameters](../results/posterior_blobs/em_parameters.csv) · [Region counts](../results/posterior_blobs/regions.csv) · [Sample variances](../results/posterior_blobs/variances.csv) · [Reproduction](#reproduction)

## Interpreting the fits

The centers stay at $(-s,0)$, $(s,0)$ and $(0,s)$ throughout EM. Crosses show these fixed locations.
Each blob has its own weight and one variance shared by its x and y axes. We initialize the weights and variances at their clean values and update them using the denoised points.

The rare weight in each layout heading is the initial weight $w$. The fitted rare weight can differ from $w$, even with the center fixed.
The sampled count varies around the sum of the final rare posterior probabilities. We use the same label for a point's plot color, region counts and sample variance.

## Fitted weights by blob

Each cell reports the **fitted EM weight as a percentage**. Read the same cell in all three figures to see how a run divides its weight among the components. The three values sum to 100% before rounding.

| Initial rare weight | 0.5% | 2% | 5% | 10% | 20% |
|:---|---:|---:|---:|---:|---:|
| Initial weight of each common blob | 49.75% | 49% | 47.5% | 45% | 40% |

The rare plot uses a logarithmic color scale so weights below 1% remain visible. The two common plots share a linear scale.

![Fitted rare blob weights for all 500 runs](../figures/posterior_blobs/rare_weight.png)

![Fitted left blob weights for all 500 runs](../figures/posterior_blobs/left_weight.png)

![Fitted right blob weights for all 500 runs](../figures/posterior_blobs/right_weight.png)

### Rare counts at separation 2.0 and weight 0.005

The clean expectation is 50 rare points out of 10,000. Each row below uses the same noisy inputs and uniform draws. [View the plots](#separation-20-and-weight-0005).

| Steps | Schedule | Fitted rare weight | Fitted rare variance | Sampled rare count |
|---:|:---|---:|---:|---:|
| 4 | Uniform | 1.242% | 0.4865 | 125 |
| 4 | Quadratic | 1.564% | 0.6301 | 154 |
| 4 | Two-piece | 3.410% | 0.4048 | 341 |
| 4 | Network | 2.614% | 0.4581 | 267 |
| 4 | Per-layout | 2.586% | 0.4597 | 263 |
| 32 | Uniform | 1.451% | 0.9415 | 147 |
| 32 | Quadratic | 0.895% | 0.2134 | 88 |
| 32 | Two-piece | 0.903% | 0.1673 | 90 |
| 32 | Network | 0.820% | 0.1629 | 80 |
| 32 | Per-layout | 0.836% | 0.1886 | 83 |

## Where points from each blob land

Each layout has two figures with **one row per posterior-sampled blob** and one column per schedule.
The dark lines show the original nearest-mean regions for comparison. The rare region lies above $y=|x|$. Below that V, the ray $x=0, y\leq 0$ separates left and right.
The regions stay fixed across samplers and play no role in fitting or drawing labels.

**Outside** gives the percentage of each sampled group lying in another region. The counts below it show the two destinations.
These are final positions. Overlapping Gaussians can produce points outside their own regions even under exact sampling.

### Example with overlapping blobs

At [separation 0.4 and weight 0.005](#separation-04-and-weight-0005), the 32-step two-piece sampler gives the following counts.

| Sampled blob | Left region | Right region | Rare region | Outside own region |
|:---|---:|---:|---:|---:|
| Left | 3,711 | 484 | 885 | 26.9% |
| Right | 479 | 3,589 | 841 | 26.9% |
| Rare | 4 | 3 | 4 | 63.6% |

The rare mean stays at (0, 0.4). Its fitted weight is 0.121% and its fitted variance is 0.5882.

## Median EM variance

Each cell reports the median fitted variance over 50 layouts and its ratio to the clean variance **0.1225**.
The clean variance serves as a benchmark here. Each fitted component has its own estimated variance per axis.
EM uses posterior probabilities and squared distances from the fixed center. The sample variances use randomly drawn labels and deviations from each group's sample mean. Both quantities appear in the layout tables.

| Steps | Schedule | Left variance | Right variance | Rare variance |
|---:|:---|---:|---:|---:|
| 4 | Uniform | 1.3178 (10.76×) | 1.3125 (10.71×) | 1.1697 (9.55×) |
| 4 | Quadratic | 0.6679 (5.45×) | 0.6632 (5.41×) | 0.7198 (5.88×) |
| 4 | Power 1.5 | 0.5395 (4.40×) | 0.5419 (4.42×) | 0.6382 (5.21×) |
| 4 | Power 2 | 0.6133 (5.01×) | 0.6121 (5.00×) | 0.6988 (5.70×) |
| 4 | Power 4 | 1.0476 (8.55×) | 1.0494 (8.57×) | 1.1872 (9.69×) |
| 4 | EDM 7 | 1.5236 (12.44×) | 1.5453 (12.61×) | 1.7560 (14.33×) |
| 4 | Geometric | 0.8909 (7.27×) | 0.8850 (7.22×) | 0.9988 (8.15×) |
| 4 | Two-piece | 0.5242 (4.28×) | 0.5188 (4.23×) | 0.6280 (5.13×) |
| 4 | Shared | 0.5081 (4.15×) | 0.5020 (4.10×) | 0.5776 (4.71×) |
| 4 | Network | 0.5788 (4.72×) | 0.5725 (4.67×) | 0.8653 (7.06×) |
| 4 | Per-layout | 0.5906 (4.82×) | 0.5742 (4.69×) | 0.8448 (6.90×) |
| 32 | Uniform | 0.2844 (2.32×) | 0.2860 (2.33×) | 0.3098 (2.53×) |
| 32 | Quadratic | 0.1591 (1.30×) | 0.1589 (1.30×) | 0.1730 (1.41×) |
| 32 | Power 1.5 | 0.1535 (1.25×) | 0.1532 (1.25×) | 0.1637 (1.34×) |
| 32 | Power 2 | 0.1547 (1.26×) | 0.1541 (1.26×) | 0.1653 (1.35×) |
| 32 | Power 4 | 0.1687 (1.38×) | 0.1690 (1.38×) | 0.1837 (1.50×) |
| 32 | EDM 7 | 0.1707 (1.39×) | 0.1719 (1.40×) | 0.1856 (1.52×) |
| 32 | Geometric | 0.1531 (1.25×) | 0.1537 (1.25×) | 0.1627 (1.33×) |
| 32 | Two-piece | 0.1513 (1.24×) | 0.1510 (1.23×) | 0.1616 (1.32×) |
| 32 | Shared | 0.1480 (1.21×) | 0.1482 (1.21×) | 0.1539 (1.26×) |
| 32 | Network | 0.1500 (1.22×) | 0.1517 (1.24×) | 0.1713 (1.40×) |
| 32 | Per-layout | 0.1525 (1.25×) | 0.1536 (1.25×) | 0.1773 (1.45×) |

## Relative variance by blob

Each heatmap compares [eight hand-designed and three learned schedules](FACTOR_SWEEP.md#hand-designed-and-learned-step-schedules) at **4 and 32 steps**.
Within each panel, rows show separation and columns show initial rare weight. Each cell divides the fitted EM variance by **0.1225**, so **1.00×** matches the clean variance.
All three figures use the same logarithmic color scale. Select a figure to see it at full resolution or [download the values](../results/posterior_blobs/variance_comparison.csv).

### Left common blob

[![Left common blob relative variance across 11 schedules at 4 and 32 steps](../figures/posterior_blobs/left_variance.png)](../figures/posterior_blobs/left_variance.png)

### Right common blob

[![Right common blob relative variance across 11 schedules at 4 and 32 steps](../figures/posterior_blobs/right_variance.png)](../figures/posterior_blobs/right_variance.png)

### Rare blob

[![Rare blob relative variance across 11 schedules at 4 and 32 steps](../figures/posterior_blobs/rare_variance.png)](../figures/posterior_blobs/rare_variance.png)

## How a point gets its color

The [EM implementation](../src/models/blob_em.py) uses one initialization per run. The first E-step uses means $(-s,0)$, $(s,0)$ and $(0,s)$, per-axis variances $0.35^2=0.1225$ and weights $((1-w)/2,(1-w)/2,w)$.
Every M-step keeps the means fixed and updates only the component weights and per-axis variances.

For point $z_i$, the E-step computes probabilities using the current weights $\pi_k$, fixed means $\mu_k$ and per-axis variances $v_k$ in two dimensions.

$$
r_{ik} = \frac{(\pi_k/v_k)\exp(-\lVert z_i-\mu_k\rVert^2/(2v_k))}
{\sum_j (\pi_j/v_j)\exp(-\lVert z_i-\mu_j\rVert^2/(2v_j))}.
$$

The M-step uses $N_k=\sum_i r_{ik}$ to update each component.

$$
\pi_k = N_k/N,\qquad
v_k = \frac{\sum_i r_{ik}\lVert z_i-\mu_k\rVert^2}{2N_k}.
$$

We floor each variance at $10^{-8}$ times the batch's mean axis variance and stop when the mean log likelihood changes by less than $10^{-7}$.
Each point gets one categorical draw from its final responsibilities. The plot colors, region counts and sample variances use those draws.
EM parameters use the full probabilities. A fitted component is an estimate from the denoised sample and may differ from a generating component.

## Sampling setup

The [starter generator](../src/starter/generate_data.py) draws from the mixture with variance $0.35^2+16$ per axis.
The [starter sampler](../src/starter/starter.py) uses the exact score and explicit Euler steps from added variance 16 to 0.
All 22 runs within a layout share the same 10,000 noisy inputs. The ten runs in the layout tables also share one independent uniform draw per point for sampling posterior labels.
The variance comparison reuses those ten EM fits and fits the other six schedules at both step counts using the same fixed means.

The [factor sweep](FACTOR_SWEEP.md) defines the schedules. Uniform spaces steps equally in variance, quadratic spaces them equally in noise standard deviation, and two-piece splits the steps equally between noise levels 4 to 1 and 1 to 0.
Shared uses one learned grid per step count across all layouts. Network predicts the grid from the layout. Per-layout fits one grid for each layout and step count.
All three learned methods trained against a smoothed nearest-mean region objective. The labels here come from the fitted EM posterior.

We reused the saved networks and the [shared and per-layout grids](../results/learned_schedule/schedules.json) from the factor sweep.

<a name="layouts"></a>

## Layouts

Select a rare weight in the row for the desired separation. Crosses mark the fixed ground-truth means. The weight in the heading identifies the original layout.
All scatter plots use the same scale from −10 to 10 on both axes across all layouts, schedules and step counts.
The combined figure colors all 10,000 points by sampled blob (blue left, teal right, orange rare).

| Separation | 0.5% | 2% | 5% | 10% | 20% |
|---:|---:|---:|---:|---:|---:|
| 0.4 | [0.005](#separation-04-and-weight-0005) | [0.02](#separation-04-and-weight-002) | [0.05](#separation-04-and-weight-005) | [0.1](#separation-04-and-weight-01) | [0.2](#separation-04-and-weight-02) |
| 0.6 | [0.005](#separation-06-and-weight-0005) | [0.02](#separation-06-and-weight-002) | [0.05](#separation-06-and-weight-005) | [0.1](#separation-06-and-weight-01) | [0.2](#separation-06-and-weight-02) |
| 0.8 | [0.005](#separation-08-and-weight-0005) | [0.02](#separation-08-and-weight-002) | [0.05](#separation-08-and-weight-005) | [0.1](#separation-08-and-weight-01) | [0.2](#separation-08-and-weight-02) |
| 1.0 | [0.005](#separation-10-and-weight-0005) | [0.02](#separation-10-and-weight-002) | [0.05](#separation-10-and-weight-005) | [0.1](#separation-10-and-weight-01) | [0.2](#separation-10-and-weight-02) |
| 1.2 | [0.005](#separation-12-and-weight-0005) | [0.02](#separation-12-and-weight-002) | [0.05](#separation-12-and-weight-005) | [0.1](#separation-12-and-weight-01) | [0.2](#separation-12-and-weight-02) |
| 1.6 | [0.005](#separation-16-and-weight-0005) | [0.02](#separation-16-and-weight-002) | [0.05](#separation-16-and-weight-005) | [0.1](#separation-16-and-weight-01) | [0.2](#separation-16-and-weight-02) |
| 2.0 | [0.005](#separation-20-and-weight-0005) | [0.02](#separation-20-and-weight-002) | [0.05](#separation-20-and-weight-005) | [0.1](#separation-20-and-weight-01) | [0.2](#separation-20-and-weight-02) |
| 2.4 | [0.005](#separation-24-and-weight-0005) | [0.02](#separation-24-and-weight-002) | [0.05](#separation-24-and-weight-005) | [0.1](#separation-24-and-weight-01) | [0.2](#separation-24-and-weight-02) |
| 3.2 | [0.005](#separation-32-and-weight-0005) | [0.02](#separation-32-and-weight-002) | [0.05](#separation-32-and-weight-005) | [0.1](#separation-32-and-weight-01) | [0.2](#separation-32-and-weight-02) |
| 4.0 | [0.005](#separation-40-and-weight-0005) | [0.02](#separation-40-and-weight-002) | [0.05](#separation-40-and-weight-005) | [0.1](#separation-40-and-weight-01) | [0.2](#separation-40-and-weight-02) |

<a name="separation-04-and-weight-0005"></a>

### Separation 0.4 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.005](../figures/posterior_blobs/s0.4_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.005](../figures/posterior_blobs/s0.4_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.005](../figures/posterior_blobs/s0.4_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.833% · 1.2276 (10.02×) | 46.946% · 1.3580 (11.09×) | 3.220% · 0.8993 (7.34×) |
| 4 | Quadratic | 50.590% · 0.6325 (5.16×) | 48.423% · 0.6752 (5.51×) | 0.988% · 0.4861 (3.97×) |
| 4 | Two-piece | 50.964% · 0.5424 (4.43×) | 48.962% · 0.5703 (4.66×) | 0.074% · 1.6641 (13.58×) |
| 4 | Network | 50.998% · 0.6242 (5.10×) | 48.963% · 0.6580 (5.37×) | 0.039% · 1.0717 (8.75×) |
| 4 | Per-layout | 51.003% · 0.6366 (5.20×) | 48.957% · 0.6713 (5.48×) | 0.040% · 1.0423 (8.51×) |
| 32 | Uniform | 49.977% · 0.2602 (2.12×) | 48.450% · 0.2713 (2.21×) | 1.573% · 0.1387 (1.13×) |
| 32 | Quadratic | 50.603% · 0.1539 (1.26×) | 49.270% · 0.1580 (1.29×) | 0.127% · 0.5974 (4.88×) |
| 32 | Two-piece | 50.598% · 0.1486 (1.21×) | 49.282% · 0.1524 (1.24×) | 0.121% · 0.5882 (4.80×) |
| 32 | Network | 50.601% · 0.1500 (1.22×) | 49.283% · 0.1538 (1.26×) | 0.117% · 0.6009 (4.91×) |
| 32 | Per-layout | 50.601% · 0.1506 (1.23×) | 49.282% · 0.1544 (1.26×) | 0.117% · 0.6033 (4.92×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 5,032 | 1.2020 (9.81×) | 4,674 | 1.3852 (11.31×) | 294 | 0.9569 (7.81×) |
| 4 | Quadratic | 5,100 | 0.6232 (5.09×) | 4,794 | 0.6850 (5.59×) | 106 | 0.5138 (4.19×) |
| 4 | Two-piece | 5,117 | 0.5361 (4.38×) | 4,877 | 0.5756 (4.70×) | 6 | 1.6344 (13.34×) |
| 4 | Network | 5,130 | 0.6165 (5.03×) | 4,865 | 0.6642 (5.42×) | 5 | 1.8143 (14.81×) |
| 4 | Per-layout | 5,137 | 0.6295 (5.14×) | 4,858 | 0.6777 (5.53×) | 5 | 1.8497 (15.10×) |
| 32 | Uniform | 5,037 | 0.2579 (2.11×) | 4,807 | 0.2696 (2.20×) | 156 | 0.1557 (1.27×) |
| 32 | Quadratic | 5,082 | 0.1529 (1.25×) | 4,907 | 0.1567 (1.28×) | 11 | 0.5436 (4.44×) |
| 32 | Two-piece | 5,080 | 0.1481 (1.21×) | 4,909 | 0.1512 (1.23×) | 11 | 0.5311 (4.34×) |
| 32 | Network | 5,077 | 0.1494 (1.22×) | 4,912 | 0.1526 (1.25×) | 11 | 0.5364 (4.38×) |
| 32 | Per-layout | 5,076 | 0.1499 (1.22×) | 4,913 | 0.1533 (1.25×) | 11 | 0.5382 (4.39×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.4_w0.005.npz)

<a name="separation-04-and-weight-002"></a>

### Separation 0.4 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.02](../figures/posterior_blobs/s0.4_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.02](../figures/posterior_blobs/s0.4_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.02](../figures/posterior_blobs/s0.4_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.291% · 1.2659 (10.33×) | 48.272% · 1.2350 (10.08×) | 7.437% · 1.5043 (12.28×) |
| 4 | Quadratic | 46.472% · 0.6474 (5.28×) | 49.495% · 0.6361 (5.19×) | 4.034% · 0.7770 (6.34×) |
| 4 | Two-piece | 47.830% · 0.5557 (4.54×) | 50.633% · 0.5471 (4.47×) | 1.537% · 0.7719 (6.30×) |
| 4 | Network | 47.977% · 0.6552 (5.35×) | 50.935% · 0.6453 (5.27×) | 1.088% · 0.9122 (7.45×) |
| 4 | Per-layout | 47.978% · 0.6519 (5.32×) | 50.930% · 0.6421 (5.24×) | 1.092% · 0.9085 (7.42×) |
| 32 | Uniform | 46.899% · 0.2630 (2.15×) | 49.115% · 0.2597 (2.12×) | 3.986% · 0.2687 (2.19×) |
| 32 | Quadratic | 47.885% · 0.1555 (1.27×) | 49.784% · 0.1540 (1.26×) | 2.331% · 0.1927 (1.57×) |
| 32 | Two-piece | 48.028% · 0.1501 (1.23×) | 49.903% · 0.1488 (1.21×) | 2.069% · 0.1993 (1.63×) |
| 32 | Network | 48.156% · 0.1525 (1.25×) | 50.032% · 0.1512 (1.23×) | 1.812% · 0.2156 (1.76×) |
| 32 | Per-layout | 48.164% · 0.1531 (1.25×) | 50.041% · 0.1518 (1.24×) | 1.795% · 0.2175 (1.78×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,476 | 1.2804 (10.45×) | 4,766 | 1.2318 (10.06×) | 758 | 1.3808 (11.27×) |
| 4 | Quadratic | 4,689 | 0.6546 (5.34×) | 4,906 | 0.6308 (5.15×) | 405 | 0.7282 (5.94×) |
| 4 | Two-piece | 4,849 | 0.5637 (4.60×) | 4,997 | 0.5394 (4.40×) | 154 | 0.7024 (5.73×) |
| 4 | Network | 4,860 | 0.6641 (5.42×) | 5,034 | 0.6351 (5.18×) | 106 | 0.8327 (6.80×) |
| 4 | Per-layout | 4,859 | 0.6609 (5.39×) | 5,033 | 0.6314 (5.15×) | 108 | 0.8310 (6.78×) |
| 32 | Uniform | 4,689 | 0.2613 (2.13×) | 4,893 | 0.2558 (2.09×) | 418 | 0.2485 (2.03×) |
| 32 | Quadratic | 4,796 | 0.1561 (1.27×) | 4,952 | 0.1531 (1.25×) | 252 | 0.1740 (1.42×) |
| 32 | Two-piece | 4,801 | 0.1507 (1.23×) | 4,986 | 0.1482 (1.21×) | 213 | 0.1839 (1.50×) |
| 32 | Network | 4,811 | 0.1532 (1.25×) | 4,996 | 0.1505 (1.23×) | 193 | 0.1952 (1.59×) |
| 32 | Per-layout | 4,816 | 0.1538 (1.26×) | 4,993 | 0.1511 (1.23×) | 191 | 0.1975 (1.61×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.4_w0.02.npz)

<a name="separation-04-and-weight-005"></a>

### Separation 0.4 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.05](../figures/posterior_blobs/s0.4_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.05](../figures/posterior_blobs/s0.4_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.05](../figures/posterior_blobs/s0.4_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.834% · 1.2835 (10.48×) | 45.845% · 1.3247 (10.81×) | 5.321% · 0.9150 (7.47×) |
| 4 | Quadratic | 49.297% · 0.6543 (5.34×) | 47.084% · 0.6668 (5.44×) | 3.619% · 0.5169 (4.22×) |
| 4 | Two-piece | 50.242% · 0.5579 (4.55×) | 48.256% · 0.5654 (4.62×) | 1.502% · 0.7252 (5.92×) |
| 4 | Network | 50.597% · 0.6907 (5.64×) | 48.475% · 0.7003 (5.72×) | 0.928% · 0.8995 (7.34×) |
| 4 | Per-layout | 50.590% · 0.6830 (5.58×) | 48.477% · 0.6924 (5.65×) | 0.934% · 0.8916 (7.28×) |
| 32 | Uniform | 48.019% · 0.2672 (2.18×) | 46.519% · 0.2700 (2.20×) | 5.463% · 0.1926 (1.57×) |
| 32 | Quadratic | 48.295% · 0.1568 (1.28×) | 47.170% · 0.1581 (1.29×) | 4.535% · 0.1573 (1.28×) |
| 32 | Two-piece | 48.444% · 0.1514 (1.24×) | 47.341% · 0.1527 (1.25×) | 4.215% · 0.1627 (1.33×) |
| 32 | Network | 48.651% · 0.1558 (1.27×) | 47.533% · 0.1570 (1.28×) | 3.816% · 0.1822 (1.49×) |
| 32 | Per-layout | 48.678% · 0.1569 (1.28×) | 47.556% · 0.1581 (1.29×) | 3.766% · 0.1855 (1.51×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,829 | 1.2864 (10.50×) | 4,593 | 1.3215 (10.79×) | 578 | 0.9340 (7.62×) |
| 4 | Quadratic | 4,857 | 0.6569 (5.36×) | 4,752 | 0.6690 (5.46×) | 391 | 0.5134 (4.19×) |
| 4 | Two-piece | 4,976 | 0.5613 (4.58×) | 4,842 | 0.5685 (4.64×) | 182 | 0.6812 (5.56×) |
| 4 | Network | 5,004 | 0.6907 (5.64×) | 4,872 | 0.7024 (5.73×) | 124 | 0.8377 (6.84×) |
| 4 | Per-layout | 5,002 | 0.6835 (5.58×) | 4,874 | 0.6943 (5.67×) | 124 | 0.8294 (6.77×) |
| 32 | Uniform | 4,766 | 0.2710 (2.21×) | 4,636 | 0.2682 (2.19×) | 598 | 0.1991 (1.63×) |
| 32 | Quadratic | 4,824 | 0.1582 (1.29×) | 4,683 | 0.1580 (1.29×) | 493 | 0.1608 (1.31×) |
| 32 | Two-piece | 4,849 | 0.1531 (1.25×) | 4,696 | 0.1523 (1.24×) | 455 | 0.1654 (1.35×) |
| 32 | Network | 4,877 | 0.1574 (1.28×) | 4,706 | 0.1562 (1.28×) | 417 | 0.1853 (1.51×) |
| 32 | Per-layout | 4,881 | 0.1584 (1.29×) | 4,708 | 0.1576 (1.29×) | 411 | 0.1876 (1.53×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.4_w0.05.npz)

<a name="separation-04-and-weight-01"></a>

### Separation 0.4 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.1](../figures/posterior_blobs/s0.4_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.1](../figures/posterior_blobs/s0.4_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.1](../figures/posterior_blobs/s0.4_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 46.358% · 1.3149 (10.73×) | 42.971% · 1.3065 (10.67×) | 10.671% · 1.3773 (11.24×) |
| 4 | Quadratic | 46.668% · 0.6723 (5.49×) | 44.142% · 0.6670 (5.44×) | 9.190% · 0.7212 (5.89×) |
| 4 | Two-piece | 47.487% · 0.5760 (4.70×) | 45.097% · 0.5721 (4.67×) | 7.416% · 0.6894 (5.63×) |
| 4 | Network | 47.945% · 0.7604 (6.21×) | 45.282% · 0.7568 (6.18×) | 6.773% · 0.9104 (7.43×) |
| 4 | Per-layout | 47.961% · 0.7583 (6.19×) | 45.301% · 0.7547 (6.16×) | 6.738% · 0.9085 (7.42×) |
| 32 | Uniform | 45.629% · 0.2746 (2.24×) | 43.803% · 0.2718 (2.22×) | 10.569% · 0.2684 (2.19×) |
| 32 | Quadratic | 45.997% · 0.1627 (1.33×) | 44.305% · 0.1610 (1.31×) | 9.698% · 0.1745 (1.42×) |
| 32 | Two-piece | 46.133% · 0.1572 (1.28×) | 44.435% · 0.1557 (1.27×) | 9.432% · 0.1732 (1.41×) |
| 32 | Network | 46.348% · 0.1647 (1.34×) | 44.629% · 0.1632 (1.33×) | 9.023% · 0.1899 (1.55×) |
| 32 | Per-layout | 46.791% · 0.1953 (1.59×) | 45.016% · 0.1937 (1.58×) | 8.193% · 0.2433 (1.99×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,612 | 1.3487 (11.01×) | 4,317 | 1.2677 (10.35×) | 1,071 | 1.3954 (11.39×) |
| 4 | Quadratic | 4,657 | 0.6834 (5.58×) | 4,439 | 0.6509 (5.31×) | 904 | 0.7458 (6.09×) |
| 4 | Two-piece | 4,737 | 0.5852 (4.78×) | 4,528 | 0.5616 (4.58×) | 735 | 0.7206 (5.88×) |
| 4 | Network | 4,797 | 0.7719 (6.30×) | 4,526 | 0.7392 (6.03×) | 677 | 0.9467 (7.73×) |
| 4 | Per-layout | 4,799 | 0.7698 (6.28×) | 4,524 | 0.7374 (6.02×) | 677 | 0.9444 (7.71×) |
| 32 | Uniform | 4,541 | 0.2786 (2.27×) | 4,374 | 0.2680 (2.19×) | 1,085 | 0.2691 (2.20×) |
| 32 | Quadratic | 4,597 | 0.1654 (1.35×) | 4,415 | 0.1590 (1.30×) | 988 | 0.1822 (1.49×) |
| 32 | Two-piece | 4,601 | 0.1597 (1.30×) | 4,445 | 0.1541 (1.26×) | 954 | 0.1804 (1.47×) |
| 32 | Network | 4,623 | 0.1675 (1.37×) | 4,462 | 0.1619 (1.32×) | 915 | 0.1968 (1.61×) |
| 32 | Per-layout | 4,660 | 0.1986 (1.62×) | 4,526 | 0.1918 (1.57×) | 814 | 0.2542 (2.07×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.4_w0.1.npz)

<a name="separation-04-and-weight-02"></a>

### Separation 0.4 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.2](../figures/posterior_blobs/s0.4_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.2](../figures/posterior_blobs/s0.4_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.2](../figures/posterior_blobs/s0.4_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 40.175% · 1.2912 (10.54×) | 42.649% · 1.2051 (9.84×) | 17.176% · 1.4437 (11.79×) |
| 4 | Quadratic | 40.659% · 0.6570 (5.36×) | 42.571% · 0.6252 (5.10×) | 16.771% · 0.7276 (5.94×) |
| 4 | Two-piece | 41.444% · 0.5654 (4.62×) | 43.277% · 0.5424 (4.43×) | 15.280% · 0.6513 (5.32×) |
| 4 | Network | 41.962% · 0.8275 (6.76×) | 44.084% · 0.7934 (6.48×) | 13.953% · 0.9446 (7.71×) |
| 4 | Per-layout | 41.107% · 0.6685 (5.46×) | 43.035% · 0.6395 (5.22×) | 15.858% · 0.7633 (6.23×) |
| 32 | Uniform | 39.952% · 0.2666 (2.18×) | 41.431% · 0.2584 (2.11×) | 18.617% · 0.2713 (2.22×) |
| 32 | Quadratic | 40.138% · 0.1584 (1.29×) | 41.561% · 0.1550 (1.27×) | 18.300% · 0.1654 (1.35×) |
| 32 | Two-piece | 40.231% · 0.1533 (1.25×) | 41.659% · 0.1500 (1.22×) | 18.109% · 0.1621 (1.32×) |
| 32 | Network | 40.473% · 0.1655 (1.35×) | 41.912% · 0.1618 (1.32×) | 17.615% · 0.1817 (1.48×) |
| 32 | Per-layout | 40.484% · 0.1966 (1.61×) | 41.930% · 0.1916 (1.56×) | 17.586% · 0.2222 (1.81×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,040 | 1.2952 (10.57×) | 4,253 | 1.2036 (9.83×) | 1,707 | 1.4418 (11.77×) |
| 4 | Quadratic | 4,079 | 0.6564 (5.36×) | 4,242 | 0.6241 (5.09×) | 1,679 | 0.7338 (5.99×) |
| 4 | Two-piece | 4,164 | 0.5620 (4.59×) | 4,279 | 0.5383 (4.39×) | 1,557 | 0.6599 (5.39×) |
| 4 | Network | 4,206 | 0.8243 (6.73×) | 4,371 | 0.7970 (6.51×) | 1,423 | 0.9325 (7.61×) |
| 4 | Per-layout | 4,134 | 0.6669 (5.44×) | 4,264 | 0.6394 (5.22×) | 1,602 | 0.7658 (6.25×) |
| 32 | Uniform | 3,997 | 0.2657 (2.17×) | 4,117 | 0.2595 (2.12×) | 1,886 | 0.2760 (2.25×) |
| 32 | Quadratic | 4,014 | 0.1569 (1.28×) | 4,146 | 0.1557 (1.27×) | 1,840 | 0.1688 (1.38×) |
| 32 | Two-piece | 4,024 | 0.1521 (1.24×) | 4,165 | 0.1513 (1.23×) | 1,811 | 0.1654 (1.35×) |
| 32 | Network | 4,044 | 0.1637 (1.34×) | 4,185 | 0.1618 (1.32×) | 1,771 | 0.1861 (1.52×) |
| 32 | Per-layout | 4,053 | 0.1947 (1.59×) | 4,173 | 0.1913 (1.56×) | 1,774 | 0.2231 (1.82×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.4_w0.2.npz)

<a name="separation-06-and-weight-0005"></a>

### Separation 0.6 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.005](../figures/posterior_blobs/s0.6_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.005](../figures/posterior_blobs/s0.6_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.005](../figures/posterior_blobs/s0.6_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.773% · 1.2850 (10.49×) | 48.124% · 1.2834 (10.48×) | 4.103% · 1.0981 (8.96×) |
| 4 | Quadratic | 49.482% · 0.6557 (5.35×) | 49.691% · 0.6571 (5.36×) | 0.828% · 0.6505 (5.31×) |
| 4 | Two-piece | 49.912% · 0.5532 (4.52×) | 50.046% · 0.5551 (4.53×) | 0.042% · 0.8960 (7.31×) |
| 4 | Network | 49.919% · 0.6116 (4.99×) | 50.047% · 0.6137 (5.01×) | 0.034% · 1.0442 (8.52×) |
| 4 | Per-layout | 49.920% · 0.6044 (4.93×) | 50.047% · 0.6065 (4.95×) | 0.034% · 1.0330 (8.43×) |
| 32 | Uniform | 49.004% · 0.2695 (2.20×) | 49.066% · 0.2700 (2.20×) | 1.930% · 0.1283 (1.05×) |
| 32 | Quadratic | 49.822% · 0.1576 (1.29×) | 49.690% · 0.1576 (1.29×) | 0.488% · 0.1042 (0.85×) |
| 32 | Two-piece | 49.920% · 0.1510 (1.23×) | 49.759% · 0.1509 (1.23×) | 0.322% · 0.1353 (1.10×) |
| 32 | Network | 49.969% · 0.1509 (1.23×) | 49.801% · 0.1509 (1.23×) | 0.231% · 0.1656 (1.35×) |
| 32 | Per-layout | 49.967% · 0.1508 (1.23×) | 49.799% · 0.1507 (1.23×) | 0.234% · 0.1636 (1.34×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,714 | 1.2814 (10.46×) | 4,894 | 1.2954 (10.57×) | 392 | 1.0906 (8.90×) |
| 4 | Quadratic | 4,918 | 0.6558 (5.35×) | 5,006 | 0.6593 (5.38×) | 76 | 0.5981 (4.88×) |
| 4 | Two-piece | 4,930 | 0.5520 (4.51×) | 5,065 | 0.5570 (4.55×) | 5 | 0.5986 (4.89×) |
| 4 | Network | 4,932 | 0.6097 (4.98×) | 5,063 | 0.6139 (5.01×) | 5 | 0.6543 (5.34×) |
| 4 | Per-layout | 4,933 | 0.6018 (4.91×) | 5,063 | 0.6059 (4.95×) | 4 | 0.8445 (6.89×) |
| 32 | Uniform | 4,857 | 0.2702 (2.21×) | 4,980 | 0.2723 (2.22×) | 163 | 0.1317 (1.07×) |
| 32 | Quadratic | 4,974 | 0.1594 (1.30×) | 4,988 | 0.1584 (1.29×) | 38 | 0.1210 (0.99×) |
| 32 | Two-piece | 4,985 | 0.1528 (1.25×) | 4,990 | 0.1518 (1.24×) | 25 | 0.1572 (1.28×) |
| 32 | Network | 4,995 | 0.1527 (1.25×) | 4,988 | 0.1515 (1.24×) | 17 | 0.1727 (1.41×) |
| 32 | Per-layout | 4,995 | 0.1525 (1.24×) | 4,988 | 0.1514 (1.24×) | 17 | 0.1725 (1.41×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.6_w0.005.npz)

<a name="separation-06-and-weight-002"></a>

### Separation 0.6 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.02](../figures/posterior_blobs/s0.6_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.02](../figures/posterior_blobs/s0.6_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.02](../figures/posterior_blobs/s0.6_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.956% · 1.2760 (10.42×) | 47.492% · 1.2696 (10.36×) | 6.552% · 1.3706 (11.19×) |
| 4 | Quadratic | 47.816% · 0.6530 (5.33×) | 49.033% · 0.6542 (5.34×) | 3.151% · 0.8138 (6.64×) |
| 4 | Two-piece | 48.235% · 0.5511 (4.50×) | 49.390% · 0.5540 (4.52×) | 2.375% · 0.9212 (7.52×) |
| 4 | Network | 48.239% · 0.6069 (4.95×) | 49.422% · 0.6099 (4.98×) | 2.339% · 1.0354 (8.45×) |
| 4 | Per-layout | 48.261% · 0.5966 (4.87×) | 49.437% · 0.5996 (4.89×) | 2.301% · 1.0214 (8.34×) |
| 32 | Uniform | 47.608% · 0.2695 (2.20×) | 48.573% · 0.2708 (2.21×) | 3.819% · 0.1957 (1.60×) |
| 32 | Quadratic | 48.261% · 0.1569 (1.28×) | 49.026% · 0.1576 (1.29×) | 2.713% · 0.1762 (1.44×) |
| 32 | Two-piece | 48.359% · 0.1501 (1.23×) | 49.078% · 0.1507 (1.23×) | 2.563% · 0.1844 (1.51×) |
| 32 | Network | 48.405% · 0.1498 (1.22×) | 49.110% · 0.1504 (1.23×) | 2.486% · 0.1940 (1.58×) |
| 32 | Per-layout | 48.404% · 0.1499 (1.22×) | 49.110% · 0.1505 (1.23×) | 2.486% · 0.1944 (1.59×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,631 | 1.2746 (10.40×) | 4,707 | 1.2581 (10.27×) | 662 | 1.3812 (11.27×) |
| 4 | Quadratic | 4,798 | 0.6591 (5.38×) | 4,877 | 0.6415 (5.24×) | 325 | 0.8473 (6.92×) |
| 4 | Two-piece | 4,846 | 0.5582 (4.56×) | 4,916 | 0.5452 (4.45×) | 238 | 0.9575 (7.82×) |
| 4 | Network | 4,850 | 0.6160 (5.03×) | 4,917 | 0.5990 (4.89×) | 233 | 1.0901 (8.90×) |
| 4 | Per-layout | 4,853 | 0.6038 (4.93×) | 4,916 | 0.5884 (4.80×) | 231 | 1.0835 (8.85×) |
| 32 | Uniform | 4,770 | 0.2724 (2.22×) | 4,835 | 0.2726 (2.23×) | 395 | 0.2015 (1.64×) |
| 32 | Quadratic | 4,814 | 0.1577 (1.29×) | 4,919 | 0.1574 (1.28×) | 267 | 0.1854 (1.51×) |
| 32 | Two-piece | 4,822 | 0.1511 (1.23×) | 4,931 | 0.1509 (1.23×) | 247 | 0.1928 (1.57×) |
| 32 | Network | 4,823 | 0.1505 (1.23×) | 4,936 | 0.1507 (1.23×) | 241 | 0.2023 (1.65×) |
| 32 | Per-layout | 4,823 | 0.1505 (1.23×) | 4,936 | 0.1508 (1.23×) | 241 | 0.2024 (1.65×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.6_w0.02.npz)

<a name="separation-06-and-weight-005"></a>

### Separation 0.6 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.05](../figures/posterior_blobs/s0.6_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.05](../figures/posterior_blobs/s0.6_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.05](../figures/posterior_blobs/s0.6_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.044% · 1.2639 (10.32×) | 45.742% · 1.2840 (10.48×) | 6.214% · 1.3090 (10.69×) |
| 4 | Quadratic | 48.662% · 0.6532 (5.33×) | 46.844% · 0.6555 (5.35×) | 4.493% · 0.7513 (6.13×) |
| 4 | Two-piece | 48.652% · 0.5564 (4.54×) | 46.998% · 0.5536 (4.52×) | 4.349% · 0.8182 (6.68×) |
| 4 | Network | 48.744% · 0.6261 (5.11×) | 47.078% · 0.6227 (5.08×) | 4.178% · 0.9447 (7.71×) |
| 4 | Per-layout | 48.735% · 0.6221 (5.08×) | 47.071% · 0.6186 (5.05×) | 4.194% · 0.9388 (7.66×) |
| 32 | Uniform | 47.528% · 0.2687 (2.19×) | 46.295% · 0.2676 (2.18×) | 6.177% · 0.2342 (1.91×) |
| 32 | Quadratic | 47.549% · 0.1564 (1.28×) | 46.741% · 0.1550 (1.27×) | 5.710% · 0.1631 (1.33×) |
| 32 | Two-piece | 47.580% · 0.1497 (1.22×) | 46.810% · 0.1482 (1.21×) | 5.610% · 0.1637 (1.34×) |
| 32 | Network | 47.607% · 0.1500 (1.22×) | 46.843% · 0.1484 (1.21×) | 5.549% · 0.1695 (1.38×) |
| 32 | Per-layout | 47.605% · 0.1495 (1.22×) | 46.843% · 0.1480 (1.21×) | 5.552% · 0.1685 (1.38×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,853 | 1.2659 (10.33×) | 4,557 | 1.2839 (10.48×) | 590 | 1.3082 (10.68×) |
| 4 | Quadratic | 4,930 | 0.6627 (5.41×) | 4,648 | 0.6435 (5.25×) | 422 | 0.7584 (6.19×) |
| 4 | Two-piece | 4,907 | 0.5582 (4.56×) | 4,675 | 0.5388 (4.40×) | 418 | 0.8304 (6.78×) |
| 4 | Network | 4,911 | 0.6290 (5.13×) | 4,684 | 0.6054 (4.94×) | 405 | 0.9600 (7.84×) |
| 4 | Per-layout | 4,913 | 0.6240 (5.09×) | 4,680 | 0.6009 (4.91×) | 407 | 0.9542 (7.79×) |
| 32 | Uniform | 4,783 | 0.2705 (2.21×) | 4,634 | 0.2675 (2.18×) | 583 | 0.2451 (2.00×) |
| 32 | Quadratic | 4,751 | 0.1572 (1.28×) | 4,711 | 0.1566 (1.28×) | 538 | 0.1692 (1.38×) |
| 32 | Two-piece | 4,757 | 0.1505 (1.23×) | 4,716 | 0.1492 (1.22×) | 527 | 0.1680 (1.37×) |
| 32 | Network | 4,757 | 0.1506 (1.23×) | 4,721 | 0.1497 (1.22×) | 522 | 0.1741 (1.42×) |
| 32 | Per-layout | 4,757 | 0.1503 (1.23×) | 4,722 | 0.1493 (1.22×) | 521 | 0.1730 (1.41×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.6_w0.05.npz)

<a name="separation-06-and-weight-01"></a>

### Separation 0.6 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.1](../figures/posterior_blobs/s0.6_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.1](../figures/posterior_blobs/s0.6_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.1](../figures/posterior_blobs/s0.6_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 46.461% · 1.2876 (10.51×) | 43.751% · 1.2550 (10.24×) | 9.789% · 1.1348 (9.26×) |
| 4 | Quadratic | 46.783% · 0.6570 (5.36×) | 44.905% · 0.6388 (5.21×) | 8.313% · 0.6918 (5.65×) |
| 4 | Two-piece | 46.834% · 0.5586 (4.56×) | 45.202% · 0.5418 (4.42×) | 7.964% · 0.7352 (6.00×) |
| 4 | Network | 47.092% · 0.6519 (5.32×) | 45.344% · 0.6318 (5.16×) | 7.564% · 0.8840 (7.22×) |
| 4 | Per-layout | 47.088% · 0.6324 (5.16×) | 45.366% · 0.6129 (5.00×) | 7.545% · 0.8591 (7.01×) |
| 32 | Uniform | 45.669% · 0.2696 (2.20×) | 44.495% · 0.2627 (2.14×) | 9.836% · 0.2382 (1.94×) |
| 32 | Quadratic | 45.584% · 0.1569 (1.28×) | 44.801% · 0.1532 (1.25×) | 9.615% · 0.1599 (1.31×) |
| 32 | Two-piece | 45.604% · 0.1501 (1.23×) | 44.859% · 0.1466 (1.20×) | 9.537% · 0.1584 (1.29×) |
| 32 | Network | 45.631% · 0.1514 (1.24×) | 44.894% · 0.1478 (1.21×) | 9.475% · 0.1644 (1.34×) |
| 32 | Per-layout | 45.633% · 0.1514 (1.24×) | 44.896% · 0.1478 (1.21×) | 9.471% · 0.1644 (1.34×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,625 | 1.2656 (10.33×) | 4,421 | 1.2701 (10.37×) | 954 | 1.1208 (9.15×) |
| 4 | Quadratic | 4,696 | 0.6492 (5.30×) | 4,503 | 0.6373 (5.20×) | 801 | 0.7062 (5.76×) |
| 4 | Two-piece | 4,705 | 0.5516 (4.50×) | 4,553 | 0.5431 (4.43×) | 742 | 0.7275 (5.94×) |
| 4 | Network | 4,725 | 0.6415 (5.24×) | 4,568 | 0.6347 (5.18×) | 707 | 0.8686 (7.09×) |
| 4 | Per-layout | 4,727 | 0.6224 (5.08×) | 4,569 | 0.6139 (5.01×) | 704 | 0.8460 (6.91×) |
| 32 | Uniform | 4,592 | 0.2709 (2.21×) | 4,437 | 0.2660 (2.17×) | 971 | 0.2366 (1.93×) |
| 32 | Quadratic | 4,571 | 0.1560 (1.27×) | 4,486 | 0.1535 (1.25×) | 943 | 0.1587 (1.30×) |
| 32 | Two-piece | 4,571 | 0.1492 (1.22×) | 4,493 | 0.1482 (1.21×) | 936 | 0.1568 (1.28×) |
| 32 | Network | 4,575 | 0.1508 (1.23×) | 4,492 | 0.1489 (1.22×) | 933 | 0.1627 (1.33×) |
| 32 | Per-layout | 4,575 | 0.1507 (1.23×) | 4,492 | 0.1489 (1.22×) | 933 | 0.1627 (1.33×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.6_w0.1.npz)

<a name="separation-06-and-weight-02"></a>

### Separation 0.6 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.2](../figures/posterior_blobs/s0.6_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.2](../figures/posterior_blobs/s0.6_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.2](../figures/posterior_blobs/s0.6_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.512% · 1.1850 (9.67×) | 41.905% · 1.2633 (10.31×) | 18.583% · 1.4688 (11.99×) |
| 4 | Quadratic | 40.037% · 0.6246 (5.10×) | 42.019% · 0.6588 (5.38×) | 17.944% · 0.7464 (6.09×) |
| 4 | Two-piece | 40.349% · 0.5373 (4.39×) | 42.292% · 0.5660 (4.62×) | 17.359% · 0.7022 (5.73×) |
| 4 | Network | 40.715% · 0.6691 (5.46×) | 42.759% · 0.7033 (5.74×) | 16.527% · 0.8929 (7.29×) |
| 4 | Per-layout | 40.759% · 0.7710 (6.29×) | 42.880% · 0.8096 (6.61×) | 16.360% · 1.0212 (8.34×) |
| 32 | Uniform | 39.461% · 0.2592 (2.12×) | 41.096% · 0.2731 (2.23×) | 19.443% · 0.2642 (2.16×) |
| 32 | Quadratic | 39.668% · 0.1522 (1.24×) | 40.991% · 0.1604 (1.31×) | 19.341% · 0.1602 (1.31×) |
| 32 | Two-piece | 39.741% · 0.1459 (1.19×) | 41.017% · 0.1538 (1.26×) | 19.242% · 0.1559 (1.27×) |
| 32 | Network | 39.809% · 0.1492 (1.22×) | 41.079% · 0.1574 (1.28×) | 19.113% · 0.1630 (1.33×) |
| 32 | Per-layout | 40.003% · 0.2181 (1.78×) | 41.442% · 0.2306 (1.88×) | 18.554% · 0.2783 (2.27×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,981 | 1.2122 (9.90×) | 4,205 | 1.2481 (10.19×) | 1,814 | 1.4539 (11.87×) |
| 4 | Quadratic | 4,026 | 0.6389 (5.22×) | 4,235 | 0.6547 (5.34×) | 1,739 | 0.7296 (5.96×) |
| 4 | Two-piece | 4,039 | 0.5479 (4.47×) | 4,280 | 0.5600 (4.57×) | 1,681 | 0.6986 (5.70×) |
| 4 | Network | 4,063 | 0.6812 (5.56×) | 4,336 | 0.6987 (5.70×) | 1,601 | 0.8820 (7.20×) |
| 4 | Per-layout | 4,065 | 0.7858 (6.41×) | 4,355 | 0.8001 (6.53×) | 1,580 | 1.0089 (8.24×) |
| 32 | Uniform | 3,935 | 0.2610 (2.13×) | 4,160 | 0.2785 (2.27×) | 1,905 | 0.2579 (2.11×) |
| 32 | Quadratic | 3,989 | 0.1550 (1.27×) | 4,102 | 0.1619 (1.32×) | 1,909 | 0.1605 (1.31×) |
| 32 | Two-piece | 3,996 | 0.1477 (1.21×) | 4,096 | 0.1536 (1.25×) | 1,908 | 0.1572 (1.28×) |
| 32 | Network | 4,001 | 0.1508 (1.23×) | 4,100 | 0.1570 (1.28×) | 1,899 | 0.1635 (1.33×) |
| 32 | Per-layout | 4,030 | 0.2215 (1.81×) | 4,144 | 0.2320 (1.89×) | 1,826 | 0.2690 (2.20×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.6_w0.2.npz)

<a name="separation-08-and-weight-0005"></a>

### Separation 0.8 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.005](../figures/posterior_blobs/s0.8_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.005](../figures/posterior_blobs/s0.8_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.005](../figures/posterior_blobs/s0.8_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 50.227% · 1.3207 (10.78×) | 48.274% · 1.2430 (10.15×) | 1.499% · 0.2138 (1.75×) |
| 4 | Quadratic | 50.646% · 0.6708 (5.48×) | 49.318% · 0.6364 (5.20×) | 0.036% · 0.8275 (6.76×) |
| 4 | Two-piece | 50.231% · 0.5424 (4.43×) | 49.112% · 0.5158 (4.21×) | 0.657% · 1.1404 (9.31×) |
| 4 | Network | 50.125% · 0.5722 (4.67×) | 48.995% · 0.5442 (4.44×) | 0.880% · 1.2616 (10.30×) |
| 4 | Per-layout | 50.140% · 0.5659 (4.62×) | 49.017% · 0.5383 (4.39×) | 0.843% · 1.2489 (10.19×) |
| 32 | Uniform | 50.122% · 0.2873 (2.35×) | 49.187% · 0.2751 (2.25×) | 0.690% · 0.0788 (0.64×) |
| 32 | Quadratic | 50.263% · 0.1636 (1.34×) | 49.306% · 0.1564 (1.28×) | 0.432% · 0.1634 (1.33×) |
| 32 | Two-piece | 50.265% · 0.1544 (1.26×) | 49.297% · 0.1476 (1.21×) | 0.438% · 0.1752 (1.43×) |
| 32 | Network | 50.264% · 0.1528 (1.25×) | 49.295% · 0.1461 (1.19×) | 0.441% · 0.1845 (1.51×) |
| 32 | Per-layout | 50.267% · 0.1526 (1.25×) | 49.297% · 0.1460 (1.19×) | 0.435% · 0.1837 (1.50×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 5,010 | 1.3175 (10.76×) | 4,834 | 1.2689 (10.36×) | 156 | 0.1838 (1.50×) |
| 4 | Quadratic | 5,098 | 0.6742 (5.50×) | 4,901 | 0.6501 (5.31×) | 1 | Undefined (n < 2) |
| 4 | Two-piece | 5,007 | 0.5431 (4.43×) | 4,927 | 0.5220 (4.26×) | 66 | 1.1159 (9.11×) |
| 4 | Network | 4,995 | 0.5704 (4.66×) | 4,917 | 0.5474 (4.47×) | 88 | 1.2746 (10.40×) |
| 4 | Per-layout | 5,000 | 0.5651 (4.61×) | 4,915 | 0.5399 (4.41×) | 85 | 1.2597 (10.28×) |
| 32 | Uniform | 4,999 | 0.2849 (2.33×) | 4,936 | 0.2762 (2.25×) | 65 | 0.0750 (0.61×) |
| 32 | Quadratic | 5,016 | 0.1641 (1.34×) | 4,944 | 0.1577 (1.29×) | 40 | 0.1617 (1.32×) |
| 32 | Two-piece | 5,016 | 0.1546 (1.26×) | 4,942 | 0.1485 (1.21×) | 42 | 0.1631 (1.33×) |
| 32 | Network | 5,018 | 0.1530 (1.25×) | 4,941 | 0.1469 (1.20×) | 41 | 0.1739 (1.42×) |
| 32 | Per-layout | 5,018 | 0.1529 (1.25×) | 4,941 | 0.1467 (1.20×) | 41 | 0.1737 (1.42×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.8_w0.005.npz)

<a name="separation-08-and-weight-002"></a>

### Separation 0.8 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.02](../figures/posterior_blobs/s0.8_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.02](../figures/posterior_blobs/s0.8_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.02](../figures/posterior_blobs/s0.8_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 46.810% · 1.2057 (9.84×) | 49.561% · 1.2429 (10.15×) | 3.629% · 1.5731 (12.84×) |
| 4 | Quadratic | 47.904% · 0.6225 (5.08×) | 50.175% · 0.6411 (5.23×) | 1.920% · 0.9739 (7.95×) |
| 4 | Two-piece | 47.196% · 0.4999 (4.08×) | 49.406% · 0.5184 (4.23×) | 3.397% · 1.0160 (8.29×) |
| 4 | Network | 47.065% · 0.5166 (4.22×) | 49.293% · 0.5364 (4.38×) | 3.642% · 1.1008 (8.99×) |
| 4 | Per-layout | 47.105% · 0.5125 (4.18×) | 49.324% · 0.5320 (4.34×) | 3.571% · 1.0921 (8.91×) |
| 32 | Uniform | 47.901% · 0.2685 (2.19×) | 49.833% · 0.2765 (2.26×) | 2.266% · 0.2404 (1.96×) |
| 32 | Quadratic | 48.035% · 0.1522 (1.24×) | 49.730% · 0.1568 (1.28×) | 2.235% · 0.1806 (1.47×) |
| 32 | Two-piece | 48.047% · 0.1436 (1.17×) | 49.707% · 0.1479 (1.21×) | 2.246% · 0.1827 (1.49×) |
| 32 | Network | 48.060% · 0.1416 (1.16×) | 49.707% · 0.1459 (1.19×) | 2.232% · 0.1847 (1.51×) |
| 32 | Per-layout | 48.057% · 0.1418 (1.16×) | 49.704% · 0.1460 (1.19×) | 2.238% · 0.1856 (1.51×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,645 | 1.1923 (9.73×) | 4,998 | 1.2633 (10.31×) | 357 | 1.5172 (12.39×) |
| 4 | Quadratic | 4,777 | 0.6243 (5.10×) | 5,034 | 0.6441 (5.26×) | 189 | 0.8395 (6.85×) |
| 4 | Two-piece | 4,687 | 0.4928 (4.02×) | 4,984 | 0.5200 (4.25×) | 329 | 0.9910 (8.09×) |
| 4 | Network | 4,672 | 0.5079 (4.15×) | 4,970 | 0.5350 (4.37×) | 358 | 1.0929 (8.92×) |
| 4 | Per-layout | 4,679 | 0.5038 (4.11×) | 4,968 | 0.5280 (4.31×) | 353 | 1.0910 (8.91×) |
| 32 | Uniform | 4,767 | 0.2684 (2.19×) | 5,001 | 0.2753 (2.25×) | 232 | 0.2383 (1.95×) |
| 32 | Quadratic | 4,796 | 0.1527 (1.25×) | 4,966 | 0.1560 (1.27×) | 238 | 0.1741 (1.42×) |
| 32 | Two-piece | 4,799 | 0.1442 (1.18×) | 4,961 | 0.1471 (1.20×) | 240 | 0.1727 (1.41×) |
| 32 | Network | 4,791 | 0.1412 (1.15×) | 4,971 | 0.1457 (1.19×) | 238 | 0.1758 (1.43×) |
| 32 | Per-layout | 4,792 | 0.1414 (1.15×) | 4,970 | 0.1457 (1.19×) | 238 | 0.1761 (1.44×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.8_w0.02.npz)

<a name="separation-08-and-weight-005"></a>

### Separation 0.8 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.05](../figures/posterior_blobs/s0.8_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.05](../figures/posterior_blobs/s0.8_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.05](../figures/posterior_blobs/s0.8_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.240% · 1.2437 (10.15×) | 46.063% · 1.2698 (10.37×) | 9.697% · 1.3607 (11.11×) |
| 4 | Quadratic | 45.759% · 0.6390 (5.22×) | 47.136% · 0.6504 (5.31×) | 7.105% · 0.8186 (6.68×) |
| 4 | Two-piece | 45.203% · 0.5185 (4.23×) | 46.335% · 0.5285 (4.31×) | 8.462% · 0.8449 (6.90×) |
| 4 | Network | 45.147% · 0.5392 (4.40×) | 46.261% · 0.5498 (4.49×) | 8.592% · 0.9232 (7.54×) |
| 4 | Per-layout | 45.149% · 0.5376 (4.39×) | 46.262% · 0.5482 (4.47×) | 8.589% · 0.9198 (7.51×) |
| 32 | Uniform | 46.243% · 0.2753 (2.25×) | 47.165% · 0.2786 (2.27×) | 6.592% · 0.2553 (2.08×) |
| 32 | Quadratic | 46.485% · 0.1558 (1.27×) | 47.102% · 0.1571 (1.28×) | 6.413% · 0.1734 (1.42×) |
| 32 | Two-piece | 46.500% · 0.1470 (1.20×) | 47.095% · 0.1482 (1.21×) | 6.406% · 0.1711 (1.40×) |
| 32 | Network | 46.520% · 0.1450 (1.18×) | 47.109% · 0.1463 (1.19×) | 6.371% · 0.1715 (1.40×) |
| 32 | Per-layout | 46.518% · 0.1450 (1.18×) | 47.108% · 0.1462 (1.19×) | 6.374% · 0.1715 (1.40×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,500 | 1.2210 (9.97×) | 4,494 | 1.2545 (10.24×) | 1,006 | 1.3355 (10.90×) |
| 4 | Quadratic | 4,612 | 0.6282 (5.13×) | 4,655 | 0.6553 (5.35×) | 733 | 0.8033 (6.56×) |
| 4 | Two-piece | 4,526 | 0.5051 (4.12×) | 4,577 | 0.5260 (4.29×) | 897 | 0.8308 (6.78×) |
| 4 | Network | 4,525 | 0.5242 (4.28×) | 4,562 | 0.5425 (4.43×) | 913 | 0.9113 (7.44×) |
| 4 | Per-layout | 4,523 | 0.5218 (4.26×) | 4,565 | 0.5425 (4.43×) | 912 | 0.9084 (7.42×) |
| 32 | Uniform | 4,630 | 0.2728 (2.23×) | 4,682 | 0.2786 (2.27×) | 688 | 0.2564 (2.09×) |
| 32 | Quadratic | 4,648 | 0.1561 (1.27×) | 4,702 | 0.1563 (1.28×) | 650 | 0.1829 (1.49×) |
| 32 | Two-piece | 4,650 | 0.1476 (1.21×) | 4,693 | 0.1470 (1.20×) | 657 | 0.1808 (1.48×) |
| 32 | Network | 4,658 | 0.1462 (1.19×) | 4,691 | 0.1449 (1.18×) | 651 | 0.1809 (1.48×) |
| 32 | Per-layout | 4,658 | 0.1461 (1.19×) | 4,690 | 0.1448 (1.18×) | 652 | 0.1806 (1.47×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.8_w0.05.npz)

<a name="separation-08-and-weight-01"></a>

### Separation 0.8 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.1](../figures/posterior_blobs/s0.8_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.1](../figures/posterior_blobs/s0.8_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.1](../figures/posterior_blobs/s0.8_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 42.433% · 1.2859 (10.50×) | 43.462% · 1.2070 (9.85×) | 14.106% · 1.3131 (10.72×) |
| 4 | Quadratic | 43.662% · 0.6554 (5.35×) | 44.445% · 0.6214 (5.07×) | 11.893% · 0.7675 (6.26×) |
| 4 | Two-piece | 43.185% · 0.5360 (4.38×) | 43.818% · 0.5081 (4.15×) | 12.997% · 0.7593 (6.20×) |
| 4 | Network | 43.173% · 0.5683 (4.64×) | 43.800% · 0.5390 (4.40×) | 13.027% · 0.8466 (6.91×) |
| 4 | Per-layout | 43.155% · 0.5696 (4.65×) | 43.780% · 0.5401 (4.41×) | 13.065% · 0.8483 (6.92×) |
| 32 | Uniform | 44.024% · 0.2797 (2.28×) | 44.651% · 0.2667 (2.18×) | 11.325% · 0.2813 (2.30×) |
| 32 | Quadratic | 44.041% · 0.1585 (1.29×) | 44.784% · 0.1517 (1.24×) | 11.175% · 0.1770 (1.44×) |
| 32 | Two-piece | 44.024% · 0.1495 (1.22×) | 44.820% · 0.1433 (1.17×) | 11.156% · 0.1712 (1.40×) |
| 32 | Network | 44.033% · 0.1478 (1.21×) | 44.847% · 0.1418 (1.16×) | 11.120% · 0.1711 (1.40×) |
| 32 | Per-layout | 44.031% · 0.1477 (1.21×) | 44.845% · 0.1417 (1.16×) | 11.124% · 0.1709 (1.40×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,198 | 1.2737 (10.40×) | 4,398 | 1.1887 (9.70×) | 1,404 | 1.3419 (10.95×) |
| 4 | Quadratic | 4,372 | 0.6516 (5.32×) | 4,456 | 0.6207 (5.07×) | 1,172 | 0.7727 (6.31×) |
| 4 | Two-piece | 4,327 | 0.5245 (4.28×) | 4,386 | 0.4960 (4.05×) | 1,287 | 0.7665 (6.26×) |
| 4 | Network | 4,323 | 0.5546 (4.53×) | 4,391 | 0.5280 (4.31×) | 1,286 | 0.8494 (6.93×) |
| 4 | Per-layout | 4,321 | 0.5555 (4.53×) | 4,391 | 0.5280 (4.31×) | 1,288 | 0.8513 (6.95×) |
| 32 | Uniform | 4,392 | 0.2751 (2.25×) | 4,514 | 0.2650 (2.16×) | 1,094 | 0.2934 (2.40×) |
| 32 | Quadratic | 4,398 | 0.1580 (1.29×) | 4,491 | 0.1511 (1.23×) | 1,111 | 0.1792 (1.46×) |
| 32 | Two-piece | 4,395 | 0.1486 (1.21×) | 4,489 | 0.1431 (1.17×) | 1,116 | 0.1743 (1.42×) |
| 32 | Network | 4,395 | 0.1464 (1.20×) | 4,494 | 0.1416 (1.16×) | 1,111 | 0.1729 (1.41×) |
| 32 | Per-layout | 4,395 | 0.1463 (1.19×) | 4,494 | 0.1415 (1.16×) | 1,111 | 0.1728 (1.41×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.8_w0.1.npz)

<a name="separation-08-and-weight-02"></a>

### Separation 0.8 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.2](../figures/posterior_blobs/s0.8_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.2](../figures/posterior_blobs/s0.8_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.2](../figures/posterior_blobs/s0.8_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.605% · 1.2846 (10.49×) | 38.530% · 1.2914 (10.54×) | 21.866% · 1.1629 (9.49×) |
| 4 | Quadratic | 40.233% · 0.6592 (5.38×) | 39.301% · 0.6572 (5.36×) | 20.466% · 0.6623 (5.41×) |
| 4 | Two-piece | 40.180% · 0.5454 (4.45×) | 39.180% · 0.5401 (4.41×) | 20.640% · 0.6390 (5.22×) |
| 4 | Network | 40.365% · 0.6035 (4.93×) | 39.331% · 0.5971 (4.87×) | 20.304% · 0.7483 (6.11×) |
| 4 | Per-layout | 40.368% · 0.6658 (5.43×) | 39.308% · 0.6587 (5.38×) | 20.325% · 0.8414 (6.87×) |
| 32 | Uniform | 40.089% · 0.2784 (2.27×) | 39.167% · 0.2759 (2.25×) | 20.744% · 0.2525 (2.06×) |
| 32 | Quadratic | 40.171% · 0.1586 (1.29×) | 39.258% · 0.1558 (1.27×) | 20.571% · 0.1492 (1.22×) |
| 32 | Two-piece | 40.211% · 0.1501 (1.23×) | 39.306% · 0.1472 (1.20×) | 20.483% · 0.1421 (1.16×) |
| 32 | Network | 40.249% · 0.1493 (1.22×) | 39.346% · 0.1465 (1.20×) | 20.405% · 0.1419 (1.16×) |
| 32 | Per-layout | 40.278% · 0.1767 (1.44×) | 39.374% · 0.1733 (1.41×) | 20.348% · 0.1743 (1.42×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,977 | 1.2804 (10.45×) | 3,845 | 1.2884 (10.52×) | 2,178 | 1.1607 (9.47×) |
| 4 | Quadratic | 4,003 | 0.6591 (5.38×) | 3,960 | 0.6614 (5.40×) | 2,037 | 0.6363 (5.19×) |
| 4 | Two-piece | 4,014 | 0.5446 (4.45×) | 3,941 | 0.5389 (4.40×) | 2,045 | 0.6192 (5.05×) |
| 4 | Network | 4,027 | 0.5973 (4.88×) | 3,958 | 0.5867 (4.79×) | 2,015 | 0.7445 (6.08×) |
| 4 | Per-layout | 4,019 | 0.6590 (5.38×) | 3,962 | 0.6472 (5.28×) | 2,019 | 0.8504 (6.94×) |
| 32 | Uniform | 4,020 | 0.2788 (2.28×) | 3,901 | 0.2742 (2.24×) | 2,079 | 0.2479 (2.02×) |
| 32 | Quadratic | 4,012 | 0.1567 (1.28×) | 3,919 | 0.1550 (1.27×) | 2,069 | 0.1478 (1.21×) |
| 32 | Two-piece | 4,016 | 0.1485 (1.21×) | 3,936 | 0.1476 (1.20×) | 2,048 | 0.1400 (1.14×) |
| 32 | Network | 4,024 | 0.1486 (1.21×) | 3,938 | 0.1470 (1.20×) | 2,038 | 0.1402 (1.14×) |
| 32 | Per-layout | 4,020 | 0.1726 (1.41×) | 3,940 | 0.1710 (1.40×) | 2,040 | 0.1676 (1.37×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s0.8_w0.2.npz)

<a name="separation-10-and-weight-0005"></a>

### Separation 1.0 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.005](../figures/posterior_blobs/s1.0_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.005](../figures/posterior_blobs/s1.0_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.005](../figures/posterior_blobs/s1.0_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.205% · 1.2916 (10.54×) | 48.320% · 1.2550 (10.24×) | 3.475% · 1.1015 (8.99×) |
| 4 | Quadratic | 49.494% · 0.6563 (5.36×) | 49.395% · 0.6399 (5.22×) | 1.111% · 0.9598 (7.83×) |
| 4 | Two-piece | 48.816% · 0.5076 (4.14×) | 48.623% · 0.4916 (4.01×) | 2.561% · 1.0156 (8.29×) |
| 4 | Network | 48.690% · 0.5137 (4.19×) | 48.497% · 0.4975 (4.06×) | 2.813% · 1.1077 (9.04×) |
| 4 | Per-layout | 48.698% · 0.5123 (4.18×) | 48.506% · 0.4961 (4.05×) | 2.796% · 1.1023 (9.00×) |
| 32 | Uniform | 49.621% · 0.2932 (2.39×) | 49.514% · 0.2860 (2.33×) | 0.865% · 0.2139 (1.75×) |
| 32 | Quadratic | 49.600% · 0.1619 (1.32×) | 49.483% · 0.1570 (1.28×) | 0.917% · 0.1814 (1.48×) |
| 32 | Two-piece | 49.607% · 0.1516 (1.24×) | 49.496% · 0.1471 (1.20×) | 0.897% · 0.1839 (1.50×) |
| 32 | Network | 49.613% · 0.1491 (1.22×) | 49.505% · 0.1447 (1.18×) | 0.882% · 0.1862 (1.52×) |
| 32 | Per-layout | 49.615% · 0.1490 (1.22×) | 49.507% · 0.1446 (1.18×) | 0.877% · 0.1866 (1.52×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,825 | 1.3018 (10.63×) | 4,848 | 1.2521 (10.22×) | 327 | 1.0986 (8.97×) |
| 4 | Quadratic | 4,973 | 0.6577 (5.37×) | 4,913 | 0.6308 (5.15×) | 114 | 0.9772 (7.98×) |
| 4 | Two-piece | 4,895 | 0.5072 (4.14×) | 4,857 | 0.4833 (3.95×) | 248 | 1.0493 (8.57×) |
| 4 | Network | 4,878 | 0.5099 (4.16×) | 4,847 | 0.4864 (3.97×) | 275 | 1.1619 (9.48×) |
| 4 | Per-layout | 4,879 | 0.5086 (4.15×) | 4,846 | 0.4837 (3.95×) | 275 | 1.1588 (9.46×) |
| 32 | Uniform | 4,963 | 0.2902 (2.37×) | 4,952 | 0.2831 (2.31×) | 85 | 0.2620 (2.14×) |
| 32 | Quadratic | 4,978 | 0.1627 (1.33×) | 4,949 | 0.1575 (1.29×) | 73 | 0.1867 (1.52×) |
| 32 | Two-piece | 4,968 | 0.1517 (1.24×) | 4,954 | 0.1477 (1.21×) | 78 | 0.1819 (1.48×) |
| 32 | Network | 4,967 | 0.1492 (1.22×) | 4,954 | 0.1449 (1.18×) | 79 | 0.1848 (1.51×) |
| 32 | Per-layout | 4,967 | 0.1491 (1.22×) | 4,955 | 0.1451 (1.18×) | 78 | 0.1814 (1.48×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.0_w0.005.npz)

<a name="separation-10-and-weight-002"></a>

### Separation 1.0 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.02](../figures/posterior_blobs/s1.0_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.02](../figures/posterior_blobs/s1.0_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.02](../figures/posterior_blobs/s1.0_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.852% · 1.2669 (10.34×) | 46.584% · 1.2826 (10.47×) | 5.564% · 1.0921 (8.92×) |
| 4 | Quadratic | 48.953% · 0.6467 (5.28×) | 47.793% · 0.6484 (5.29×) | 3.254% · 0.8226 (6.71×) |
| 4 | Two-piece | 47.756% · 0.5008 (4.09×) | 46.691% · 0.5000 (4.08×) | 5.553% · 0.8547 (6.98×) |
| 4 | Network | 47.753% · 0.4969 (4.06×) | 46.689% · 0.4956 (4.05×) | 5.558% · 0.8981 (7.33×) |
| 4 | Per-layout | 47.716% · 0.4989 (4.07×) | 46.650% · 0.4977 (4.06×) | 5.634% · 0.9047 (7.39×) |
| 32 | Uniform | 49.320% · 0.2902 (2.37×) | 48.276% · 0.2895 (2.36×) | 2.404% · 0.2564 (2.09×) |
| 32 | Quadratic | 49.130% · 0.1592 (1.30×) | 48.176% · 0.1590 (1.30×) | 2.693% · 0.1672 (1.36×) |
| 32 | Two-piece | 49.118% · 0.1490 (1.22×) | 48.168% · 0.1489 (1.22×) | 2.714% · 0.1641 (1.34×) |
| 32 | Network | 49.137% · 0.1461 (1.19×) | 48.189% · 0.1460 (1.19×) | 2.674% · 0.1628 (1.33×) |
| 32 | Per-layout | 49.132% · 0.1462 (1.19×) | 48.184% · 0.1462 (1.19×) | 2.684% · 0.1632 (1.33×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,801 | 1.2780 (10.43×) | 4,670 | 1.2926 (10.55×) | 529 | 1.0395 (8.49×) |
| 4 | Quadratic | 4,872 | 0.6417 (5.24×) | 4,828 | 0.6464 (5.28×) | 300 | 0.7972 (6.51×) |
| 4 | Two-piece | 4,770 | 0.4930 (4.02×) | 4,703 | 0.4972 (4.06×) | 527 | 0.8534 (6.97×) |
| 4 | Network | 4,776 | 0.4864 (3.97×) | 4,691 | 0.4881 (3.98×) | 533 | 0.8942 (7.30×) |
| 4 | Per-layout | 4,776 | 0.4883 (3.99×) | 4,683 | 0.4875 (3.98×) | 541 | 0.9225 (7.53×) |
| 32 | Uniform | 4,912 | 0.2890 (2.36×) | 4,868 | 0.2898 (2.37×) | 220 | 0.2527 (2.06×) |
| 32 | Quadratic | 4,916 | 0.1590 (1.30×) | 4,825 | 0.1595 (1.30×) | 259 | 0.1702 (1.39×) |
| 32 | Two-piece | 4,919 | 0.1489 (1.22×) | 4,819 | 0.1491 (1.22×) | 262 | 0.1619 (1.32×) |
| 32 | Network | 4,920 | 0.1461 (1.19×) | 4,824 | 0.1465 (1.20×) | 256 | 0.1580 (1.29×) |
| 32 | Per-layout | 4,920 | 0.1462 (1.19×) | 4,824 | 0.1467 (1.20×) | 256 | 0.1580 (1.29×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.0_w0.02.npz)

<a name="separation-10-and-weight-005"></a>

### Separation 1.0 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.05](../figures/posterior_blobs/s1.0_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.05](../figures/posterior_blobs/s1.0_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.05](../figures/posterior_blobs/s1.0_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.251% · 1.3032 (10.64×) | 47.332% · 1.3153 (10.74×) | 5.416% · 0.7248 (5.92×) |
| 4 | Quadratic | 47.501% · 0.6632 (5.41×) | 47.355% · 0.6668 (5.44×) | 5.144% · 0.6170 (5.04×) |
| 4 | Two-piece | 46.257% · 0.5208 (4.25×) | 46.004% · 0.5192 (4.24×) | 7.740% · 0.6446 (5.26×) |
| 4 | Network | 46.314% · 0.5162 (4.21×) | 46.051% · 0.5143 (4.20×) | 7.634% · 0.6739 (5.50×) |
| 4 | Per-layout | 46.282% · 0.5167 (4.22×) | 46.021% · 0.5148 (4.20×) | 7.697% · 0.6746 (5.51×) |
| 32 | Uniform | 47.675% · 0.2942 (2.40×) | 47.444% · 0.2950 (2.41×) | 4.880% · 0.2251 (1.84×) |
| 32 | Quadratic | 47.404% · 0.1622 (1.32×) | 47.113% · 0.1616 (1.32×) | 5.483% · 0.1416 (1.16×) |
| 32 | Two-piece | 47.369% · 0.1517 (1.24×) | 47.088% · 0.1511 (1.23×) | 5.543% · 0.1353 (1.10×) |
| 32 | Network | 47.395% · 0.1488 (1.21×) | 47.114% · 0.1482 (1.21×) | 5.491% · 0.1336 (1.09×) |
| 32 | Per-layout | 47.391% · 0.1488 (1.21×) | 47.110% · 0.1482 (1.21×) | 5.499% · 0.1334 (1.09×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,723 | 1.3153 (10.74×) | 4,729 | 1.3176 (10.76×) | 548 | 0.6978 (5.70×) |
| 4 | Quadratic | 4,741 | 0.6705 (5.47×) | 4,755 | 0.6729 (5.49×) | 504 | 0.6264 (5.11×) |
| 4 | Two-piece | 4,615 | 0.5183 (4.23×) | 4,620 | 0.5264 (4.30×) | 765 | 0.6274 (5.12×) |
| 4 | Network | 4,623 | 0.5125 (4.18×) | 4,618 | 0.5178 (4.23×) | 759 | 0.6563 (5.36×) |
| 4 | Per-layout | 4,616 | 0.5122 (4.18×) | 4,620 | 0.5194 (4.24×) | 764 | 0.6554 (5.35×) |
| 32 | Uniform | 4,767 | 0.2938 (2.40×) | 4,767 | 0.2966 (2.42×) | 466 | 0.2263 (1.85×) |
| 32 | Quadratic | 4,739 | 0.1619 (1.32×) | 4,724 | 0.1625 (1.33×) | 537 | 0.1395 (1.14×) |
| 32 | Two-piece | 4,733 | 0.1509 (1.23×) | 4,728 | 0.1518 (1.24×) | 539 | 0.1313 (1.07×) |
| 32 | Network | 4,735 | 0.1478 (1.21×) | 4,731 | 0.1492 (1.22×) | 534 | 0.1310 (1.07×) |
| 32 | Per-layout | 4,735 | 0.1478 (1.21×) | 4,729 | 0.1490 (1.22×) | 536 | 0.1308 (1.07×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.0_w0.05.npz)

<a name="separation-10-and-weight-01"></a>

### Separation 1.0 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.1](../figures/posterior_blobs/s1.0_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.1](../figures/posterior_blobs/s1.0_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.1](../figures/posterior_blobs/s1.0_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 43.852% · 1.2361 (10.09×) | 44.906% · 1.2727 (10.39×) | 11.241% · 1.1136 (9.09×) |
| 4 | Quadratic | 44.166% · 0.6342 (5.18×) | 45.196% · 0.6507 (5.31×) | 10.638% · 0.6818 (5.57×) |
| 4 | Two-piece | 43.096% · 0.4973 (4.06×) | 44.058% · 0.5114 (4.17×) | 12.846% · 0.6222 (5.08×) |
| 4 | Network | 43.185% · 0.4977 (4.06×) | 44.122% · 0.5114 (4.17×) | 12.692% · 0.6512 (5.32×) |
| 4 | Per-layout | 43.192% · 0.4948 (4.04×) | 44.128% · 0.5084 (4.15×) | 12.680% · 0.6437 (5.25×) |
| 32 | Uniform | 44.548% · 0.2845 (2.32×) | 45.376% · 0.2905 (2.37×) | 10.076% · 0.2653 (2.17×) |
| 32 | Quadratic | 44.607% · 0.1582 (1.29×) | 44.876% · 0.1582 (1.29×) | 10.517% · 0.1533 (1.25×) |
| 32 | Two-piece | 44.624% · 0.1480 (1.21×) | 44.846% · 0.1478 (1.21×) | 10.530% · 0.1442 (1.18×) |
| 32 | Network | 44.663% · 0.1453 (1.19×) | 44.874% · 0.1450 (1.18×) | 10.463% · 0.1422 (1.16×) |
| 32 | Per-layout | 44.661% · 0.1453 (1.19×) | 44.872% · 0.1449 (1.18×) | 10.467% · 0.1419 (1.16×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,347 | 1.2671 (10.34×) | 4,517 | 1.2786 (10.44×) | 1,136 | 1.1315 (9.24×) |
| 4 | Quadratic | 4,415 | 0.6452 (5.27×) | 4,496 | 0.6553 (5.35×) | 1,089 | 0.7092 (5.79×) |
| 4 | Two-piece | 4,306 | 0.5007 (4.09×) | 4,375 | 0.5146 (4.20×) | 1,319 | 0.6304 (5.15×) |
| 4 | Network | 4,313 | 0.4971 (4.06×) | 4,385 | 0.5118 (4.18×) | 1,302 | 0.6553 (5.35×) |
| 4 | Per-layout | 4,312 | 0.4942 (4.03×) | 4,388 | 0.5102 (4.17×) | 1,300 | 0.6489 (5.30×) |
| 32 | Uniform | 4,457 | 0.2851 (2.33×) | 4,511 | 0.2895 (2.36×) | 1,032 | 0.2632 (2.15×) |
| 32 | Quadratic | 4,459 | 0.1584 (1.29×) | 4,478 | 0.1575 (1.29×) | 1,063 | 0.1520 (1.24×) |
| 32 | Two-piece | 4,453 | 0.1472 (1.20×) | 4,489 | 0.1481 (1.21×) | 1,058 | 0.1402 (1.14×) |
| 32 | Network | 4,460 | 0.1444 (1.18×) | 4,498 | 0.1458 (1.19×) | 1,042 | 0.1365 (1.11×) |
| 32 | Per-layout | 4,459 | 0.1443 (1.18×) | 4,499 | 0.1459 (1.19×) | 1,042 | 0.1364 (1.11×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.0_w0.1.npz)

<a name="separation-10-and-weight-02"></a>

### Separation 1.0 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.2](../figures/posterior_blobs/s1.0_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.2](../figures/posterior_blobs/s1.0_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.2](../figures/posterior_blobs/s1.0_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 40.583% · 1.2959 (10.58×) | 38.941% · 1.2733 (10.39×) | 20.476% · 1.2013 (9.81×) |
| 4 | Quadratic | 40.951% · 0.6669 (5.44×) | 39.336% · 0.6509 (5.31×) | 19.712% · 0.6853 (5.59×) |
| 4 | Two-piece | 40.453% · 0.5291 (4.32×) | 38.982% · 0.5103 (4.17×) | 20.565% · 0.5977 (4.88×) |
| 4 | Network | 40.570% · 0.5418 (4.42×) | 39.115% · 0.5226 (4.27×) | 20.315% · 0.6384 (5.21×) |
| 4 | Per-layout | 40.464% · 0.5950 (4.86×) | 38.993% · 0.5737 (4.68×) | 20.543% · 0.7346 (6.00×) |
| 32 | Uniform | 40.831% · 0.2963 (2.42×) | 39.453% · 0.2860 (2.33×) | 19.716% · 0.2828 (2.31×) |
| 32 | Quadratic | 40.485% · 0.1626 (1.33×) | 39.687% · 0.1576 (1.29×) | 19.828% · 0.1566 (1.28×) |
| 32 | Two-piece | 40.493% · 0.1522 (1.24×) | 39.735% · 0.1474 (1.20×) | 19.772% · 0.1462 (1.19×) |
| 32 | Network | 40.526% · 0.1496 (1.22×) | 39.774% · 0.1450 (1.18×) | 19.700% · 0.1441 (1.18×) |
| 32 | Per-layout | 40.525% · 0.1529 (1.25×) | 39.774% · 0.1481 (1.21×) | 19.701% · 0.1471 (1.20×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,060 | 1.2973 (10.59×) | 3,909 | 1.2653 (10.33×) | 2,031 | 1.2426 (10.14×) |
| 4 | Quadratic | 4,106 | 0.6658 (5.44×) | 3,938 | 0.6488 (5.30×) | 1,956 | 0.6898 (5.63×) |
| 4 | Two-piece | 4,060 | 0.5227 (4.27×) | 3,899 | 0.5057 (4.13×) | 2,041 | 0.5888 (4.81×) |
| 4 | Network | 4,072 | 0.5336 (4.36×) | 3,905 | 0.5130 (4.19×) | 2,023 | 0.6278 (5.13×) |
| 4 | Per-layout | 4,078 | 0.5844 (4.77×) | 3,875 | 0.5547 (4.53×) | 2,047 | 0.7136 (5.83×) |
| 32 | Uniform | 4,081 | 0.2918 (2.38×) | 3,939 | 0.2838 (2.32×) | 1,980 | 0.2787 (2.27×) |
| 32 | Quadratic | 4,052 | 0.1619 (1.32×) | 3,977 | 0.1584 (1.29×) | 1,971 | 0.1553 (1.27×) |
| 32 | Two-piece | 4,063 | 0.1526 (1.25×) | 3,984 | 0.1488 (1.21×) | 1,953 | 0.1440 (1.18×) |
| 32 | Network | 4,065 | 0.1498 (1.22×) | 3,991 | 0.1460 (1.19×) | 1,944 | 0.1407 (1.15×) |
| 32 | Per-layout | 4,066 | 0.1531 (1.25×) | 3,988 | 0.1484 (1.21×) | 1,946 | 0.1432 (1.17×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.0_w0.2.npz)

<a name="separation-12-and-weight-0005"></a>

### Separation 1.2 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.005](../figures/posterior_blobs/s1.2_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.005](../figures/posterior_blobs/s1.2_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.005](../figures/posterior_blobs/s1.2_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.881% · 1.2900 (10.53×) | 49.260% · 1.2542 (10.24×) | 2.859% · 0.6808 (5.56×) |
| 4 | Quadratic | 49.138% · 0.6543 (5.34×) | 49.850% · 0.6356 (5.19×) | 1.012% · 0.5043 (4.12×) |
| 4 | Two-piece | 48.084% · 0.4892 (3.99×) | 48.962% · 0.4776 (3.90×) | 2.954% · 0.7111 (5.81×) |
| 4 | Network | 48.063% · 0.4817 (3.93×) | 48.970% · 0.4713 (3.85×) | 2.967% · 0.7577 (6.19×) |
| 4 | Per-layout | 48.109% · 0.4798 (3.92×) | 49.008% · 0.4693 (3.83×) | 2.883% · 0.7478 (6.10×) |
| 32 | Uniform | 49.425% · 0.2996 (2.45×) | 50.003% · 0.2893 (2.36×) | 0.573% · 0.1350 (1.10×) |
| 32 | Quadratic | 49.185% · 0.1614 (1.32×) | 50.070% · 0.1575 (1.29×) | 0.745% · 0.1203 (0.98×) |
| 32 | Two-piece | 49.171% · 0.1507 (1.23×) | 50.080% · 0.1472 (1.20×) | 0.750% · 0.1227 (1.00×) |
| 32 | Network | 49.181% · 0.1476 (1.21×) | 50.089% · 0.1442 (1.18×) | 0.730% · 0.1230 (1.00×) |
| 32 | Per-layout | 49.184% · 0.1476 (1.20×) | 50.091% · 0.1442 (1.18×) | 0.724% · 0.1232 (1.01×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,806 | 1.2643 (10.32×) | 4,938 | 1.2647 (10.32×) | 256 | 0.7113 (5.81×) |
| 4 | Quadratic | 4,934 | 0.6580 (5.37×) | 4,978 | 0.6390 (5.22×) | 88 | 0.4403 (3.59×) |
| 4 | Two-piece | 4,809 | 0.4840 (3.95×) | 4,912 | 0.4749 (3.88×) | 279 | 0.6388 (5.21×) |
| 4 | Network | 4,816 | 0.4751 (3.88×) | 4,904 | 0.4649 (3.79×) | 280 | 0.6931 (5.66×) |
| 4 | Per-layout | 4,814 | 0.4732 (3.86×) | 4,914 | 0.4657 (3.80×) | 272 | 0.6590 (5.38×) |
| 32 | Uniform | 4,937 | 0.2963 (2.42×) | 5,000 | 0.2882 (2.35×) | 63 | 0.1314 (1.07×) |
| 32 | Quadratic | 4,922 | 0.1618 (1.32×) | 5,002 | 0.1568 (1.28×) | 76 | 0.1226 (1.00×) |
| 32 | Two-piece | 4,918 | 0.1508 (1.23×) | 5,004 | 0.1468 (1.20×) | 78 | 0.1240 (1.01×) |
| 32 | Network | 4,921 | 0.1481 (1.21×) | 5,005 | 0.1438 (1.17×) | 74 | 0.1246 (1.02×) |
| 32 | Per-layout | 4,922 | 0.1482 (1.21×) | 5,005 | 0.1437 (1.17×) | 73 | 0.1258 (1.03×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.2_w0.005.npz)

<a name="separation-12-and-weight-002"></a>

### Separation 1.2 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.02](../figures/posterior_blobs/s1.2_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.02](../figures/posterior_blobs/s1.2_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.02](../figures/posterior_blobs/s1.2_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.679% · 1.2768 (10.42×) | 47.920% · 1.2723 (10.39×) | 4.401% · 0.9959 (8.13×) |
| 4 | Quadratic | 48.240% · 0.6495 (5.30×) | 48.547% · 0.6454 (5.27×) | 3.213% · 0.7629 (6.23×) |
| 4 | Two-piece | 46.957% · 0.4881 (3.98×) | 47.013% · 0.4832 (3.94×) | 6.030% · 0.6384 (5.21×) |
| 4 | Network | 47.138% · 0.4747 (3.88×) | 47.199% · 0.4700 (3.84×) | 5.663% · 0.6453 (5.27×) |
| 4 | Per-layout | 47.117% · 0.4752 (3.88×) | 47.174% · 0.4704 (3.84×) | 5.710% · 0.6456 (5.27×) |
| 32 | Uniform | 48.764% · 0.2986 (2.44×) | 48.974% · 0.2962 (2.42×) | 2.261% · 0.2965 (2.42×) |
| 32 | Quadratic | 48.592% · 0.1605 (1.31×) | 48.695% · 0.1586 (1.29×) | 2.713% · 0.1727 (1.41×) |
| 32 | Two-piece | 48.606% · 0.1499 (1.22×) | 48.701% · 0.1480 (1.21×) | 2.693% · 0.1591 (1.30×) |
| 32 | Network | 48.641% · 0.1466 (1.20×) | 48.732% · 0.1448 (1.18×) | 2.627% · 0.1574 (1.28×) |
| 32 | Per-layout | 48.639% · 0.1467 (1.20×) | 48.731% · 0.1448 (1.18×) | 2.630% · 0.1569 (1.28×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,688 | 1.2524 (10.22×) | 4,863 | 1.2626 (10.31×) | 449 | 0.9856 (8.05×) |
| 4 | Quadratic | 4,839 | 0.6482 (5.29×) | 4,832 | 0.6387 (5.21×) | 329 | 0.7085 (5.78×) |
| 4 | Two-piece | 4,713 | 0.4842 (3.95×) | 4,663 | 0.4680 (3.82×) | 624 | 0.5867 (4.79×) |
| 4 | Network | 4,719 | 0.4686 (3.83×) | 4,696 | 0.4579 (3.74×) | 585 | 0.5883 (4.80×) |
| 4 | Per-layout | 4,718 | 0.4693 (3.83×) | 4,690 | 0.4563 (3.73×) | 592 | 0.5915 (4.83×) |
| 32 | Uniform | 4,875 | 0.2984 (2.44×) | 4,883 | 0.2925 (2.39×) | 242 | 0.2858 (2.33×) |
| 32 | Quadratic | 4,860 | 0.1607 (1.31×) | 4,859 | 0.1575 (1.29×) | 281 | 0.1726 (1.41×) |
| 32 | Two-piece | 4,860 | 0.1500 (1.22×) | 4,861 | 0.1469 (1.20×) | 279 | 0.1643 (1.34×) |
| 32 | Network | 4,862 | 0.1464 (1.19×) | 4,869 | 0.1444 (1.18×) | 269 | 0.1607 (1.31×) |
| 32 | Per-layout | 4,862 | 0.1464 (1.20×) | 4,869 | 0.1444 (1.18×) | 269 | 0.1603 (1.31×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.2_w0.02.npz)

<a name="separation-12-and-weight-005"></a>

### Separation 1.2 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.05](../figures/posterior_blobs/s1.2_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.05](../figures/posterior_blobs/s1.2_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.05](../figures/posterior_blobs/s1.2_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.664% · 1.2770 (10.42×) | 47.321% · 1.3033 (10.64×) | 7.014% · 0.8389 (6.85×) |
| 4 | Quadratic | 46.131% · 0.6475 (5.29×) | 47.473% · 0.6592 (5.38×) | 6.396% · 0.6360 (5.19×) |
| 4 | Two-piece | 44.690% · 0.4870 (3.98×) | 45.828% · 0.4939 (4.03×) | 9.481% · 0.5394 (4.40×) |
| 4 | Network | 44.959% · 0.4742 (3.87×) | 46.082% · 0.4805 (3.92×) | 8.960% · 0.5416 (4.42×) |
| 4 | Per-layout | 44.938% · 0.4728 (3.86×) | 46.060% · 0.4791 (3.91×) | 9.003% · 0.5375 (4.39×) |
| 32 | Uniform | 46.889% · 0.2997 (2.45×) | 47.943% · 0.3019 (2.46×) | 5.168% · 0.2821 (2.30×) |
| 32 | Quadratic | 46.515% · 0.1600 (1.31×) | 47.608% · 0.1612 (1.32×) | 5.877% · 0.1621 (1.32×) |
| 32 | Two-piece | 46.520% · 0.1493 (1.22×) | 47.597% · 0.1502 (1.23×) | 5.884% · 0.1477 (1.21×) |
| 32 | Network | 46.577% · 0.1462 (1.19×) | 47.640% · 0.1469 (1.20×) | 5.783% · 0.1465 (1.20×) |
| 32 | Per-layout | 46.575% · 0.1462 (1.19×) | 47.637% · 0.1469 (1.20×) | 5.787% · 0.1461 (1.19×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,541 | 1.2946 (10.57×) | 4,735 | 1.2996 (10.61×) | 724 | 0.8855 (7.23×) |
| 4 | Quadratic | 4,593 | 0.6516 (5.32×) | 4,750 | 0.6624 (5.41×) | 657 | 0.6754 (5.51×) |
| 4 | Two-piece | 4,436 | 0.4809 (3.93×) | 4,593 | 0.4973 (4.06×) | 971 | 0.5597 (4.57×) |
| 4 | Network | 4,466 | 0.4690 (3.83×) | 4,630 | 0.4864 (3.97×) | 904 | 0.5501 (4.49×) |
| 4 | Per-layout | 4,466 | 0.4678 (3.82×) | 4,627 | 0.4841 (3.95×) | 907 | 0.5439 (4.44×) |
| 32 | Uniform | 4,692 | 0.3008 (2.46×) | 4,795 | 0.3022 (2.47×) | 513 | 0.2846 (2.32×) |
| 32 | Quadratic | 4,652 | 0.1603 (1.31×) | 4,772 | 0.1626 (1.33×) | 576 | 0.1637 (1.34×) |
| 32 | Two-piece | 4,655 | 0.1498 (1.22×) | 4,768 | 0.1508 (1.23×) | 577 | 0.1469 (1.20×) |
| 32 | Network | 4,660 | 0.1467 (1.20×) | 4,772 | 0.1475 (1.20×) | 568 | 0.1446 (1.18×) |
| 32 | Per-layout | 4,659 | 0.1466 (1.20×) | 4,773 | 0.1477 (1.21×) | 568 | 0.1443 (1.18×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.2_w0.05.npz)

<a name="separation-12-and-weight-01"></a>

### Separation 1.2 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.1](../figures/posterior_blobs/s1.2_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.1](../figures/posterior_blobs/s1.2_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.1](../figures/posterior_blobs/s1.2_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.322% · 1.2811 (10.46×) | 44.998% · 1.2994 (10.61×) | 10.680% · 1.0486 (8.56×) |
| 4 | Quadratic | 44.428% · 0.6530 (5.33×) | 44.630% · 0.6595 (5.38×) | 10.942% · 0.6403 (5.23×) |
| 4 | Two-piece | 43.350% · 0.4926 (4.02×) | 43.127% · 0.4944 (4.04×) | 13.523% · 0.5126 (4.18×) |
| 4 | Network | 43.585% · 0.4826 (3.94×) | 43.339% · 0.4842 (3.95×) | 13.076% · 0.5194 (4.24×) |
| 4 | Per-layout | 43.589% · 0.4806 (3.92×) | 43.342% · 0.4821 (3.94×) | 13.069% · 0.5147 (4.20×) |
| 32 | Uniform | 45.211% · 0.3026 (2.47×) | 44.707% · 0.2973 (2.43×) | 10.083% · 0.2806 (2.29×) |
| 32 | Quadratic | 44.983% · 0.1628 (1.33×) | 44.326% · 0.1585 (1.29×) | 10.691% · 0.1549 (1.26×) |
| 32 | Two-piece | 44.980% · 0.1515 (1.24×) | 44.313% · 0.1476 (1.21×) | 10.708% · 0.1416 (1.16×) |
| 32 | Network | 45.035% · 0.1485 (1.21×) | 44.359% · 0.1446 (1.18×) | 10.606% · 0.1400 (1.14×) |
| 32 | Per-layout | 45.034% · 0.1484 (1.21×) | 44.358% · 0.1446 (1.18×) | 10.608% · 0.1399 (1.14×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,447 | 1.2721 (10.38×) | 4,485 | 1.2886 (10.52×) | 1,068 | 1.0667 (8.71×) |
| 4 | Quadratic | 4,455 | 0.6467 (5.28×) | 4,448 | 0.6534 (5.33×) | 1,097 | 0.6490 (5.30×) |
| 4 | Two-piece | 4,364 | 0.4873 (3.98×) | 4,285 | 0.4741 (3.87×) | 1,351 | 0.5015 (4.09×) |
| 4 | Network | 4,383 | 0.4761 (3.89×) | 4,308 | 0.4654 (3.80×) | 1,309 | 0.5058 (4.13×) |
| 4 | Per-layout | 4,383 | 0.4744 (3.87×) | 4,310 | 0.4656 (3.80×) | 1,307 | 0.4983 (4.07×) |
| 32 | Uniform | 4,526 | 0.3002 (2.45×) | 4,469 | 0.2952 (2.41×) | 1,005 | 0.2765 (2.26×) |
| 32 | Quadratic | 4,502 | 0.1634 (1.33×) | 4,430 | 0.1581 (1.29×) | 1,068 | 0.1531 (1.25×) |
| 32 | Two-piece | 4,495 | 0.1509 (1.23×) | 4,432 | 0.1472 (1.20×) | 1,073 | 0.1397 (1.14×) |
| 32 | Network | 4,500 | 0.1477 (1.21×) | 4,433 | 0.1439 (1.17×) | 1,067 | 0.1391 (1.14×) |
| 32 | Per-layout | 4,500 | 0.1477 (1.21×) | 4,433 | 0.1439 (1.17×) | 1,067 | 0.1390 (1.13×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.2_w0.1.npz)

<a name="separation-12-and-weight-02"></a>

### Separation 1.2 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.2](../figures/posterior_blobs/s1.2_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.2](../figures/posterior_blobs/s1.2_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.2](../figures/posterior_blobs/s1.2_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.359% · 1.2501 (10.20×) | 39.933% · 1.2919 (10.55×) | 20.708% · 1.1392 (9.30×) |
| 4 | Quadratic | 39.558% · 0.6398 (5.22×) | 39.816% · 0.6588 (5.38×) | 20.626% · 0.6493 (5.30×) |
| 4 | Two-piece | 39.104% · 0.4815 (3.93×) | 39.204% · 0.4963 (4.05×) | 21.692% · 0.5021 (4.10×) |
| 4 | Network | 39.296% · 0.4787 (3.91×) | 39.381% · 0.4933 (4.03×) | 21.323% · 0.5121 (4.18×) |
| 4 | Per-layout | 39.221% · 0.4925 (4.02×) | 39.312% · 0.5080 (4.15×) | 21.467% · 0.5358 (4.37×) |
| 32 | Uniform | 39.703% · 0.2940 (2.40×) | 39.679% · 0.2996 (2.45×) | 20.618% · 0.3020 (2.47×) |
| 32 | Quadratic | 39.662% · 0.1570 (1.28×) | 39.661% · 0.1610 (1.31×) | 20.677% · 0.1618 (1.32×) |
| 32 | Two-piece | 39.712% · 0.1461 (1.19×) | 39.696% · 0.1498 (1.22×) | 20.592% · 0.1479 (1.21×) |
| 32 | Network | 39.758% · 0.1432 (1.17×) | 39.740% · 0.1469 (1.20×) | 20.502% · 0.1457 (1.19×) |
| 32 | Per-layout | 39.759% · 0.1436 (1.17×) | 39.741% · 0.1473 (1.20×) | 20.500% · 0.1459 (1.19×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,953 | 1.2411 (10.13×) | 3,949 | 1.3065 (10.67×) | 2,098 | 1.1478 (9.37×) |
| 4 | Quadratic | 3,961 | 0.6289 (5.13×) | 3,972 | 0.6701 (5.47×) | 2,067 | 0.6402 (5.23×) |
| 4 | Two-piece | 3,943 | 0.4797 (3.92×) | 3,877 | 0.4832 (3.94×) | 2,180 | 0.4936 (4.03×) |
| 4 | Network | 3,957 | 0.4758 (3.88×) | 3,914 | 0.4839 (3.95×) | 2,129 | 0.5020 (4.10×) |
| 4 | Per-layout | 3,953 | 0.4870 (3.98×) | 3,909 | 0.4953 (4.04×) | 2,138 | 0.5190 (4.24×) |
| 32 | Uniform | 4,000 | 0.2953 (2.41×) | 3,932 | 0.2977 (2.43×) | 2,068 | 0.3001 (2.45×) |
| 32 | Quadratic | 3,962 | 0.1555 (1.27×) | 3,959 | 0.1602 (1.31×) | 2,079 | 0.1605 (1.31×) |
| 32 | Two-piece | 3,962 | 0.1448 (1.18×) | 3,967 | 0.1498 (1.22×) | 2,071 | 0.1477 (1.21×) |
| 32 | Network | 3,964 | 0.1417 (1.16×) | 3,972 | 0.1470 (1.20×) | 2,064 | 0.1458 (1.19×) |
| 32 | Per-layout | 3,964 | 0.1421 (1.16×) | 3,972 | 0.1474 (1.20×) | 2,064 | 0.1458 (1.19×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.2_w0.2.npz)

<a name="separation-16-and-weight-0005"></a>

### Separation 1.6 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.005](../figures/posterior_blobs/s1.6_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.005](../figures/posterior_blobs/s1.6_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.005](../figures/posterior_blobs/s1.6_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.082% · 1.3326 (10.88×) | 49.357% · 1.3122 (10.71×) | 2.561% · 0.4675 (3.82×) |
| 4 | Quadratic | 48.625% · 0.6689 (5.46×) | 49.813% · 0.6585 (5.38×) | 1.561% · 0.6203 (5.06×) |
| 4 | Two-piece | 47.612% · 0.4861 (3.97×) | 48.724% · 0.4774 (3.90×) | 3.664% · 0.4888 (3.99×) |
| 4 | Network | 47.838% · 0.4695 (3.83×) | 48.995% · 0.4620 (3.77×) | 3.166% · 0.5102 (4.16×) |
| 4 | Per-layout | 47.824% · 0.4684 (3.82×) | 48.977% · 0.4608 (3.76×) | 3.199% · 0.5049 (4.12×) |
| 32 | Uniform | 49.003% · 0.3025 (2.47×) | 50.212% · 0.2971 (2.43×) | 0.785% · 0.3859 (3.15×) |
| 32 | Quadratic | 48.908% · 0.1608 (1.31×) | 50.194% · 0.1588 (1.30×) | 0.899% · 0.2219 (1.81×) |
| 32 | Two-piece | 48.906% · 0.1510 (1.23×) | 50.205% · 0.1492 (1.22×) | 0.889% · 0.1799 (1.47×) |
| 32 | Network | 48.942% · 0.1473 (1.20×) | 50.232% · 0.1455 (1.19×) | 0.826% · 0.1829 (1.49×) |
| 32 | Per-layout | 48.948% · 0.1474 (1.20×) | 50.237% · 0.1456 (1.19×) | 0.815% · 0.1841 (1.50×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,844 | 1.3309 (10.86×) | 4,892 | 1.2965 (10.58×) | 264 | 0.4745 (3.87×) |
| 4 | Quadratic | 4,841 | 0.6645 (5.42×) | 4,988 | 0.6560 (5.36×) | 171 | 0.5704 (4.66×) |
| 4 | Two-piece | 4,746 | 0.4826 (3.94×) | 4,906 | 0.4834 (3.95×) | 348 | 0.4483 (3.66×) |
| 4 | Network | 4,768 | 0.4645 (3.79×) | 4,928 | 0.4666 (3.81×) | 304 | 0.4777 (3.90×) |
| 4 | Per-layout | 4,770 | 0.4640 (3.79×) | 4,925 | 0.4652 (3.80×) | 305 | 0.4697 (3.83×) |
| 32 | Uniform | 4,889 | 0.3000 (2.45×) | 5,030 | 0.2991 (2.44×) | 81 | 0.3819 (3.12×) |
| 32 | Quadratic | 4,893 | 0.1610 (1.31×) | 5,017 | 0.1584 (1.29×) | 90 | 0.2053 (1.68×) |
| 32 | Two-piece | 4,892 | 0.1511 (1.23×) | 5,020 | 0.1492 (1.22×) | 88 | 0.1770 (1.44×) |
| 32 | Network | 4,893 | 0.1471 (1.20×) | 5,022 | 0.1453 (1.19×) | 85 | 0.1896 (1.55×) |
| 32 | Per-layout | 4,894 | 0.1472 (1.20×) | 5,023 | 0.1455 (1.19×) | 83 | 0.1877 (1.53×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.6_w0.005.npz)

<a name="separation-16-and-weight-002"></a>

### Separation 1.6 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.02](../figures/posterior_blobs/s1.6_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.02](../figures/posterior_blobs/s1.6_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.02](../figures/posterior_blobs/s1.6_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.920% · 1.3019 (10.63×) | 48.713% · 1.3725 (11.20×) | 2.367% · 0.8699 (7.10×) |
| 4 | Quadratic | 48.484% · 0.6532 (5.33×) | 48.594% · 0.6927 (5.65×) | 2.922% · 0.6457 (5.27×) |
| 4 | Two-piece | 46.939% · 0.4709 (3.84×) | 47.299% · 0.5079 (4.15×) | 5.761% · 0.4369 (3.57×) |
| 4 | Network | 47.450% · 0.4646 (3.79×) | 47.757% · 0.4980 (4.07×) | 4.793% · 0.4690 (3.83×) |
| 4 | Per-layout | 47.413% · 0.4624 (3.77×) | 47.725% · 0.4959 (4.05×) | 4.861% · 0.4650 (3.80×) |
| 32 | Uniform | 48.934% · 0.2967 (2.42×) | 48.948% · 0.3153 (2.57×) | 2.118% · 0.3493 (2.85×) |
| 32 | Quadratic | 48.976% · 0.1594 (1.30×) | 48.687% · 0.1650 (1.35×) | 2.337% · 0.1740 (1.42×) |
| 32 | Two-piece | 48.947% · 0.1491 (1.22×) | 48.682% · 0.1547 (1.26×) | 2.371% · 0.1476 (1.20×) |
| 32 | Network | 49.012% · 0.1461 (1.19×) | 48.718% · 0.1513 (1.23×) | 2.270% · 0.1511 (1.23×) |
| 32 | Per-layout | 49.016% · 0.1465 (1.20×) | 48.719% · 0.1517 (1.24×) | 2.265% · 0.1524 (1.24×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,893 | 1.2979 (10.60×) | 4,874 | 1.3593 (11.10×) | 233 | 0.9515 (7.77×) |
| 4 | Quadratic | 4,854 | 0.6555 (5.35×) | 4,878 | 0.6970 (5.69×) | 268 | 0.6633 (5.41×) |
| 4 | Two-piece | 4,688 | 0.4677 (3.82×) | 4,742 | 0.5106 (4.17×) | 570 | 0.4206 (3.43×) |
| 4 | Network | 4,742 | 0.4622 (3.77×) | 4,786 | 0.5008 (4.09×) | 472 | 0.4597 (3.75×) |
| 4 | Per-layout | 4,739 | 0.4603 (3.76×) | 4,780 | 0.4969 (4.06×) | 481 | 0.4556 (3.72×) |
| 32 | Uniform | 4,890 | 0.2960 (2.42×) | 4,900 | 0.3158 (2.58×) | 210 | 0.3210 (2.62×) |
| 32 | Quadratic | 4,900 | 0.1600 (1.31×) | 4,872 | 0.1656 (1.35×) | 228 | 0.1610 (1.31×) |
| 32 | Two-piece | 4,894 | 0.1489 (1.22×) | 4,869 | 0.1548 (1.26×) | 237 | 0.1475 (1.20×) |
| 32 | Network | 4,902 | 0.1462 (1.19×) | 4,872 | 0.1512 (1.23×) | 226 | 0.1503 (1.23×) |
| 32 | Per-layout | 4,903 | 0.1467 (1.20×) | 4,872 | 0.1516 (1.24×) | 225 | 0.1482 (1.21×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.6_w0.02.npz)

<a name="separation-16-and-weight-005"></a>

### Separation 1.6 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.05](../figures/posterior_blobs/s1.6_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.05](../figures/posterior_blobs/s1.6_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.05](../figures/posterior_blobs/s1.6_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.632% · 1.3340 (10.89×) | 46.203% · 1.2954 (10.57×) | 6.165% · 0.8673 (7.08×) |
| 4 | Quadratic | 47.035% · 0.6731 (5.49×) | 45.995% · 0.6535 (5.33×) | 6.970% · 0.6183 (5.05×) |
| 4 | Two-piece | 45.388% · 0.4867 (3.97×) | 44.713% · 0.4774 (3.90×) | 9.899% · 0.4156 (3.39×) |
| 4 | Network | 46.010% · 0.4883 (3.99×) | 45.337% · 0.4788 (3.91×) | 8.653% · 0.4601 (3.76×) |
| 4 | Per-layout | 46.031% · 0.4898 (4.00×) | 45.355% · 0.4802 (3.92×) | 8.614% · 0.4621 (3.77×) |
| 32 | Uniform | 47.399% · 0.3054 (2.49×) | 46.771% · 0.3019 (2.46×) | 5.830% · 0.3629 (2.96×) |
| 32 | Quadratic | 47.346% · 0.1611 (1.32×) | 46.807% · 0.1593 (1.30×) | 5.846% · 0.1727 (1.41×) |
| 32 | Two-piece | 47.304% · 0.1508 (1.23×) | 46.783% · 0.1488 (1.21×) | 5.913% · 0.1501 (1.23×) |
| 32 | Network | 47.399% · 0.1483 (1.21×) | 46.863% · 0.1466 (1.20×) | 5.738% · 0.1539 (1.26×) |
| 32 | Per-layout | 47.402% · 0.1491 (1.22×) | 46.866% · 0.1473 (1.20×) | 5.732% · 0.1557 (1.27×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,773 | 1.3239 (10.81×) | 4,619 | 1.2868 (10.50×) | 608 | 0.8175 (6.67×) |
| 4 | Quadratic | 4,684 | 0.6706 (5.47×) | 4,634 | 0.6599 (5.39×) | 682 | 0.5891 (4.81×) |
| 4 | Two-piece | 4,534 | 0.4807 (3.92×) | 4,495 | 0.4777 (3.90×) | 971 | 0.3789 (3.09×) |
| 4 | Network | 4,595 | 0.4825 (3.94×) | 4,570 | 0.4822 (3.94×) | 835 | 0.4289 (3.50×) |
| 4 | Per-layout | 4,597 | 0.4841 (3.95×) | 4,571 | 0.4825 (3.94×) | 832 | 0.4312 (3.52×) |
| 32 | Uniform | 4,744 | 0.3055 (2.49×) | 4,687 | 0.3028 (2.47×) | 569 | 0.3230 (2.64×) |
| 32 | Quadratic | 4,731 | 0.1603 (1.31×) | 4,684 | 0.1599 (1.31×) | 585 | 0.1705 (1.39×) |
| 32 | Two-piece | 4,727 | 0.1500 (1.22×) | 4,680 | 0.1490 (1.22×) | 593 | 0.1493 (1.22×) |
| 32 | Network | 4,736 | 0.1476 (1.20×) | 4,687 | 0.1467 (1.20×) | 577 | 0.1549 (1.26×) |
| 32 | Per-layout | 4,736 | 0.1482 (1.21×) | 4,688 | 0.1476 (1.20×) | 576 | 0.1567 (1.28×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.6_w0.05.npz)

<a name="separation-16-and-weight-01"></a>

### Separation 1.6 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.1](../figures/posterior_blobs/s1.6_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.1](../figures/posterior_blobs/s1.6_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.1](../figures/posterior_blobs/s1.6_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.519% · 1.3330 (10.88×) | 43.808% · 1.3128 (10.72×) | 10.673% · 1.0715 (8.75×) |
| 4 | Quadratic | 44.934% · 0.6723 (5.49×) | 43.227% · 0.6554 (5.35×) | 11.840% · 0.6372 (5.20×) |
| 4 | Two-piece | 43.582% · 0.4888 (3.99×) | 42.015% · 0.4748 (3.88×) | 14.403% · 0.4352 (3.55×) |
| 4 | Network | 44.159% · 0.4960 (4.05×) | 42.546% · 0.4822 (3.94×) | 13.295% · 0.4809 (3.93×) |
| 4 | Per-layout | 44.279% · 0.5072 (4.14×) | 42.655% · 0.4932 (4.03×) | 13.066% · 0.4928 (4.02×) |
| 32 | Uniform | 45.361% · 0.3068 (2.50×) | 43.785% · 0.2993 (2.44×) | 10.854% · 0.3554 (2.90×) |
| 32 | Quadratic | 45.380% · 0.1618 (1.32×) | 43.905% · 0.1596 (1.30×) | 10.714% · 0.1711 (1.40×) |
| 32 | Two-piece | 45.356% · 0.1511 (1.23×) | 43.885% · 0.1493 (1.22×) | 10.759% · 0.1503 (1.23×) |
| 32 | Network | 45.429% · 0.1490 (1.22×) | 43.994% · 0.1476 (1.20×) | 10.577% · 0.1524 (1.24×) |
| 32 | Per-layout | 45.425% · 0.1491 (1.22×) | 43.991% · 0.1477 (1.21×) | 10.584% · 0.1525 (1.25×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,531 | 1.3435 (10.97×) | 4,372 | 1.3368 (10.91×) | 1,097 | 1.0466 (8.54×) |
| 4 | Quadratic | 4,486 | 0.6735 (5.50×) | 4,306 | 0.6508 (5.31×) | 1,208 | 0.6319 (5.16×) |
| 4 | Two-piece | 4,349 | 0.4798 (3.92×) | 4,185 | 0.4670 (3.81×) | 1,466 | 0.4403 (3.59×) |
| 4 | Network | 4,394 | 0.4872 (3.98×) | 4,240 | 0.4793 (3.91×) | 1,366 | 0.4914 (4.01×) |
| 4 | Per-layout | 4,405 | 0.5001 (4.08×) | 4,251 | 0.4931 (4.03×) | 1,344 | 0.5070 (4.14×) |
| 32 | Uniform | 4,536 | 0.3069 (2.50×) | 4,369 | 0.2991 (2.44×) | 1,095 | 0.3428 (2.80×) |
| 32 | Quadratic | 4,537 | 0.1615 (1.32×) | 4,390 | 0.1595 (1.30×) | 1,073 | 0.1694 (1.38×) |
| 32 | Two-piece | 4,535 | 0.1509 (1.23×) | 4,386 | 0.1491 (1.22×) | 1,079 | 0.1512 (1.23×) |
| 32 | Network | 4,542 | 0.1487 (1.21×) | 4,400 | 0.1477 (1.21×) | 1,058 | 0.1523 (1.24×) |
| 32 | Per-layout | 4,542 | 0.1489 (1.22×) | 4,400 | 0.1478 (1.21×) | 1,058 | 0.1518 (1.24×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.6_w0.1.npz)

<a name="separation-16-and-weight-02"></a>

### Separation 1.6 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.2](../figures/posterior_blobs/s1.6_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.2](../figures/posterior_blobs/s1.6_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.2](../figures/posterior_blobs/s1.6_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 38.251% · 1.3430 (10.96×) | 41.337% · 1.2466 (10.18×) | 20.412% · 1.2080 (9.86×) |
| 4 | Quadratic | 38.220% · 0.6766 (5.52×) | 41.007% · 0.6328 (5.17×) | 20.774% · 0.6556 (5.35×) |
| 4 | Two-piece | 37.700% · 0.4869 (3.97×) | 40.516% · 0.4575 (3.74×) | 21.783% · 0.4410 (3.60×) |
| 4 | Network | 37.990% · 0.5013 (4.09×) | 40.796% · 0.4711 (3.85×) | 21.213% · 0.4839 (3.95×) |
| 4 | Per-layout | 37.957% · 0.4980 (4.07×) | 40.768% · 0.4682 (3.82×) | 21.275% · 0.4807 (3.92×) |
| 32 | Uniform | 38.283% · 0.3111 (2.54×) | 41.074% · 0.2903 (2.37×) | 20.643% · 0.3482 (2.84×) |
| 32 | Quadratic | 38.390% · 0.1631 (1.33×) | 41.362% · 0.1535 (1.25×) | 20.248% · 0.1696 (1.38×) |
| 32 | Two-piece | 38.407% · 0.1519 (1.24×) | 41.378% · 0.1429 (1.17×) | 20.215% · 0.1509 (1.23×) |
| 32 | Network | 38.468% · 0.1500 (1.22×) | 41.423% · 0.1410 (1.15×) | 20.109% · 0.1522 (1.24×) |
| 32 | Per-layout | 38.471% · 0.1509 (1.23×) | 41.426% · 0.1419 (1.16×) | 20.104% · 0.1538 (1.26×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,843 | 1.3401 (10.94×) | 4,099 | 1.2442 (10.16×) | 2,058 | 1.1877 (9.70×) |
| 4 | Quadratic | 3,837 | 0.6797 (5.55×) | 4,060 | 0.6272 (5.12×) | 2,103 | 0.6660 (5.44×) |
| 4 | Two-piece | 3,769 | 0.4861 (3.97×) | 4,043 | 0.4542 (3.71×) | 2,188 | 0.4447 (3.63×) |
| 4 | Network | 3,802 | 0.4997 (4.08×) | 4,078 | 0.4714 (3.85×) | 2,120 | 0.4920 (4.02×) |
| 4 | Per-layout | 3,790 | 0.4939 (4.03×) | 4,080 | 0.4717 (3.85×) | 2,130 | 0.4875 (3.98×) |
| 32 | Uniform | 3,834 | 0.3100 (2.53×) | 4,103 | 0.2878 (2.35×) | 2,063 | 0.3463 (2.83×) |
| 32 | Quadratic | 3,845 | 0.1642 (1.34×) | 4,139 | 0.1540 (1.26×) | 2,016 | 0.1678 (1.37×) |
| 32 | Two-piece | 3,845 | 0.1525 (1.25×) | 4,139 | 0.1432 (1.17×) | 2,016 | 0.1496 (1.22×) |
| 32 | Network | 3,851 | 0.1505 (1.23×) | 4,144 | 0.1413 (1.15×) | 2,005 | 0.1506 (1.23×) |
| 32 | Per-layout | 3,851 | 0.1514 (1.24×) | 4,144 | 0.1421 (1.16×) | 2,005 | 0.1522 (1.24×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s1.6_w0.2.npz)

<a name="separation-20-and-weight-0005"></a>

### Separation 2.0 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.005](../figures/posterior_blobs/s2.0_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.005](../figures/posterior_blobs/s2.0_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.005](../figures/posterior_blobs/s2.0_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.200% · 1.3764 (11.24×) | 49.559% · 1.4097 (11.51×) | 1.242% · 0.4865 (3.97×) |
| 4 | Quadratic | 49.046% · 0.6806 (5.56×) | 49.390% · 0.7006 (5.72×) | 1.564% · 0.6301 (5.14×) |
| 4 | Two-piece | 48.144% · 0.4980 (4.07×) | 48.446% · 0.5110 (4.17×) | 3.410% · 0.4048 (3.30×) |
| 4 | Network | 48.544% · 0.4889 (3.99×) | 48.842% · 0.5019 (4.10×) | 2.614% · 0.4581 (3.74×) |
| 4 | Per-layout | 48.558% · 0.4902 (4.00×) | 48.856% · 0.5033 (4.11×) | 2.586% · 0.4597 (3.75×) |
| 32 | Uniform | 49.113% · 0.2861 (2.34×) | 49.437% · 0.2964 (2.42×) | 1.451% · 0.9415 (7.69×) |
| 32 | Quadratic | 49.407% · 0.1581 (1.29×) | 49.697% · 0.1628 (1.33×) | 0.895% · 0.2134 (1.74×) |
| 32 | Two-piece | 49.402% · 0.1500 (1.22×) | 49.695% · 0.1544 (1.26×) | 0.903% · 0.1673 (1.37×) |
| 32 | Network | 49.432% · 0.1473 (1.20×) | 49.748% · 0.1521 (1.24×) | 0.820% · 0.1629 (1.33×) |
| 32 | Per-layout | 49.430% · 0.1482 (1.21×) | 49.735% · 0.1527 (1.25×) | 0.836% · 0.1886 (1.54×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,918 | 1.3668 (11.16×) | 4,957 | 1.4055 (11.47×) | 125 | 0.5047 (4.12×) |
| 4 | Quadratic | 4,900 | 0.6762 (5.52×) | 4,946 | 0.7054 (5.76×) | 154 | 0.6615 (5.40×) |
| 4 | Two-piece | 4,812 | 0.4962 (4.05×) | 4,847 | 0.5139 (4.20×) | 341 | 0.4065 (3.32×) |
| 4 | Network | 4,858 | 0.4890 (3.99×) | 4,875 | 0.5005 (4.09×) | 267 | 0.4675 (3.82×) |
| 4 | Per-layout | 4,859 | 0.4900 (4.00×) | 4,878 | 0.5026 (4.10×) | 263 | 0.4636 (3.78×) |
| 32 | Uniform | 4,910 | 0.2846 (2.32×) | 4,943 | 0.2963 (2.42×) | 147 | 0.6675 (5.45×) |
| 32 | Quadratic | 4,940 | 0.1580 (1.29×) | 4,972 | 0.1634 (1.33×) | 88 | 0.1927 (1.57×) |
| 32 | Two-piece | 4,940 | 0.1500 (1.22×) | 4,970 | 0.1545 (1.26×) | 90 | 0.1624 (1.33×) |
| 32 | Network | 4,943 | 0.1472 (1.20×) | 4,977 | 0.1528 (1.25×) | 80 | 0.1417 (1.16×) |
| 32 | Per-layout | 4,943 | 0.1481 (1.21×) | 4,974 | 0.1529 (1.25×) | 83 | 0.1784 (1.46×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.0_w0.005.npz)

<a name="separation-20-and-weight-002"></a>

### Separation 2.0 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.02](../figures/posterior_blobs/s2.0_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.02](../figures/posterior_blobs/s2.0_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.02](../figures/posterior_blobs/s2.0_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.670% · 1.4267 (11.65×) | 47.528% · 1.4385 (11.74×) | 2.802% · 0.6678 (5.45×) |
| 4 | Quadratic | 48.962% · 0.7000 (5.71×) | 47.073% · 0.7110 (5.80×) | 3.965% · 0.5708 (4.66×) |
| 4 | Two-piece | 47.567% · 0.5079 (4.15×) | 45.720% · 0.5124 (4.18×) | 6.713% · 0.3943 (3.22×) |
| 4 | Network | 48.402% · 0.5257 (4.29×) | 46.511% · 0.5323 (4.34×) | 5.088% · 0.4733 (3.86×) |
| 4 | Per-layout | 48.470% · 0.5367 (4.38×) | 46.582% · 0.5438 (4.44×) | 4.947% · 0.4878 (3.98×) |
| 32 | Uniform | 49.397% · 0.2977 (2.43×) | 47.492% · 0.3020 (2.47×) | 3.111% · 0.4750 (3.88×) |
| 32 | Quadratic | 49.553% · 0.1629 (1.33×) | 47.635% · 0.1647 (1.34×) | 2.812% · 0.1822 (1.49×) |
| 32 | Two-piece | 49.461% · 0.1533 (1.25×) | 47.579% · 0.1556 (1.27×) | 2.961% · 0.1580 (1.29×) |
| 32 | Network | 49.616% · 0.1540 (1.26×) | 47.661% · 0.1550 (1.27×) | 2.724% · 0.1587 (1.30×) |
| 32 | Per-layout | 49.618% · 0.1548 (1.26×) | 47.661% · 0.1558 (1.27×) | 2.721% · 0.1622 (1.32×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,994 | 1.4260 (11.64×) | 4,731 | 1.4200 (11.59×) | 275 | 0.6561 (5.36×) |
| 4 | Quadratic | 4,875 | 0.6948 (5.67×) | 4,722 | 0.7161 (5.85×) | 403 | 0.5676 (4.63×) |
| 4 | Two-piece | 4,751 | 0.5070 (4.14×) | 4,587 | 0.5155 (4.21×) | 662 | 0.3892 (3.18×) |
| 4 | Network | 4,837 | 0.5250 (4.29×) | 4,661 | 0.5334 (4.35×) | 502 | 0.4754 (3.88×) |
| 4 | Per-layout | 4,844 | 0.5363 (4.38×) | 4,668 | 0.5448 (4.45×) | 488 | 0.4861 (3.97×) |
| 32 | Uniform | 4,940 | 0.2976 (2.43×) | 4,754 | 0.3030 (2.47×) | 306 | 0.4153 (3.39×) |
| 32 | Quadratic | 4,954 | 0.1626 (1.33×) | 4,763 | 0.1646 (1.34×) | 283 | 0.1845 (1.51×) |
| 32 | Two-piece | 4,947 | 0.1535 (1.25×) | 4,757 | 0.1554 (1.27×) | 296 | 0.1567 (1.28×) |
| 32 | Network | 4,961 | 0.1539 (1.26×) | 4,767 | 0.1553 (1.27×) | 272 | 0.1606 (1.31×) |
| 32 | Per-layout | 4,961 | 0.1546 (1.26×) | 4,767 | 0.1560 (1.27×) | 272 | 0.1643 (1.34×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.0_w0.02.npz)

<a name="separation-20-and-weight-005"></a>

### Separation 2.0 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.05](../figures/posterior_blobs/s2.0_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.05](../figures/posterior_blobs/s2.0_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.05](../figures/posterior_blobs/s2.0_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.973% · 1.3740 (11.22×) | 47.948% · 1.4238 (11.62×) | 6.078% · 1.1011 (8.99×) |
| 4 | Quadratic | 45.219% · 0.6698 (5.47×) | 47.188% · 0.7094 (5.79×) | 7.593% · 0.6662 (5.44×) |
| 4 | Two-piece | 44.163% · 0.4871 (3.98×) | 45.695% · 0.5094 (4.16×) | 10.142% · 0.4200 (3.43×) |
| 4 | Network | 44.894% · 0.5212 (4.25×) | 46.666% · 0.5499 (4.49×) | 8.440% · 0.5367 (4.38×) |
| 4 | Per-layout | 44.929% · 0.5294 (4.32×) | 46.720% · 0.5589 (4.56×) | 8.351% · 0.5485 (4.48×) |
| 32 | Uniform | 45.746% · 0.2850 (2.33×) | 47.583% · 0.3008 (2.46×) | 6.671% · 0.4897 (4.00×) |
| 32 | Quadratic | 46.092% · 0.1564 (1.28×) | 47.817% · 0.1622 (1.32×) | 6.091% · 0.1873 (1.53×) |
| 32 | Two-piece | 46.057% · 0.1478 (1.21×) | 47.800% · 0.1538 (1.26×) | 6.143% · 0.1548 (1.26×) |
| 32 | Network | 46.138% · 0.1486 (1.21×) | 47.847% · 0.1540 (1.26×) | 6.015% · 0.1738 (1.42×) |
| 32 | Per-layout | 46.140% · 0.1498 (1.22×) | 47.847% · 0.1551 (1.27×) | 6.013% · 0.1776 (1.45×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,610 | 1.3570 (11.08×) | 4,793 | 1.4071 (11.49×) | 597 | 1.1584 (9.46×) |
| 4 | Quadratic | 4,512 | 0.6625 (5.41×) | 4,720 | 0.7065 (5.77×) | 768 | 0.6630 (5.41×) |
| 4 | Two-piece | 4,410 | 0.4844 (3.95×) | 4,569 | 0.5079 (4.15×) | 1,021 | 0.4243 (3.46×) |
| 4 | Network | 4,481 | 0.5172 (4.22×) | 4,667 | 0.5518 (4.50×) | 852 | 0.5526 (4.51×) |
| 4 | Per-layout | 4,484 | 0.5259 (4.29×) | 4,675 | 0.5619 (4.59×) | 841 | 0.5618 (4.59×) |
| 32 | Uniform | 4,565 | 0.2823 (2.30×) | 4,770 | 0.3026 (2.47×) | 665 | 0.4651 (3.80×) |
| 32 | Quadratic | 4,607 | 0.1559 (1.27×) | 4,781 | 0.1620 (1.32×) | 612 | 0.1919 (1.57×) |
| 32 | Two-piece | 4,605 | 0.1477 (1.21×) | 4,780 | 0.1538 (1.26×) | 615 | 0.1561 (1.27×) |
| 32 | Network | 4,613 | 0.1484 (1.21×) | 4,784 | 0.1538 (1.26×) | 603 | 0.1768 (1.44×) |
| 32 | Per-layout | 4,614 | 0.1497 (1.22×) | 4,784 | 0.1549 (1.26×) | 602 | 0.1794 (1.46×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.0_w0.05.npz)

<a name="separation-20-and-weight-01"></a>

### Separation 2.0 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.1](../figures/posterior_blobs/s2.0_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.1](../figures/posterior_blobs/s2.0_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.1](../figures/posterior_blobs/s2.0_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.356% · 1.4264 (11.64×) | 44.969% · 1.4079 (11.49×) | 9.675% · 1.1765 (9.60×) |
| 4 | Quadratic | 44.267% · 0.7062 (5.76×) | 44.067% · 0.6994 (5.71×) | 11.665% · 0.6621 (5.40×) |
| 4 | Two-piece | 42.908% · 0.5055 (4.13×) | 42.957% · 0.5054 (4.13×) | 14.135% · 0.4244 (3.46×) |
| 4 | Network | 43.806% · 0.5589 (4.56×) | 43.708% · 0.5553 (4.53×) | 12.486% · 0.5404 (4.41×) |
| 4 | Per-layout | 43.887% · 0.5743 (4.69×) | 43.771% · 0.5703 (4.66×) | 12.342% · 0.5588 (4.56×) |
| 32 | Uniform | 44.570% · 0.3026 (2.47×) | 44.488% · 0.3037 (2.48×) | 10.942% · 0.4255 (3.47×) |
| 32 | Quadratic | 44.837% · 0.1630 (1.33×) | 44.781% · 0.1638 (1.34×) | 10.382% · 0.1781 (1.45×) |
| 32 | Two-piece | 44.763% · 0.1530 (1.25×) | 44.736% · 0.1537 (1.25×) | 10.501% · 0.1551 (1.27×) |
| 32 | Network | 44.889% · 0.1551 (1.27×) | 44.823% · 0.1555 (1.27×) | 10.289% · 0.1646 (1.34×) |
| 32 | Per-layout | 44.893% · 0.1584 (1.29×) | 44.824% · 0.1589 (1.30×) | 10.283% · 0.1716 (1.40×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,524 | 1.3990 (11.42×) | 4,490 | 1.3818 (11.28×) | 986 | 1.1572 (9.45×) |
| 4 | Quadratic | 4,450 | 0.7093 (5.79×) | 4,387 | 0.6912 (5.64×) | 1,163 | 0.6639 (5.42×) |
| 4 | Two-piece | 4,306 | 0.5087 (4.15×) | 4,302 | 0.5071 (4.14×) | 1,392 | 0.4161 (3.40×) |
| 4 | Network | 4,392 | 0.5620 (4.59×) | 4,369 | 0.5566 (4.54×) | 1,239 | 0.5348 (4.37×) |
| 4 | Per-layout | 4,400 | 0.5762 (4.70×) | 4,373 | 0.5685 (4.64×) | 1,227 | 0.5564 (4.54×) |
| 32 | Uniform | 4,446 | 0.3011 (2.46×) | 4,457 | 0.3055 (2.49×) | 1,097 | 0.4068 (3.32×) |
| 32 | Quadratic | 4,483 | 0.1628 (1.33×) | 4,479 | 0.1639 (1.34×) | 1,038 | 0.1768 (1.44×) |
| 32 | Two-piece | 4,476 | 0.1529 (1.25×) | 4,474 | 0.1538 (1.26×) | 1,050 | 0.1547 (1.26×) |
| 32 | Network | 4,486 | 0.1545 (1.26×) | 4,485 | 0.1562 (1.27×) | 1,029 | 0.1648 (1.34×) |
| 32 | Per-layout | 4,486 | 0.1578 (1.29×) | 4,485 | 0.1595 (1.30×) | 1,029 | 0.1723 (1.41×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.0_w0.1.npz)

<a name="separation-20-and-weight-02"></a>

### Separation 2.0 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.2](../figures/posterior_blobs/s2.0_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.2](../figures/posterior_blobs/s2.0_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.2](../figures/posterior_blobs/s2.0_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.390% · 1.3522 (11.04×) | 40.529% · 1.4156 (11.56×) | 20.081% · 1.3110 (10.70×) |
| 4 | Quadratic | 38.855% · 0.6634 (5.42×) | 40.146% · 0.7109 (5.80×) | 20.999% · 0.6877 (5.61×) |
| 4 | Two-piece | 38.470% · 0.4783 (3.90×) | 39.490% · 0.5080 (4.15×) | 22.040% · 0.4411 (3.60×) |
| 4 | Network | 38.780% · 0.5344 (4.36×) | 39.994% · 0.5734 (4.68×) | 21.226% · 0.5568 (4.55×) |
| 4 | Per-layout | 38.779% · 0.5360 (4.38×) | 39.988% · 0.5748 (4.69×) | 21.233% · 0.5591 (4.56×) |
| 32 | Uniform | 39.043% · 0.2876 (2.35×) | 40.300% · 0.3165 (2.58×) | 20.657% · 0.3819 (3.12×) |
| 32 | Quadratic | 39.392% · 0.1553 (1.27×) | 40.484% · 0.1674 (1.37×) | 20.124% · 0.1743 (1.42×) |
| 32 | Two-piece | 39.373% · 0.1458 (1.19×) | 40.417% · 0.1559 (1.27×) | 20.210% · 0.1563 (1.28×) |
| 32 | Network | 39.419% · 0.1473 (1.20×) | 40.555% · 0.1593 (1.30×) | 20.025% · 0.1627 (1.33×) |
| 32 | Per-layout | 39.412% · 0.1560 (1.27×) | 40.549% · 0.1689 (1.38×) | 20.039% · 0.1770 (1.44×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,915 | 1.3432 (10.96×) | 4,090 | 1.4131 (11.54×) | 1,995 | 1.2937 (10.56×) |
| 4 | Quadratic | 3,872 | 0.6547 (5.34×) | 4,043 | 0.7159 (5.84×) | 2,085 | 0.6831 (5.58×) |
| 4 | Two-piece | 3,856 | 0.4788 (3.91×) | 3,949 | 0.5060 (4.13×) | 2,195 | 0.4329 (3.53×) |
| 4 | Network | 3,871 | 0.5327 (4.35×) | 4,014 | 0.5781 (4.72×) | 2,115 | 0.5611 (4.58×) |
| 4 | Per-layout | 3,873 | 0.5342 (4.36×) | 4,009 | 0.5770 (4.71×) | 2,118 | 0.5646 (4.61×) |
| 32 | Uniform | 3,906 | 0.2897 (2.37×) | 4,038 | 0.3173 (2.59×) | 2,056 | 0.3741 (3.05×) |
| 32 | Quadratic | 3,938 | 0.1551 (1.27×) | 4,049 | 0.1675 (1.37×) | 2,013 | 0.1743 (1.42×) |
| 32 | Two-piece | 3,936 | 0.1456 (1.19×) | 4,043 | 0.1562 (1.28×) | 2,021 | 0.1562 (1.27×) |
| 32 | Network | 3,942 | 0.1474 (1.20×) | 4,052 | 0.1586 (1.29×) | 2,006 | 0.1645 (1.34×) |
| 32 | Per-layout | 3,941 | 0.1560 (1.27×) | 4,054 | 0.1688 (1.38×) | 2,005 | 0.1773 (1.45×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.0_w0.2.npz)

<a name="separation-24-and-weight-0005"></a>

### Separation 2.4 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.005](../figures/posterior_blobs/s2.4_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.005](../figures/posterior_blobs/s2.4_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.005](../figures/posterior_blobs/s2.4_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.307% · 1.4755 (12.04×) | 50.065% · 1.4717 (12.01×) | 0.628% · 0.6567 (5.36×) |
| 4 | Quadratic | 48.817% · 0.7157 (5.84×) | 49.650% · 0.7184 (5.86×) | 1.533% · 0.7322 (5.98×) |
| 4 | Two-piece | 47.969% · 0.5276 (4.31×) | 48.628% · 0.5259 (4.29×) | 3.403% · 0.4327 (3.53×) |
| 4 | Network | 48.527% · 0.5422 (4.43×) | 49.316% · 0.5425 (4.43×) | 2.157% · 0.5873 (4.79×) |
| 4 | Per-layout | 48.549% · 0.5484 (4.48×) | 49.339% · 0.5487 (4.48×) | 2.111% · 0.6012 (4.91×) |
| 32 | Uniform | 48.758% · 0.2777 (2.27×) | 49.667% · 0.2791 (2.28×) | 1.575% · 2.0043 (16.36×) |
| 32 | Quadratic | 49.209% · 0.1611 (1.31×) | 50.150% · 0.1620 (1.32×) | 0.641% · 0.1904 (1.55×) |
| 32 | Two-piece | 49.180% · 0.1538 (1.26×) | 50.100% · 0.1544 (1.26×) | 0.720% · 0.1710 (1.40×) |
| 32 | Network | 49.230% · 0.1560 (1.27×) | 50.150% · 0.1564 (1.28×) | 0.620% · 0.1836 (1.50×) |
| 32 | Per-layout | 49.230% · 0.1572 (1.28×) | 50.150% · 0.1577 (1.29×) | 0.620% · 0.1978 (1.62×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,940 | 1.4606 (11.92×) | 5,001 | 1.4471 (11.81×) | 59 | 0.6928 (5.66×) |
| 4 | Quadratic | 4,881 | 0.7120 (5.81×) | 4,970 | 0.7147 (5.83×) | 149 | 0.7265 (5.93×) |
| 4 | Two-piece | 4,793 | 0.5253 (4.29×) | 4,861 | 0.5232 (4.27×) | 346 | 0.4401 (3.59×) |
| 4 | Network | 4,852 | 0.5415 (4.42×) | 4,929 | 0.5397 (4.41×) | 219 | 0.6128 (5.00×) |
| 4 | Per-layout | 4,853 | 0.5468 (4.46×) | 4,932 | 0.5462 (4.46×) | 215 | 0.6254 (5.11×) |
| 32 | Uniform | 4,875 | 0.2772 (2.26×) | 4,956 | 0.2775 (2.27×) | 169 | 1.1443 (9.34×) |
| 32 | Quadratic | 4,921 | 0.1611 (1.32×) | 5,015 | 0.1620 (1.32×) | 64 | 0.1854 (1.51×) |
| 32 | Two-piece | 4,918 | 0.1538 (1.26×) | 5,010 | 0.1543 (1.26×) | 72 | 0.1689 (1.38×) |
| 32 | Network | 4,923 | 0.1560 (1.27×) | 5,015 | 0.1563 (1.28×) | 62 | 0.1843 (1.50×) |
| 32 | Per-layout | 4,923 | 0.1573 (1.28×) | 5,015 | 0.1576 (1.29×) | 62 | 0.1979 (1.62×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.4_w0.005.npz)

<a name="separation-24-and-weight-002"></a>

### Separation 2.4 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.02](../figures/posterior_blobs/s2.4_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.02](../figures/posterior_blobs/s2.4_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.02](../figures/posterior_blobs/s2.4_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 50.372% · 1.4734 (12.03×) | 47.536% · 1.4654 (11.96×) | 2.092% · 0.9782 (7.99×) |
| 4 | Quadratic | 49.606% · 0.7177 (5.86×) | 46.432% · 0.6969 (5.69×) | 3.962% · 0.6851 (5.59×) |
| 4 | Two-piece | 48.408% · 0.5201 (4.25×) | 45.428% · 0.5132 (4.19×) | 6.164% · 0.4204 (3.43×) |
| 4 | Network | 49.352% · 0.5853 (4.78×) | 46.252% · 0.5715 (4.67×) | 4.396% · 0.6070 (4.95×) |
| 4 | Per-layout | 49.354% · 0.5863 (4.79×) | 46.253% · 0.5724 (4.67×) | 4.393% · 0.6095 (4.98×) |
| 32 | Uniform | 49.944% · 0.2807 (2.29×) | 46.978% · 0.2812 (2.30×) | 3.078% · 0.7111 (5.80×) |
| 32 | Quadratic | 50.223% · 0.1590 (1.30×) | 47.310% · 0.1590 (1.30×) | 2.467% · 0.1753 (1.43×) |
| 32 | Two-piece | 50.169% · 0.1521 (1.24×) | 47.250% · 0.1520 (1.24×) | 2.581% · 0.1522 (1.24×) |
| 32 | Network | 50.270% · 0.1578 (1.29×) | 47.317% · 0.1574 (1.28×) | 2.413% · 0.1647 (1.34×) |
| 32 | Per-layout | 50.270% · 0.1591 (1.30×) | 47.312% · 0.1584 (1.29×) | 2.418% · 0.1723 (1.41×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 5,026 | 1.4561 (11.89×) | 4,752 | 1.4590 (11.91×) | 222 | 0.9944 (8.12×) |
| 4 | Quadratic | 4,960 | 0.7138 (5.83×) | 4,642 | 0.6933 (5.66×) | 398 | 0.6758 (5.52×) |
| 4 | Two-piece | 4,844 | 0.5212 (4.25×) | 4,536 | 0.5087 (4.15×) | 620 | 0.4340 (3.54×) |
| 4 | Network | 4,924 | 0.5796 (4.73×) | 4,639 | 0.5772 (4.71×) | 437 | 0.6055 (4.94×) |
| 4 | Per-layout | 4,924 | 0.5805 (4.74×) | 4,639 | 0.5792 (4.73×) | 437 | 0.6099 (4.98×) |
| 32 | Uniform | 4,995 | 0.2810 (2.29×) | 4,692 | 0.2802 (2.29×) | 313 | 0.6140 (5.01×) |
| 32 | Quadratic | 5,023 | 0.1592 (1.30×) | 4,731 | 0.1590 (1.30×) | 246 | 0.1709 (1.40×) |
| 32 | Two-piece | 5,017 | 0.1521 (1.24×) | 4,725 | 0.1520 (1.24×) | 258 | 0.1513 (1.24×) |
| 32 | Network | 5,027 | 0.1578 (1.29×) | 4,731 | 0.1571 (1.28×) | 242 | 0.1689 (1.38×) |
| 32 | Per-layout | 5,027 | 0.1591 (1.30×) | 4,731 | 0.1584 (1.29×) | 242 | 0.1728 (1.41×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.4_w0.02.npz)

<a name="separation-24-and-weight-005"></a>

### Separation 2.4 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.05](../figures/posterior_blobs/s2.4_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.05](../figures/posterior_blobs/s2.4_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.05](../figures/posterior_blobs/s2.4_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.784% · 1.4791 (12.07×) | 47.557% · 1.4589 (11.91×) | 4.659% · 1.2428 (10.15×) |
| 4 | Quadratic | 46.507% · 0.7113 (5.81×) | 46.434% · 0.7007 (5.72×) | 7.059% · 0.7184 (5.86×) |
| 4 | Two-piece | 45.167% · 0.5145 (4.20×) | 45.244% · 0.5073 (4.14×) | 9.588% · 0.4430 (3.62×) |
| 4 | Network | 46.309% · 0.6101 (4.98×) | 46.254% · 0.5999 (4.90×) | 7.437% · 0.6629 (5.41×) |
| 4 | Per-layout | 46.407% · 0.6365 (5.20×) | 46.339% · 0.6261 (5.11×) | 7.254% · 0.6982 (5.70×) |
| 32 | Uniform | 47.204% · 0.2867 (2.34×) | 46.952% · 0.2795 (2.28×) | 5.844% · 0.5762 (4.70×) |
| 32 | Quadratic | 47.459% · 0.1596 (1.30×) | 47.313% · 0.1585 (1.29×) | 5.228% · 0.1877 (1.53×) |
| 32 | Two-piece | 47.380% · 0.1519 (1.24×) | 47.203% · 0.1503 (1.23×) | 5.417% · 0.1670 (1.36×) |
| 32 | Network | 47.485% · 0.1598 (1.30×) | 47.349% · 0.1587 (1.30×) | 5.166% · 0.1862 (1.52×) |
| 32 | Per-layout | 47.491% · 0.1611 (1.32×) | 47.350% · 0.1599 (1.31×) | 5.159% · 0.1868 (1.52×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,777 | 1.4550 (11.88×) | 4,770 | 1.4458 (11.80×) | 453 | 1.2211 (9.97×) |
| 4 | Quadratic | 4,660 | 0.7130 (5.82×) | 4,639 | 0.6978 (5.70×) | 701 | 0.6987 (5.70×) |
| 4 | Two-piece | 4,525 | 0.5162 (4.21×) | 4,523 | 0.5049 (4.12×) | 952 | 0.4296 (3.51×) |
| 4 | Network | 4,643 | 0.6139 (5.01×) | 4,620 | 0.5957 (4.86×) | 737 | 0.6399 (5.22×) |
| 4 | Per-layout | 4,655 | 0.6416 (5.24×) | 4,635 | 0.6252 (5.10×) | 710 | 0.6693 (5.46×) |
| 32 | Uniform | 4,721 | 0.2865 (2.34×) | 4,696 | 0.2797 (2.28×) | 583 | 0.5117 (4.18×) |
| 32 | Quadratic | 4,745 | 0.1594 (1.30×) | 4,731 | 0.1584 (1.29×) | 524 | 0.1892 (1.54×) |
| 32 | Two-piece | 4,738 | 0.1519 (1.24×) | 4,720 | 0.1502 (1.23×) | 542 | 0.1668 (1.36×) |
| 32 | Network | 4,750 | 0.1603 (1.31×) | 4,735 | 0.1588 (1.30×) | 515 | 0.1818 (1.48×) |
| 32 | Per-layout | 4,751 | 0.1617 (1.32×) | 4,735 | 0.1599 (1.31×) | 514 | 0.1819 (1.49×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.4_w0.05.npz)

<a name="separation-24-and-weight-01"></a>

### Separation 2.4 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.1](../figures/posterior_blobs/s2.4_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.1](../figures/posterior_blobs/s2.4_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.1](../figures/posterior_blobs/s2.4_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.146% · 1.4562 (11.89×) | 45.022% · 1.4755 (12.05×) | 10.832% · 1.3770 (11.24×) |
| 4 | Quadratic | 42.990% · 0.7002 (5.72×) | 44.002% · 0.7230 (5.90×) | 13.008% · 0.7523 (6.14×) |
| 4 | Two-piece | 42.119% · 0.5088 (4.15×) | 42.920% · 0.5212 (4.26×) | 14.960% · 0.4599 (3.75×) |
| 4 | Network | 42.896% · 0.6170 (5.04×) | 43.910% · 0.6391 (5.22×) | 13.194% · 0.6915 (5.64×) |
| 4 | Per-layout | 42.920% · 0.6284 (5.13×) | 43.934% · 0.6505 (5.31×) | 13.146% · 0.7082 (5.78×) |
| 32 | Uniform | 43.620% · 0.2839 (2.32×) | 44.747% · 0.2967 (2.42×) | 11.633% · 0.4869 (3.97×) |
| 32 | Quadratic | 44.020% · 0.1584 (1.29×) | 45.071% · 0.1627 (1.33×) | 10.909% · 0.1808 (1.48×) |
| 32 | Two-piece | 43.910% · 0.1497 (1.22×) | 45.020% · 0.1547 (1.26×) | 11.070% · 0.1595 (1.30×) |
| 32 | Network | 44.050% · 0.1589 (1.30×) | 45.108% · 0.1635 (1.33×) | 10.843% · 0.1806 (1.47×) |
| 32 | Per-layout | 44.049% · 0.1722 (1.41×) | 45.113% · 0.1773 (1.45×) | 10.839% · 0.2058 (1.68×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,410 | 1.4200 (11.59×) | 4,526 | 1.4631 (11.94×) | 1,064 | 1.3229 (10.80×) |
| 4 | Quadratic | 4,312 | 0.7036 (5.74×) | 4,378 | 0.7104 (5.80×) | 1,310 | 0.7323 (5.98×) |
| 4 | Two-piece | 4,213 | 0.5083 (4.15×) | 4,285 | 0.5166 (4.22×) | 1,502 | 0.4585 (3.74×) |
| 4 | Network | 4,290 | 0.6178 (5.04×) | 4,376 | 0.6333 (5.17×) | 1,334 | 0.6845 (5.59×) |
| 4 | Per-layout | 4,294 | 0.6294 (5.14×) | 4,380 | 0.6452 (5.27×) | 1,326 | 0.6971 (5.69×) |
| 32 | Uniform | 4,358 | 0.2821 (2.30×) | 4,476 | 0.2960 (2.42×) | 1,166 | 0.4627 (3.78×) |
| 32 | Quadratic | 4,402 | 0.1583 (1.29×) | 4,507 | 0.1624 (1.33×) | 1,091 | 0.1800 (1.47×) |
| 32 | Two-piece | 4,392 | 0.1501 (1.22×) | 4,502 | 0.1545 (1.26×) | 1,106 | 0.1583 (1.29×) |
| 32 | Network | 4,405 | 0.1589 (1.30×) | 4,511 | 0.1634 (1.33×) | 1,084 | 0.1797 (1.47×) |
| 32 | Per-layout | 4,405 | 0.1721 (1.41×) | 4,512 | 0.1773 (1.45×) | 1,083 | 0.2035 (1.66×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.4_w0.1.npz)

<a name="separation-24-and-weight-02"></a>

### Separation 2.4 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.2](../figures/posterior_blobs/s2.4_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.2](../figures/posterior_blobs/s2.4_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.2](../figures/posterior_blobs/s2.4_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 40.155% · 1.4803 (12.08×) | 39.570% · 1.4715 (12.01×) | 20.275% · 1.3921 (11.36×) |
| 4 | Quadratic | 39.381% · 0.7144 (5.83×) | 39.111% · 0.7191 (5.87×) | 21.509% · 0.7077 (5.78×) |
| 4 | Two-piece | 38.907% · 0.5174 (4.22×) | 38.647% · 0.5180 (4.23×) | 22.446% · 0.4520 (3.69×) |
| 4 | Network | 39.377% · 0.6440 (5.26×) | 39.101% · 0.6473 (5.28×) | 21.521% · 0.6507 (5.31×) |
| 4 | Per-layout | 39.377% · 0.6431 (5.25×) | 39.100% · 0.6463 (5.28×) | 21.522% · 0.6495 (5.30×) |
| 32 | Uniform | 39.745% · 0.2968 (2.42×) | 39.444% · 0.2987 (2.44×) | 20.811% · 0.3693 (3.01×) |
| 32 | Quadratic | 39.939% · 0.1615 (1.32×) | 39.568% · 0.1606 (1.31×) | 20.492% · 0.1692 (1.38×) |
| 32 | Two-piece | 39.900% · 0.1530 (1.25×) | 39.547% · 0.1526 (1.25×) | 20.553% · 0.1517 (1.24×) |
| 32 | Network | 39.961% · 0.1617 (1.32×) | 39.608% · 0.1613 (1.32×) | 20.430% · 0.1688 (1.38×) |
| 32 | Per-layout | 39.961% · 0.1672 (1.37×) | 39.606% · 0.1667 (1.36×) | 20.433% · 0.1766 (1.44×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,032 | 1.4741 (12.03×) | 3,964 | 1.4586 (11.91×) | 2,004 | 1.3872 (11.32×) |
| 4 | Quadratic | 3,959 | 0.7232 (5.90×) | 3,906 | 0.7145 (5.83×) | 2,135 | 0.6936 (5.66×) |
| 4 | Two-piece | 3,894 | 0.5177 (4.23×) | 3,867 | 0.5169 (4.22×) | 2,239 | 0.4469 (3.65×) |
| 4 | Network | 3,961 | 0.6566 (5.36×) | 3,914 | 0.6474 (5.28×) | 2,125 | 0.6349 (5.18×) |
| 4 | Per-layout | 3,963 | 0.6568 (5.36×) | 3,910 | 0.6440 (5.26×) | 2,127 | 0.6345 (5.18×) |
| 32 | Uniform | 3,975 | 0.2969 (2.42×) | 3,949 | 0.3000 (2.45×) | 2,076 | 0.3580 (2.92×) |
| 32 | Quadratic | 3,994 | 0.1616 (1.32×) | 3,957 | 0.1606 (1.31×) | 2,049 | 0.1686 (1.38×) |
| 32 | Two-piece | 3,990 | 0.1530 (1.25×) | 3,954 | 0.1522 (1.24×) | 2,056 | 0.1520 (1.24×) |
| 32 | Network | 3,997 | 0.1620 (1.32×) | 3,961 | 0.1614 (1.32×) | 2,042 | 0.1682 (1.37×) |
| 32 | Per-layout | 3,997 | 0.1676 (1.37×) | 3,960 | 0.1666 (1.36×) | 2,043 | 0.1765 (1.44×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s2.4_w0.2.npz)

<a name="separation-32-and-weight-0005"></a>

### Separation 3.2 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.005](../figures/posterior_blobs/s3.2_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.005](../figures/posterior_blobs/s3.2_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.005](../figures/posterior_blobs/s3.2_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 50.425% · 1.5526 (12.67×) | 49.164% · 1.5683 (12.80×) | 0.411% · 0.8182 (6.68×) |
| 4 | Quadratic | 49.617% · 0.7161 (5.85×) | 48.452% · 0.7336 (5.99×) | 1.931% · 1.1824 (9.65×) |
| 4 | Two-piece | 49.118% · 0.5547 (4.53×) | 47.813% · 0.5581 (4.56×) | 3.069% · 0.5371 (4.38×) |
| 4 | Network | 49.650% · 0.6538 (5.34×) | 48.455% · 0.6673 (5.45×) | 1.895% · 1.2501 (10.20×) |
| 4 | Per-layout | 49.639% · 0.6667 (5.44×) | 48.445% · 0.6810 (5.56×) | 1.916% · 1.3930 (11.37×) |
| 32 | Uniform | 50.155% · 0.2723 (2.22×) | 49.075% · 0.2782 (2.27×) | 0.770% · 1.3009 (10.62×) |
| 32 | Quadratic | 50.240% · 0.1577 (1.29×) | 49.210% · 0.1612 (1.32×) | 0.550% · 0.1576 (1.29×) |
| 32 | Two-piece | 50.170% · 0.1515 (1.24×) | 49.120% · 0.1549 (1.26×) | 0.710% · 0.2141 (1.75×) |
| 32 | Network | 50.250% · 0.1791 (1.46×) | 49.210% · 0.1828 (1.49×) | 0.540% · 0.1965 (1.60×) |
| 32 | Per-layout | 50.210% · 0.1566 (1.28×) | 49.190% · 0.1601 (1.31×) | 0.600% · 0.1831 (1.49×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 5,050 | 1.5456 (12.62×) | 4,913 | 1.5465 (12.62×) | 37 | 0.7203 (5.88×) |
| 4 | Quadratic | 4,951 | 0.7070 (5.77×) | 4,846 | 0.7310 (5.97×) | 203 | 0.8798 (7.18×) |
| 4 | Two-piece | 4,911 | 0.5534 (4.52×) | 4,781 | 0.5554 (4.53×) | 308 | 0.4690 (3.83×) |
| 4 | Network | 4,963 | 0.6500 (5.31×) | 4,840 | 0.6621 (5.40×) | 197 | 0.9833 (8.03×) |
| 4 | Per-layout | 4,961 | 0.6631 (5.41×) | 4,842 | 0.6774 (5.53×) | 197 | 1.1041 (9.01×) |
| 32 | Uniform | 5,019 | 0.2737 (2.23×) | 4,905 | 0.2769 (2.26×) | 76 | 0.9946 (8.12×) |
| 32 | Quadratic | 5,024 | 0.1577 (1.29×) | 4,921 | 0.1612 (1.32×) | 55 | 0.1533 (1.25×) |
| 32 | Two-piece | 5,017 | 0.1515 (1.24×) | 4,912 | 0.1548 (1.26×) | 71 | 0.2004 (1.64×) |
| 32 | Network | 5,025 | 0.1791 (1.46×) | 4,921 | 0.1827 (1.49×) | 54 | 0.1936 (1.58×) |
| 32 | Per-layout | 5,021 | 0.1566 (1.28×) | 4,919 | 0.1601 (1.31×) | 60 | 0.1808 (1.48×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.2_w0.005.npz)

<a name="separation-32-and-weight-002"></a>

### Separation 3.2 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.02](../figures/posterior_blobs/s3.2_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.02](../figures/posterior_blobs/s3.2_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.02](../figures/posterior_blobs/s3.2_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.532% · 1.6126 (13.16×) | 48.432% · 1.5924 (13.00×) | 2.037% · 1.5464 (12.62×) |
| 4 | Quadratic | 48.395% · 0.7476 (6.10×) | 47.227% · 0.7360 (6.01×) | 4.378% · 1.1214 (9.15×) |
| 4 | Two-piece | 47.612% · 0.5687 (4.64×) | 46.455% · 0.5601 (4.57×) | 5.933% · 0.5902 (4.82×) |
| 4 | Network | 48.494% · 0.7637 (6.23×) | 47.322% · 0.7513 (6.13×) | 4.183% · 1.3092 (10.69×) |
| 4 | Per-layout | 48.505% · 0.7701 (6.29×) | 47.332% · 0.7575 (6.18×) | 4.163% · 1.3205 (10.78×) |
| 32 | Uniform | 49.302% · 0.2842 (2.32×) | 48.262% · 0.2842 (2.32×) | 2.436% · 0.6154 (5.02×) |
| 32 | Quadratic | 49.360% · 0.1628 (1.33×) | 48.360% · 0.1633 (1.33×) | 2.280% · 0.1860 (1.52×) |
| 32 | Two-piece | 49.310% · 0.1574 (1.29×) | 48.300% · 0.1573 (1.28×) | 2.390% · 0.1688 (1.38×) |
| 32 | Network | 49.360% · 0.1900 (1.55×) | 48.361% · 0.1903 (1.55×) | 2.279% · 0.2722 (2.22×) |
| 32 | Per-layout | 49.360% · 0.1787 (1.46×) | 48.389% · 0.1805 (1.47×) | 2.251% · 0.2032 (1.66×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,946 | 1.5874 (12.96×) | 4,842 | 1.5767 (12.87×) | 212 | 1.3881 (11.33×) |
| 4 | Quadratic | 4,828 | 0.7369 (6.02×) | 4,722 | 0.7363 (6.01×) | 450 | 1.0092 (8.24×) |
| 4 | Two-piece | 4,760 | 0.5656 (4.62×) | 4,648 | 0.5598 (4.57×) | 592 | 0.5353 (4.37×) |
| 4 | Network | 4,835 | 0.7512 (6.13×) | 4,737 | 0.7552 (6.16×) | 428 | 1.1526 (9.41×) |
| 4 | Per-layout | 4,838 | 0.7584 (6.19×) | 4,739 | 0.7624 (6.22×) | 423 | 1.1611 (9.48×) |
| 32 | Uniform | 4,930 | 0.2841 (2.32×) | 4,826 | 0.2839 (2.32×) | 244 | 0.5785 (4.72×) |
| 32 | Quadratic | 4,936 | 0.1628 (1.33×) | 4,836 | 0.1633 (1.33×) | 228 | 0.1831 (1.49×) |
| 32 | Two-piece | 4,931 | 0.1574 (1.29×) | 4,830 | 0.1573 (1.28×) | 239 | 0.1661 (1.36×) |
| 32 | Network | 4,936 | 0.1900 (1.55×) | 4,836 | 0.1903 (1.55×) | 228 | 0.2677 (2.18×) |
| 32 | Per-layout | 4,936 | 0.1787 (1.46×) | 4,839 | 0.1805 (1.47×) | 225 | 0.2007 (1.64×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.2_w0.02.npz)

<a name="separation-32-and-weight-005"></a>

### Separation 3.2 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.05](../figures/posterior_blobs/s3.2_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.05](../figures/posterior_blobs/s3.2_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.05](../figures/posterior_blobs/s3.2_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.755% · 1.5703 (12.82×) | 47.002% · 1.5771 (12.87×) | 5.244% · 1.6200 (13.22×) |
| 4 | Quadratic | 46.572% · 0.7259 (5.93×) | 45.985% · 0.7340 (5.99×) | 7.444% · 0.9510 (7.76×) |
| 4 | Two-piece | 45.946% · 0.5539 (4.52×) | 45.283% · 0.5563 (4.54×) | 8.771% · 0.5400 (4.41×) |
| 4 | Network | 46.741% · 0.7865 (6.42×) | 46.154% · 0.7969 (6.51×) | 7.105% · 1.0896 (8.90×) |
| 4 | Per-layout | 46.751% · 0.7945 (6.49×) | 46.165% · 0.8051 (6.57×) | 7.084% · 1.1018 (8.99×) |
| 32 | Uniform | 47.616% · 0.2800 (2.29×) | 46.836% · 0.2789 (2.28×) | 5.548% · 0.4305 (3.51×) |
| 32 | Quadratic | 47.700% · 0.1591 (1.30×) | 46.880% · 0.1585 (1.29×) | 5.420% · 0.1733 (1.41×) |
| 32 | Two-piece | 47.590% · 0.1527 (1.25×) | 46.820% · 0.1530 (1.25×) | 5.590% · 0.1614 (1.32×) |
| 32 | Network | 47.739% · 0.1888 (1.54×) | 46.934% · 0.1883 (1.54×) | 5.327% · 0.2031 (1.66×) |
| 32 | Per-layout | 47.738% · 0.1915 (1.56×) | 46.933% · 0.1910 (1.56×) | 5.329% · 0.2076 (1.69×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,768 | 1.5387 (12.56×) | 4,712 | 1.5673 (12.79×) | 520 | 1.5037 (12.28×) |
| 4 | Quadratic | 4,656 | 0.7209 (5.88×) | 4,604 | 0.7346 (6.00×) | 740 | 0.8856 (7.23×) |
| 4 | Two-piece | 4,591 | 0.5487 (4.48×) | 4,528 | 0.5539 (4.52×) | 881 | 0.5221 (4.26×) |
| 4 | Network | 4,671 | 0.7810 (6.38×) | 4,619 | 0.7949 (6.49×) | 710 | 1.0159 (8.29×) |
| 4 | Per-layout | 4,670 | 0.7870 (6.42×) | 4,621 | 0.8045 (6.57×) | 709 | 1.0261 (8.38×) |
| 32 | Uniform | 4,762 | 0.2796 (2.28×) | 4,684 | 0.2790 (2.28×) | 554 | 0.4138 (3.38×) |
| 32 | Quadratic | 4,770 | 0.1589 (1.30×) | 4,688 | 0.1585 (1.29×) | 542 | 0.1725 (1.41×) |
| 32 | Two-piece | 4,759 | 0.1525 (1.24×) | 4,682 | 0.1530 (1.25×) | 559 | 0.1601 (1.31×) |
| 32 | Network | 4,774 | 0.1887 (1.54×) | 4,694 | 0.1887 (1.54×) | 532 | 0.1989 (1.62×) |
| 32 | Per-layout | 4,774 | 0.1913 (1.56×) | 4,694 | 0.1914 (1.56×) | 532 | 0.2028 (1.66×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.2_w0.05.npz)

<a name="separation-32-and-weight-01"></a>

### Separation 3.2 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.1](../figures/posterior_blobs/s3.2_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.1](../figures/posterior_blobs/s3.2_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.1](../figures/posterior_blobs/s3.2_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.264% · 1.5765 (12.87×) | 44.968% · 1.5778 (12.88×) | 10.768% · 1.7283 (14.11×) |
| 4 | Quadratic | 43.312% · 0.7443 (6.08×) | 44.058% · 0.7421 (6.06×) | 12.630% · 0.9041 (7.38×) |
| 4 | Two-piece | 42.672% · 0.5601 (4.57×) | 43.631% · 0.5648 (4.61×) | 13.697% · 0.5509 (4.50×) |
| 4 | Network | 43.475% · 0.8332 (6.80×) | 44.180% · 0.8298 (6.77×) | 12.345% · 1.0687 (8.72×) |
| 4 | Per-layout | 43.527% · 0.8785 (7.17×) | 44.222% · 0.8747 (7.14×) | 12.251% · 1.1295 (9.22×) |
| 32 | Uniform | 44.405% · 0.2908 (2.37×) | 44.935% · 0.2878 (2.35×) | 10.660% · 0.4081 (3.33×) |
| 32 | Quadratic | 44.480% · 0.1631 (1.33×) | 44.990% · 0.1615 (1.32×) | 10.530% · 0.1778 (1.45×) |
| 32 | Two-piece | 44.410% · 0.1571 (1.28×) | 44.920% · 0.1555 (1.27×) | 10.670% · 0.1624 (1.33×) |
| 32 | Network | 44.519% · 0.1932 (1.58×) | 45.004% · 0.1904 (1.55×) | 10.477% · 0.2223 (1.81×) |
| 32 | Per-layout | 44.519% · 0.2067 (1.69×) | 45.002% · 0.2036 (1.66×) | 10.479% · 0.2436 (1.99×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,416 | 1.5549 (12.69×) | 4,503 | 1.5790 (12.89×) | 1,081 | 1.6542 (13.50×) |
| 4 | Quadratic | 4,342 | 0.7455 (6.09×) | 4,409 | 0.7405 (6.05×) | 1,249 | 0.8443 (6.89×) |
| 4 | Two-piece | 4,269 | 0.5594 (4.57×) | 4,367 | 0.5665 (4.62×) | 1,364 | 0.5305 (4.33×) |
| 4 | Network | 4,349 | 0.8302 (6.78×) | 4,415 | 0.8290 (6.77×) | 1,236 | 1.0188 (8.32×) |
| 4 | Per-layout | 4,356 | 0.8763 (7.15×) | 4,415 | 0.8693 (7.10×) | 1,229 | 1.0723 (8.75×) |
| 32 | Uniform | 4,439 | 0.2899 (2.37×) | 4,494 | 0.2878 (2.35×) | 1,067 | 0.4082 (3.33×) |
| 32 | Quadratic | 4,448 | 0.1630 (1.33×) | 4,499 | 0.1616 (1.32×) | 1,053 | 0.1778 (1.45×) |
| 32 | Two-piece | 4,441 | 0.1570 (1.28×) | 4,492 | 0.1556 (1.27×) | 1,067 | 0.1625 (1.33×) |
| 32 | Network | 4,452 | 0.1932 (1.58×) | 4,501 | 0.1908 (1.56×) | 1,047 | 0.2207 (1.80×) |
| 32 | Per-layout | 4,453 | 0.2073 (1.69×) | 4,500 | 0.2035 (1.66×) | 1,047 | 0.2415 (1.97×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.2_w0.1.npz)

<a name="separation-32-and-weight-02"></a>

### Separation 3.2 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.2](../figures/posterior_blobs/s3.2_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.2](../figures/posterior_blobs/s3.2_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.2](../figures/posterior_blobs/s3.2_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.458% · 1.6384 (13.37×) | 40.846% · 1.5731 (12.84×) | 19.696% · 1.7328 (14.15×) |
| 4 | Quadratic | 38.797% · 0.7665 (6.26×) | 40.239% · 0.7470 (6.10×) | 20.965% · 0.8667 (7.07×) |
| 4 | Two-piece | 38.429% · 0.5731 (4.68×) | 39.873% · 0.5611 (4.58×) | 21.698% · 0.5541 (4.52×) |
| 4 | Network | 38.904% · 0.8783 (7.17×) | 40.361% · 0.8565 (6.99×) | 20.735% · 1.0271 (8.38×) |
| 4 | Per-layout | 38.872% · 0.8233 (6.72×) | 40.329% · 0.8028 (6.55×) | 20.799% · 0.9565 (7.81×) |
| 32 | Uniform | 39.573% · 0.3056 (2.49×) | 41.040% · 0.2933 (2.39×) | 19.387% · 0.3618 (2.95×) |
| 32 | Quadratic | 39.630% · 0.1690 (1.38×) | 41.070% · 0.1617 (1.32×) | 19.300% · 0.1726 (1.41×) |
| 32 | Two-piece | 39.550% · 0.1618 (1.32×) | 41.040% · 0.1559 (1.27×) | 19.410% · 0.1611 (1.32×) |
| 32 | Network | 39.652% · 0.1987 (1.62×) | 41.089% · 0.1897 (1.55×) | 19.259% · 0.2091 (1.71×) |
| 32 | Per-layout | 39.649% · 0.2265 (1.85×) | 41.084% · 0.2159 (1.76×) | 19.266% · 0.2459 (2.01×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,950 | 1.6275 (13.29×) | 4,068 | 1.5518 (12.67×) | 1,982 | 1.6775 (13.69×) |
| 4 | Quadratic | 3,886 | 0.7661 (6.25×) | 4,022 | 0.7434 (6.07×) | 2,092 | 0.8432 (6.88×) |
| 4 | Two-piece | 3,846 | 0.5746 (4.69×) | 3,984 | 0.5564 (4.54×) | 2,170 | 0.5442 (4.44×) |
| 4 | Network | 3,889 | 0.8718 (7.12×) | 4,027 | 0.8501 (6.94×) | 2,084 | 1.0099 (8.24×) |
| 4 | Per-layout | 3,895 | 0.8236 (6.72×) | 4,027 | 0.7971 (6.51×) | 2,078 | 0.9294 (7.59×) |
| 32 | Uniform | 3,959 | 0.3064 (2.50×) | 4,103 | 0.2925 (2.39×) | 1,938 | 0.3566 (2.91×) |
| 32 | Quadratic | 3,963 | 0.1690 (1.38×) | 4,107 | 0.1616 (1.32×) | 1,930 | 0.1721 (1.40×) |
| 32 | Two-piece | 3,955 | 0.1619 (1.32×) | 4,104 | 0.1558 (1.27×) | 1,941 | 0.1606 (1.31×) |
| 32 | Network | 3,965 | 0.1986 (1.62×) | 4,109 | 0.1897 (1.55×) | 1,926 | 0.2085 (1.70×) |
| 32 | Per-layout | 3,965 | 0.2266 (1.85×) | 4,109 | 0.2161 (1.76×) | 1,926 | 0.2442 (1.99×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.2_w0.2.npz)

<a name="separation-40-and-weight-0005"></a>

### Separation 4.0 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.005](../figures/posterior_blobs/s4.0_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.005](../figures/posterior_blobs/s4.0_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.005](../figures/posterior_blobs/s4.0_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.720% · 1.5398 (12.57×) | 49.365% · 1.5169 (12.38×) | 0.916% · 3.5671 (29.12×) |
| 4 | Quadratic | 48.922% · 0.6886 (5.62×) | 48.639% · 0.6813 (5.56×) | 2.439% · 4.0838 (33.34×) |
| 4 | Two-piece | 48.881% · 0.5772 (4.71×) | 48.567% · 0.5696 (4.65×) | 2.552% · 0.8592 (7.01×) |
| 4 | Network | 48.962% · 0.7760 (6.33×) | 48.647% · 0.7651 (6.25×) | 2.391% · 5.0587 (41.30×) |
| 4 | Per-layout | 49.003% · 0.6997 (5.71×) | 48.695% · 0.6902 (5.63×) | 2.302% · 4.3052 (35.14×) |
| 32 | Uniform | 49.900% · 0.2726 (2.23×) | 49.590% · 0.2691 (2.20×) | 0.510% · 0.4699 (3.84×) |
| 32 | Quadratic | 49.900% · 0.1575 (1.29×) | 49.590% · 0.1558 (1.27×) | 0.510% · 0.1981 (1.62×) |
| 32 | Two-piece | 49.890% · 0.1531 (1.25×) | 49.590% · 0.1516 (1.24×) | 0.520% · 0.1640 (1.34×) |
| 32 | Network | 49.910% · 0.2239 (1.83×) | 49.590% · 0.2211 (1.81×) | 0.500% · 0.3541 (2.89×) |
| 32 | Per-layout | 49.900% · 0.1671 (1.36×) | 49.590% · 0.1654 (1.35×) | 0.510% · 0.2101 (1.71×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,958 | 1.5155 (12.37×) | 4,949 | 1.5269 (12.46×) | 93 | 2.2178 (18.10×) |
| 4 | Quadratic | 4,886 | 0.6840 (5.58×) | 4,860 | 0.6784 (5.54×) | 254 | 2.4528 (20.02×) |
| 4 | Two-piece | 4,889 | 0.5763 (4.70×) | 4,856 | 0.5668 (4.63×) | 255 | 0.6533 (5.33×) |
| 4 | Network | 4,888 | 0.7691 (6.28×) | 4,868 | 0.7664 (6.26×) | 244 | 2.8245 (23.06×) |
| 4 | Per-layout | 4,895 | 0.6959 (5.68×) | 4,870 | 0.6919 (5.65×) | 235 | 2.7574 (22.51×) |
| 32 | Uniform | 4,990 | 0.2726 (2.23×) | 4,959 | 0.2691 (2.20×) | 51 | 0.4427 (3.61×) |
| 32 | Quadratic | 4,990 | 0.1575 (1.29×) | 4,959 | 0.1558 (1.27×) | 51 | 0.1912 (1.56×) |
| 32 | Two-piece | 4,989 | 0.1531 (1.25×) | 4,959 | 0.1516 (1.24×) | 52 | 0.1583 (1.29×) |
| 32 | Network | 4,991 | 0.2239 (1.83×) | 4,959 | 0.2212 (1.81×) | 50 | 0.3442 (2.81×) |
| 32 | Per-layout | 4,990 | 0.1671 (1.36×) | 4,959 | 0.1654 (1.35×) | 51 | 0.2041 (1.67×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s4.0_w0.005.npz)

<a name="separation-40-and-weight-002"></a>

### Separation 4.0 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.02](../figures/posterior_blobs/s4.0_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.02](../figures/posterior_blobs/s4.0_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.02](../figures/posterior_blobs/s4.0_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.949% · 1.5656 (12.78×) | 48.138% · 1.5458 (12.62×) | 2.913% · 2.7279 (22.27×) |
| 4 | Quadratic | 48.354% · 0.7186 (5.87×) | 47.585% · 0.7084 (5.78×) | 4.061% · 1.8272 (14.92×) |
| 4 | Two-piece | 48.054% · 0.5874 (4.80×) | 47.380% · 0.5827 (4.76×) | 4.567% · 0.7212 (5.89×) |
| 4 | Network | 48.201% · 0.8947 (7.30×) | 47.409% · 0.8811 (7.19×) | 4.390% · 3.3197 (27.10×) |
| 4 | Per-layout | 48.238% · 0.8295 (6.77×) | 47.454% · 0.8174 (6.67×) | 4.309% · 2.9432 (24.03×) |
| 32 | Uniform | 49.265% · 0.2758 (2.25×) | 48.469% · 0.2723 (2.22×) | 2.266% · 0.3686 (3.01×) |
| 32 | Quadratic | 49.260% · 0.1591 (1.30×) | 48.470% · 0.1576 (1.29×) | 2.270% · 0.1733 (1.41×) |
| 32 | Two-piece | 49.230% · 0.1545 (1.26×) | 48.420% · 0.1524 (1.24×) | 2.350% · 0.1662 (1.36×) |
| 32 | Network | 49.280% · 0.2294 (1.87×) | 48.474% · 0.2261 (1.85×) | 2.246% · 0.2902 (2.37×) |
| 32 | Per-layout | 49.274% · 0.2182 (1.78×) | 48.480% · 0.2158 (1.76×) | 2.246% · 0.2635 (2.15×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,910 | 1.5777 (12.88×) | 4,820 | 1.5508 (12.66×) | 270 | 2.1808 (17.80×) |
| 4 | Quadratic | 4,834 | 0.7150 (5.84×) | 4,759 | 0.7092 (5.79×) | 407 | 1.4455 (11.80×) |
| 4 | Two-piece | 4,804 | 0.5838 (4.77×) | 4,737 | 0.5795 (4.73×) | 459 | 0.6342 (5.18×) |
| 4 | Network | 4,815 | 0.8862 (7.23×) | 4,733 | 0.8769 (7.16×) | 452 | 2.5091 (20.48×) |
| 4 | Per-layout | 4,825 | 0.8263 (6.75×) | 4,737 | 0.8124 (6.63×) | 438 | 2.2899 (18.69×) |
| 32 | Uniform | 4,927 | 0.2761 (2.25×) | 4,847 | 0.2724 (2.22×) | 226 | 0.3552 (2.90×) |
| 32 | Quadratic | 4,926 | 0.1591 (1.30×) | 4,847 | 0.1576 (1.29×) | 227 | 0.1732 (1.41×) |
| 32 | Two-piece | 4,923 | 0.1544 (1.26×) | 4,842 | 0.1524 (1.24×) | 235 | 0.1653 (1.35×) |
| 32 | Network | 4,928 | 0.2294 (1.87×) | 4,848 | 0.2267 (1.85×) | 224 | 0.2788 (2.28×) |
| 32 | Per-layout | 4,927 | 0.2179 (1.78×) | 4,848 | 0.2159 (1.76×) | 225 | 0.2697 (2.20×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s4.0_w0.02.npz)

<a name="separation-40-and-weight-005"></a>

### Separation 4.0 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.05](../figures/posterior_blobs/s4.0_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.05](../figures/posterior_blobs/s4.0_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.05](../figures/posterior_blobs/s4.0_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.579% · 1.5567 (12.71×) | 46.108% · 1.6105 (13.15×) | 6.313% · 2.6167 (21.36×) |
| 4 | Quadratic | 47.038% · 0.7232 (5.90×) | 45.571% · 0.7461 (6.09×) | 7.391% · 1.2894 (10.53×) |
| 4 | Two-piece | 46.638% · 0.5761 (4.70×) | 45.123% · 0.5948 (4.86×) | 8.239% · 0.7273 (5.94×) |
| 4 | Network | 47.076% · 0.9673 (7.90×) | 45.582% · 0.9936 (8.11×) | 7.342% · 2.1160 (17.27×) |
| 4 | Per-layout | 47.075% · 0.9043 (7.38×) | 45.579% · 0.9282 (7.58×) | 7.346% · 1.9236 (15.70×) |
| 32 | Uniform | 48.090% · 0.2756 (2.25×) | 46.550% · 0.2819 (2.30×) | 5.361% · 0.3900 (3.18×) |
| 32 | Quadratic | 48.090% · 0.1590 (1.30×) | 46.550% · 0.1627 (1.33×) | 5.360% · 0.1917 (1.56×) |
| 32 | Two-piece | 48.050% · 0.1546 (1.26×) | 46.480% · 0.1573 (1.28×) | 5.470% · 0.1818 (1.48×) |
| 32 | Network | 48.099% · 0.2273 (1.86×) | 46.570% · 0.2326 (1.90×) | 5.330% · 0.3050 (2.49×) |
| 32 | Per-layout | 48.100% · 0.2251 (1.84×) | 46.579% · 0.2312 (1.89×) | 5.321% · 0.2903 (2.37×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,780 | 1.5697 (12.81×) | 4,612 | 1.6036 (13.09×) | 608 | 2.2760 (18.58×) |
| 4 | Quadratic | 4,709 | 0.7244 (5.91×) | 4,559 | 0.7459 (6.09×) | 732 | 1.1153 (9.10×) |
| 4 | Two-piece | 4,665 | 0.5752 (4.70×) | 4,512 | 0.5915 (4.83×) | 823 | 0.6559 (5.35×) |
| 4 | Network | 4,717 | 0.9690 (7.91×) | 4,558 | 0.9939 (8.11×) | 725 | 1.8033 (14.72×) |
| 4 | Per-layout | 4,718 | 0.9077 (7.41×) | 4,562 | 0.9346 (7.63×) | 720 | 1.6217 (13.24×) |
| 32 | Uniform | 4,809 | 0.2757 (2.25×) | 4,656 | 0.2827 (2.31×) | 535 | 0.3791 (3.09×) |
| 32 | Quadratic | 4,809 | 0.1590 (1.30×) | 4,655 | 0.1626 (1.33×) | 536 | 0.1907 (1.56×) |
| 32 | Two-piece | 4,805 | 0.1546 (1.26×) | 4,648 | 0.1572 (1.28×) | 547 | 0.1804 (1.47×) |
| 32 | Network | 4,810 | 0.2273 (1.86×) | 4,657 | 0.2325 (1.90×) | 533 | 0.3024 (2.47×) |
| 32 | Per-layout | 4,810 | 0.2251 (1.84×) | 4,658 | 0.2313 (1.89×) | 532 | 0.2877 (2.35×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s4.0_w0.05.npz)

<a name="separation-40-and-weight-01"></a>

### Separation 4.0 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.1](../figures/posterior_blobs/s4.0_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.1](../figures/posterior_blobs/s4.0_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.1](../figures/posterior_blobs/s4.0_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.611% · 1.6106 (13.15×) | 44.096% · 1.6045 (13.10×) | 11.293% · 2.2702 (18.53×) |
| 4 | Quadratic | 44.125% · 0.7486 (6.11×) | 43.658% · 0.7499 (6.12×) | 12.216% · 1.1182 (9.13×) |
| 4 | Two-piece | 43.780% · 0.5946 (4.85×) | 43.420% · 0.5983 (4.88×) | 12.800% · 0.6649 (5.43×) |
| 4 | Network | 44.184% · 1.0382 (8.47×) | 43.736% · 1.0373 (8.47×) | 12.080% · 1.7075 (13.94×) |
| 4 | Per-layout | 44.176% · 0.9951 (8.12×) | 43.725% · 0.9942 (8.12×) | 12.099% · 1.6294 (13.30×) |
| 32 | Uniform | 45.077% · 0.2815 (2.30×) | 44.713% · 0.2874 (2.35×) | 10.210% · 0.3478 (2.84×) |
| 32 | Quadratic | 45.070% · 0.1610 (1.31×) | 44.710% · 0.1640 (1.34×) | 10.220% · 0.1712 (1.40×) |
| 32 | Two-piece | 45.060% · 0.1571 (1.28×) | 44.630% · 0.1585 (1.29×) | 10.310% · 0.1641 (1.34×) |
| 32 | Network | 45.110% · 0.2303 (1.88×) | 44.732% · 0.2334 (1.91×) | 10.158% · 0.2640 (2.15×) |
| 32 | Per-layout | 45.110% · 0.2185 (1.78×) | 44.732% · 0.2215 (1.81×) | 10.158% · 0.2443 (1.99×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,452 | 1.5917 (12.99×) | 4,409 | 1.5926 (13.00×) | 1,139 | 2.0591 (16.81×) |
| 4 | Quadratic | 4,416 | 0.7477 (6.10×) | 4,356 | 0.7384 (6.03×) | 1,228 | 1.0509 (8.58×) |
| 4 | Two-piece | 4,378 | 0.5924 (4.84×) | 4,342 | 0.5956 (4.86×) | 1,280 | 0.6191 (5.05×) |
| 4 | Network | 4,418 | 1.0341 (8.44×) | 4,371 | 1.0303 (8.41×) | 1,211 | 1.5563 (12.70×) |
| 4 | Per-layout | 4,422 | 0.9953 (8.12×) | 4,371 | 0.9899 (8.08×) | 1,207 | 1.4828 (12.10×) |
| 32 | Uniform | 4,508 | 0.2818 (2.30×) | 4,471 | 0.2871 (2.34×) | 1,021 | 0.3458 (2.82×) |
| 32 | Quadratic | 4,507 | 0.1610 (1.31×) | 4,471 | 0.1640 (1.34×) | 1,022 | 0.1705 (1.39×) |
| 32 | Two-piece | 4,506 | 0.1571 (1.28×) | 4,463 | 0.1584 (1.29×) | 1,031 | 0.1632 (1.33×) |
| 32 | Network | 4,511 | 0.2303 (1.88×) | 4,473 | 0.2331 (1.90×) | 1,016 | 0.2631 (2.15×) |
| 32 | Per-layout | 4,511 | 0.2185 (1.78×) | 4,473 | 0.2212 (1.81×) | 1,016 | 0.2439 (1.99×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s4.0_w0.1.npz)

<a name="separation-40-and-weight-02"></a>

### Separation 4.0 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.2](../figures/posterior_blobs/s4.0_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.2](../figures/posterior_blobs/s4.0_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.2](../figures/posterior_blobs/s4.0_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 38.761% · 1.5880 (12.96×) | 39.553% · 1.6643 (13.59×) | 21.686% · 2.0140 (16.44×) |
| 4 | Quadratic | 38.705% · 0.7521 (6.14×) | 39.464% · 0.7953 (6.49×) | 21.831% · 0.9173 (7.49×) |
| 4 | Two-piece | 38.488% · 0.5906 (4.82×) | 39.132% · 0.6147 (5.02×) | 22.379% · 0.6337 (5.17×) |
| 4 | Network | 38.669% · 1.0628 (8.68×) | 39.448% · 1.1178 (9.12×) | 21.883% · 1.4087 (11.50×) |
| 4 | Per-layout | 38.685% · 0.9688 (7.91×) | 39.464% · 1.0209 (8.33×) | 21.852% · 1.2649 (10.33×) |
| 32 | Uniform | 39.323% · 0.2795 (2.28×) | 40.069% · 0.2922 (2.39×) | 20.608% · 0.3176 (2.59×) |
| 32 | Quadratic | 39.310% · 0.1589 (1.30×) | 40.080% · 0.1667 (1.36×) | 20.610% · 0.1667 (1.36×) |
| 32 | Two-piece | 39.280% · 0.1540 (1.26×) | 40.010% · 0.1607 (1.31×) | 20.710% · 0.1618 (1.32×) |
| 32 | Network | 39.344% · 0.2238 (1.83×) | 40.080% · 0.2327 (1.90×) | 20.576% · 0.2441 (1.99×) |
| 32 | Per-layout | 39.280% · 0.1524 (1.24×) | 40.030% · 0.1594 (1.30×) | 20.690% · 0.1582 (1.29×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,881 | 1.5774 (12.88×) | 3,950 | 1.6491 (13.46×) | 2,169 | 1.9297 (15.75×) |
| 4 | Quadratic | 3,868 | 0.7477 (6.10×) | 3,949 | 0.7939 (6.48×) | 2,183 | 0.8894 (7.26×) |
| 4 | Two-piece | 3,848 | 0.5879 (4.80×) | 3,914 | 0.6131 (5.01×) | 2,238 | 0.6168 (5.03×) |
| 4 | Network | 3,872 | 1.0618 (8.67×) | 3,943 | 1.1140 (9.09×) | 2,185 | 1.3452 (10.98×) |
| 4 | Per-layout | 3,873 | 0.9691 (7.91×) | 3,942 | 1.0138 (8.28×) | 2,185 | 1.2168 (9.93×) |
| 32 | Uniform | 3,932 | 0.2793 (2.28×) | 4,007 | 0.2923 (2.39×) | 2,061 | 0.3165 (2.58×) |
| 32 | Quadratic | 3,931 | 0.1589 (1.30×) | 4,008 | 0.1667 (1.36×) | 2,061 | 0.1663 (1.36×) |
| 32 | Two-piece | 3,928 | 0.1540 (1.26×) | 4,001 | 0.1607 (1.31×) | 2,071 | 0.1613 (1.32×) |
| 32 | Network | 3,935 | 0.2244 (1.83×) | 4,008 | 0.2327 (1.90×) | 2,057 | 0.2422 (1.98×) |
| 32 | Per-layout | 3,928 | 0.1524 (1.24×) | 4,003 | 0.1594 (1.30×) | 2,069 | 0.1579 (1.29×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s4.0_w0.2.npz)

## Reproduction

From the repository root, with NumPy, SciPy, PyTorch and Matplotlib installed, run

    PYTHONPATH=src python3 -m experiments.posterior_blobs_experiment

Add `--reuse-samples` to keep the saved denoised coordinates and uniform draws, refit EM, replace labels and regenerate the plots and tables.

The [experiment script](../src/experiments/posterior_blobs_experiment.py) uses seed 940 with separate streams for noisy inputs and posterior draws per layout.
Each [NPZ archive](../results/posterior_blobs/samples/) contains the original generation parameters, `terminal` inputs, `label_uniforms`, and ten outputs.
For example, `two_piece_32` is the array of 10,000 denoised coordinate pairs, `two_piece_32_grid` gives its noise variances and `two_piece_32_labels` gives its sampled labels (0 left, 1 right, 2 rare).
The fixed centers are stored in `two_piece_32_em_means`. The estimates are stored in `two_piece_32_em_variances` and `two_piece_32_em_weights`.
Use `models.blob_em.posterior(points, means, variances, weights)` with those arrays to recover the probabilities.
