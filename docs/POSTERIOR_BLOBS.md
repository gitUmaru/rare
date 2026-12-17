# Blob membership and spread after denoising

We fit a separate three-component Gaussian mixture by **expectation-maximization (EM)** to each set of 10,000 denoised points.
Thirty layouts, five schedules and two step counts give 300 fits. We **fix the three means at their ground-truth positions** and estimate only the weights and variances.

[Fitted weights](#fitted-weights-by-blob) · [Browse layouts](#layouts) · [Relative variance](#relative-variance-by-blob) · [EM parameters](../results/posterior_blobs/em_parameters.csv) · [Region counts](../results/posterior_blobs/regions.csv) · [Sample variances](../results/posterior_blobs/variances.csv) · [Reproduction](#reproduction)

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

![Fitted rare blob weights for all 300 runs](../figures/posterior_blobs/rare_weight.png)

![Fitted left blob weights for all 300 runs](../figures/posterior_blobs/left_weight.png)

![Fitted right blob weights for all 300 runs](../figures/posterior_blobs/right_weight.png)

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

Each cell reports the median fitted variance over 30 layouts and its ratio to the clean variance **0.1225**.
The clean variance serves as a benchmark here. Each fitted component has its own estimated variance per axis.
EM uses posterior probabilities and squared distances from the fixed center. The sample variances use randomly drawn labels and deviations from each group's sample mean. Both quantities appear in the layout tables.

| Steps | Schedule | Left variance | Right variance | Rare variance |
|---:|:---|---:|---:|---:|
| 4 | Uniform | 1.4153 (11.55×) | 1.4197 (11.59×) | 1.4404 (11.76×) |
| 4 | Quadratic | 0.6986 (5.70×) | 0.7089 (5.79×) | 0.8519 (6.95×) |
| 4 | Two-piece | 0.5530 (4.51×) | 0.5547 (4.53×) | 0.6581 (5.37×) |
| 4 | Network | 0.7288 (5.95×) | 0.7226 (5.90×) | 0.9767 (7.97×) |
| 4 | Per-layout | 0.6913 (5.64×) | 0.6913 (5.64×) | 0.9652 (7.88×) |
| 32 | Uniform | 0.2798 (2.28×) | 0.2828 (2.31×) | 0.3547 (2.90×) |
| 32 | Quadratic | 0.1592 (1.30×) | 0.1606 (1.31×) | 0.1744 (1.42×) |
| 32 | Two-piece | 0.1533 (1.25×) | 0.1539 (1.26×) | 0.1641 (1.34×) |
| 32 | Network | 0.1701 (1.39×) | 0.1689 (1.38×) | 0.2045 (1.67×) |
| 32 | Per-layout | 0.1611 (1.32×) | 0.1626 (1.33×) | 0.1929 (1.57×) |

## Relative variance by blob

Each heatmap shows all 300 runs on the same logarithmic color scale. Each cell divides the fitted variance by 0.1225. A value of 1.00× matches the clean variance.

### Left common blob

![Left common blob relative variance for all 300 runs](../figures/posterior_blobs/left_variance.png)

### Right common blob

![Right common blob relative variance for all 300 runs](../figures/posterior_blobs/right_variance.png)

### Rare blob

![Rare blob relative variance for all 300 runs](../figures/posterior_blobs/rare_variance.png)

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
Within a layout all ten runs share the noisy inputs and one independent uniform draw per point for sampling the label from each run's posterior.

The [factor sweep](FACTOR_SWEEP.md) defines the schedules. Uniform spaces steps equally in variance, quadratic spaces them equally in noise standard deviation, and two-piece splits the steps equally between noise levels 4 to 1 and 1 to 0.
Network predicts the grid from the layout. Per-layout fits one grid for each layout and step count.
Both learned methods trained against a smoothed nearest-mean region objective. The labels here come from the fitted EM posterior.

We reused the saved networks and 40 matching per-layout grids. For separations 3.0 and 5.0 we fitted [20 additional grids](../results/posterior_blobs/extra_schedules.json) on independent draws with the original optimizer and settings (300 iterations of 8,192 points each).
At separation **5.0** the network extrapolates beyond its training range of 0.4 to 4.0.

<a name="layouts"></a>

## Layouts

Select a rare weight in the row for the desired separation. Crosses mark the fixed ground-truth means. The weight in the heading identifies the original layout. Axes match within each figure.
The separate figures use a scale fitted to each step count to reveal overlap. The combined figure uses one scale for both budgets and colors all 10,000 points by sampled blob (blue left, teal right, orange rare).

| Separation | 0.5% | 2% | 5% | 10% | 20% |
|---:|---:|---:|---:|---:|---:|
| 0.4 | [0.005](#separation-04-and-weight-0005) | [0.02](#separation-04-and-weight-002) | [0.05](#separation-04-and-weight-005) | [0.1](#separation-04-and-weight-01) | [0.2](#separation-04-and-weight-02) |
| 1.0 | [0.005](#separation-10-and-weight-0005) | [0.02](#separation-10-and-weight-002) | [0.05](#separation-10-and-weight-005) | [0.1](#separation-10-and-weight-01) | [0.2](#separation-10-and-weight-02) |
| 2.0 | [0.005](#separation-20-and-weight-0005) | [0.02](#separation-20-and-weight-002) | [0.05](#separation-20-and-weight-005) | [0.1](#separation-20-and-weight-01) | [0.2](#separation-20-and-weight-02) |
| 3.0 | [0.005](#separation-30-and-weight-0005) | [0.02](#separation-30-and-weight-002) | [0.05](#separation-30-and-weight-005) | [0.1](#separation-30-and-weight-01) | [0.2](#separation-30-and-weight-02) |
| 4.0 | [0.005](#separation-40-and-weight-0005) | [0.02](#separation-40-and-weight-002) | [0.05](#separation-40-and-weight-005) | [0.1](#separation-40-and-weight-01) | [0.2](#separation-40-and-weight-02) |
| 5.0 | [0.005](#separation-50-and-weight-0005) | [0.02](#separation-50-and-weight-002) | [0.05](#separation-50-and-weight-005) | [0.1](#separation-50-and-weight-01) | [0.2](#separation-50-and-weight-02) |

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

<a name="separation-30-and-weight-0005"></a>

### Separation 3.0 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.0, w=0.005](../figures/posterior_blobs/s3.0_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.0, w=0.005](../figures/posterior_blobs/s3.0_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=3.0, w=0.005](../figures/posterior_blobs/s3.0_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 50.113% · 1.5641 (12.77×) | 49.513% · 1.5692 (12.81×) | 0.374% · 0.9910 (8.09×) |
| 4 | Quadratic | 49.551% · 0.7413 (6.05×) | 48.675% · 0.7303 (5.96×) | 1.775% · 1.0594 (8.65×) |
| 4 | Two-piece | 48.817% · 0.5595 (4.57×) | 48.030% · 0.5559 (4.54×) | 3.153% · 0.4955 (4.05×) |
| 4 | Network | 49.505% · 0.6412 (5.23×) | 48.608% · 0.6303 (5.15×) | 1.887% · 1.0736 (8.76×) |
| 4 | Per-layout | 49.547% · 0.6698 (5.47×) | 48.662% · 0.6593 (5.38×) | 1.791% · 1.1696 (9.55×) |
| 32 | Uniform | 49.931% · 0.2790 (2.28×) | 49.197% · 0.2784 (2.27×) | 0.872% · 1.4928 (12.19×) |
| 32 | Quadratic | 50.050% · 0.1609 (1.31×) | 49.330% · 0.1610 (1.31×) | 0.620% · 0.2400 (1.96×) |
| 32 | Two-piece | 50.040% · 0.1558 (1.27×) | 49.290% · 0.1553 (1.27×) | 0.670% · 0.1761 (1.44×) |
| 32 | Network | 50.080% · 0.1747 (1.43×) | 49.349% · 0.1747 (1.43×) | 0.571% · 0.2519 (2.06×) |
| 32 | Per-layout | 50.060% · 0.1617 (1.32×) | 49.340% · 0.1619 (1.32×) | 0.600% · 0.2276 (1.86×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 5,015 | 1.5552 (12.70×) | 4,953 | 1.5587 (12.72×) | 32 | 0.7711 (6.29×) |
| 4 | Quadratic | 4,961 | 0.7434 (6.07×) | 4,863 | 0.7246 (5.92×) | 176 | 0.8403 (6.86×) |
| 4 | Two-piece | 4,886 | 0.5617 (4.58×) | 4,804 | 0.5540 (4.52×) | 310 | 0.4319 (3.53×) |
| 4 | Network | 4,947 | 0.6378 (5.21×) | 4,859 | 0.6270 (5.12×) | 194 | 0.9099 (7.43×) |
| 4 | Per-layout | 4,955 | 0.6682 (5.45×) | 4,868 | 0.6591 (5.38×) | 177 | 0.9535 (7.78×) |
| 32 | Uniform | 4,994 | 0.2790 (2.28×) | 4,919 | 0.2779 (2.27×) | 87 | 1.1239 (9.17×) |
| 32 | Quadratic | 5,005 | 0.1610 (1.31×) | 4,933 | 0.1610 (1.31×) | 62 | 0.2340 (1.91×) |
| 32 | Two-piece | 5,004 | 0.1558 (1.27×) | 4,929 | 0.1552 (1.27×) | 67 | 0.1732 (1.41×) |
| 32 | Network | 5,008 | 0.1748 (1.43×) | 4,935 | 0.1747 (1.43×) | 57 | 0.2469 (2.02×) |
| 32 | Per-layout | 5,006 | 0.1617 (1.32×) | 4,934 | 0.1619 (1.32×) | 60 | 0.2266 (1.85×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.0_w0.005.npz)

<a name="separation-30-and-weight-002"></a>

### Separation 3.0 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.0, w=0.02](../figures/posterior_blobs/s3.0_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.0, w=0.02](../figures/posterior_blobs/s3.0_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=3.0, w=0.02](../figures/posterior_blobs/s3.0_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.666% · 1.5761 (12.87×) | 48.140% · 1.5585 (12.72×) | 2.193% · 1.5457 (12.62×) |
| 4 | Quadratic | 48.401% · 0.7319 (5.98×) | 46.949% · 0.7163 (5.85×) | 4.649% · 1.0144 (8.28×) |
| 4 | Two-piece | 47.546% · 0.5502 (4.49×) | 46.229% · 0.5412 (4.42×) | 6.225% · 0.5149 (4.20×) |
| 4 | Network | 48.492% · 0.7066 (5.77×) | 46.991% · 0.6900 (5.63×) | 4.517% · 1.0770 (8.79×) |
| 4 | Per-layout | 48.521% · 0.7247 (5.92×) | 47.013% · 0.7079 (5.78×) | 4.466% · 1.1153 (9.10×) |
| 32 | Uniform | 49.313% · 0.2799 (2.28×) | 47.817% · 0.2767 (2.26×) | 2.869% · 0.8705 (7.11×) |
| 32 | Quadratic | 49.550% · 0.1623 (1.32×) | 48.010% · 0.1609 (1.31×) | 2.440% · 0.1981 (1.62×) |
| 32 | Two-piece | 49.440% · 0.1557 (1.27×) | 47.910% · 0.1540 (1.26×) | 2.650% · 0.1897 (1.55×) |
| 32 | Network | 49.577% · 0.1814 (1.48×) | 48.029% · 0.1797 (1.47×) | 2.394% · 0.2361 (1.93×) |
| 32 | Per-layout | 49.579% · 0.1909 (1.56×) | 48.020% · 0.1886 (1.54×) | 2.401% · 0.2690 (2.20×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,958 | 1.5560 (12.70×) | 4,834 | 1.5639 (12.77×) | 208 | 1.5707 (12.82×) |
| 4 | Quadratic | 4,842 | 0.7280 (5.94×) | 4,692 | 0.7130 (5.82×) | 466 | 0.8950 (7.31×) |
| 4 | Two-piece | 4,752 | 0.5470 (4.47×) | 4,622 | 0.5414 (4.42×) | 626 | 0.4913 (4.01×) |
| 4 | Network | 4,857 | 0.7068 (5.77×) | 4,699 | 0.6883 (5.62×) | 444 | 0.9563 (7.81×) |
| 4 | Per-layout | 4,856 | 0.7219 (5.89×) | 4,703 | 0.7079 (5.78×) | 441 | 0.9955 (8.13×) |
| 32 | Uniform | 4,930 | 0.2791 (2.28×) | 4,778 | 0.2754 (2.25×) | 292 | 0.7911 (6.46×) |
| 32 | Quadratic | 4,955 | 0.1623 (1.32×) | 4,801 | 0.1609 (1.31×) | 244 | 0.1945 (1.59×) |
| 32 | Two-piece | 4,944 | 0.1556 (1.27×) | 4,791 | 0.1540 (1.26×) | 265 | 0.1857 (1.52×) |
| 32 | Network | 4,958 | 0.1814 (1.48×) | 4,803 | 0.1798 (1.47×) | 239 | 0.2284 (1.86×) |
| 32 | Per-layout | 4,958 | 0.1909 (1.56×) | 4,802 | 0.1886 (1.54×) | 240 | 0.2623 (2.14×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.0_w0.02.npz)

<a name="separation-30-and-weight-005"></a>

### Separation 3.0 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.0, w=0.05](../figures/posterior_blobs/s3.0_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.0, w=0.05](../figures/posterior_blobs/s3.0_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=3.0, w=0.05](../figures/posterior_blobs/s3.0_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.440% · 1.5762 (12.87×) | 47.880% · 1.5627 (12.76×) | 4.681% · 1.4371 (11.73×) |
| 4 | Quadratic | 46.151% · 0.7331 (5.98×) | 46.575% · 0.7272 (5.94×) | 7.273% · 0.8748 (7.14×) |
| 4 | Two-piece | 45.343% · 0.5494 (4.48×) | 45.779% · 0.5456 (4.45×) | 8.878% · 0.5016 (4.09×) |
| 4 | Network | 46.307% · 0.7510 (6.13×) | 46.714% · 0.7450 (6.08×) | 6.979% · 0.9509 (7.76×) |
| 4 | Per-layout | 46.283% · 0.7399 (6.04×) | 46.694% · 0.7343 (5.99×) | 7.023% · 0.9361 (7.64×) |
| 32 | Uniform | 47.191% · 0.2860 (2.33×) | 47.586% · 0.2837 (2.32×) | 5.223% · 0.4420 (3.61×) |
| 32 | Quadratic | 47.290% · 0.1615 (1.32×) | 47.680% · 0.1599 (1.31×) | 5.030% · 0.1671 (1.36×) |
| 32 | Two-piece | 47.180% · 0.1548 (1.26×) | 47.600% · 0.1539 (1.26×) | 5.220% · 0.1555 (1.27×) |
| 32 | Network | 47.309% · 0.1822 (1.49×) | 47.702% · 0.1802 (1.47×) | 4.989% · 0.1977 (1.61×) |
| 32 | Per-layout | 47.298% · 0.1702 (1.39×) | 47.700% · 0.1687 (1.38×) | 5.002% · 0.1765 (1.44×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,727 | 1.5458 (12.62×) | 4,791 | 1.5425 (12.59×) | 482 | 1.3626 (11.12×) |
| 4 | Quadratic | 4,615 | 0.7276 (5.94×) | 4,657 | 0.7233 (5.90×) | 728 | 0.8064 (6.58×) |
| 4 | Two-piece | 4,534 | 0.5474 (4.47×) | 4,576 | 0.5422 (4.43×) | 890 | 0.4787 (3.91×) |
| 4 | Network | 4,628 | 0.7445 (6.08×) | 4,669 | 0.7406 (6.05×) | 703 | 0.8968 (7.32×) |
| 4 | Per-layout | 4,626 | 0.7339 (5.99×) | 4,664 | 0.7281 (5.94×) | 710 | 0.8787 (7.17×) |
| 32 | Uniform | 4,719 | 0.2857 (2.33×) | 4,756 | 0.2824 (2.31×) | 525 | 0.4339 (3.54×) |
| 32 | Quadratic | 4,729 | 0.1614 (1.32×) | 4,768 | 0.1599 (1.31×) | 503 | 0.1665 (1.36×) |
| 32 | Two-piece | 4,718 | 0.1547 (1.26×) | 4,760 | 0.1539 (1.26×) | 522 | 0.1550 (1.27×) |
| 32 | Network | 4,731 | 0.1822 (1.49×) | 4,770 | 0.1801 (1.47×) | 499 | 0.1973 (1.61×) |
| 32 | Per-layout | 4,730 | 0.1703 (1.39×) | 4,770 | 0.1687 (1.38×) | 500 | 0.1753 (1.43×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.0_w0.05.npz)

<a name="separation-30-and-weight-01"></a>

### Separation 3.0 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.0, w=0.1](../figures/posterior_blobs/s3.0_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.0, w=0.1](../figures/posterior_blobs/s3.0_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=3.0, w=0.1](../figures/posterior_blobs/s3.0_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.518% · 1.5577 (12.72×) | 44.739% · 1.5897 (12.98×) | 10.743% · 1.7346 (14.16×) |
| 4 | Quadratic | 43.494% · 0.7244 (5.91×) | 43.656% · 0.7392 (6.03×) | 12.851% · 0.9046 (7.38×) |
| 4 | Two-piece | 42.792% · 0.5424 (4.43×) | 43.012% · 0.5535 (4.52×) | 14.196% · 0.5558 (4.54×) |
| 4 | Network | 43.620% · 0.7651 (6.25×) | 43.777% · 0.7809 (6.38×) | 12.603% · 1.0024 (8.18×) |
| 4 | Per-layout | 43.612% · 0.7595 (6.20×) | 43.770% · 0.7752 (6.33×) | 12.618% · 0.9943 (8.12×) |
| 32 | Uniform | 44.535% · 0.2842 (2.32×) | 44.740% · 0.2916 (2.38×) | 10.725% · 0.4115 (3.36×) |
| 32 | Quadratic | 44.610% · 0.1593 (1.30×) | 44.789% · 0.1627 (1.33×) | 10.601% · 0.1825 (1.49×) |
| 32 | Two-piece | 44.580% · 0.1537 (1.25×) | 44.730% · 0.1563 (1.28×) | 10.690% · 0.1638 (1.34×) |
| 32 | Network | 44.649% · 0.1805 (1.47×) | 44.821% · 0.1838 (1.50×) | 10.530% · 0.2112 (1.72×) |
| 32 | Per-layout | 44.643% · 0.1965 (1.60×) | 44.821% · 0.2006 (1.64×) | 10.536% · 0.2413 (1.97×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,462 | 1.5314 (12.50×) | 4,468 | 1.5660 (12.78×) | 1,070 | 1.6579 (13.53×) |
| 4 | Quadratic | 4,356 | 0.7241 (5.91×) | 4,376 | 0.7416 (6.05×) | 1,268 | 0.8530 (6.96×) |
| 4 | Two-piece | 4,282 | 0.5426 (4.43×) | 4,304 | 0.5525 (4.51×) | 1,414 | 0.5385 (4.40×) |
| 4 | Network | 4,366 | 0.7635 (6.23×) | 4,393 | 0.7902 (6.45×) | 1,241 | 0.9610 (7.85×) |
| 4 | Per-layout | 4,368 | 0.7592 (6.20×) | 4,392 | 0.7839 (6.40×) | 1,240 | 0.9489 (7.75×) |
| 32 | Uniform | 4,453 | 0.2841 (2.32×) | 4,472 | 0.2907 (2.37×) | 1,075 | 0.4152 (3.39×) |
| 32 | Quadratic | 4,461 | 0.1593 (1.30×) | 4,479 | 0.1628 (1.33×) | 1,060 | 0.1821 (1.49×) |
| 32 | Two-piece | 4,458 | 0.1537 (1.25×) | 4,473 | 0.1563 (1.28×) | 1,069 | 0.1637 (1.34×) |
| 32 | Network | 4,465 | 0.1806 (1.47×) | 4,482 | 0.1838 (1.50×) | 1,053 | 0.2110 (1.72×) |
| 32 | Per-layout | 4,463 | 0.1959 (1.60×) | 4,482 | 0.2006 (1.64×) | 1,055 | 0.2463 (2.01×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.0_w0.1.npz)

<a name="separation-30-and-weight-02"></a>

### Separation 3.0 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.0, w=0.2](../figures/posterior_blobs/s3.0_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.0, w=0.2](../figures/posterior_blobs/s3.0_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=3.0, w=0.2](../figures/posterior_blobs/s3.0_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.101% · 1.5660 (12.78×) | 40.121% · 1.6232 (13.25×) | 20.778% · 1.6861 (13.76×) |
| 4 | Quadratic | 38.575% · 0.7404 (6.04×) | 39.650% · 0.7769 (6.34×) | 21.775% · 0.8290 (6.77×) |
| 4 | Two-piece | 38.167% · 0.5462 (4.46×) | 39.268% · 0.5748 (4.69×) | 22.565% · 0.5303 (4.33×) |
| 4 | Network | 38.658% · 0.8001 (6.53×) | 39.732% · 0.8384 (6.84×) | 21.610% · 0.9281 (7.58×) |
| 4 | Per-layout | 38.656% · 0.7934 (6.48×) | 39.730% · 0.8316 (6.79×) | 21.614% · 0.9190 (7.50×) |
| 32 | Uniform | 39.319% · 0.2955 (2.41×) | 40.378% · 0.3088 (2.52×) | 20.303% · 0.3616 (2.95×) |
| 32 | Quadratic | 39.420% · 0.1635 (1.34×) | 40.440% · 0.1694 (1.38×) | 20.140% · 0.1687 (1.38×) |
| 32 | Two-piece | 39.390% · 0.1572 (1.28×) | 40.380% · 0.1624 (1.33×) | 20.230% · 0.1583 (1.29×) |
| 32 | Network | 39.430% · 0.1838 (1.50×) | 40.447% · 0.1899 (1.55×) | 20.123% · 0.1947 (1.59×) |
| 32 | Per-layout | 39.434% · 0.1880 (1.54×) | 40.450% · 0.1942 (1.59×) | 20.116% · 0.1972 (1.61×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,912 | 1.5633 (12.76×) | 3,984 | 1.6003 (13.06×) | 2,104 | 1.6425 (13.41×) |
| 4 | Quadratic | 3,858 | 0.7393 (6.03×) | 3,959 | 0.7728 (6.31×) | 2,183 | 0.8115 (6.62×) |
| 4 | Two-piece | 3,817 | 0.5458 (4.46×) | 3,926 | 0.5746 (4.69×) | 2,257 | 0.5261 (4.29×) |
| 4 | Network | 3,862 | 0.7979 (6.51×) | 3,973 | 0.8344 (6.81×) | 2,165 | 0.9001 (7.35×) |
| 4 | Per-layout | 3,865 | 0.7924 (6.47×) | 3,971 | 0.8271 (6.75×) | 2,164 | 0.8900 (7.27×) |
| 32 | Uniform | 3,929 | 0.2945 (2.40×) | 4,038 | 0.3085 (2.52×) | 2,033 | 0.3608 (2.95×) |
| 32 | Quadratic | 3,942 | 0.1635 (1.33×) | 4,044 | 0.1694 (1.38×) | 2,014 | 0.1684 (1.37×) |
| 32 | Two-piece | 3,939 | 0.1571 (1.28×) | 4,038 | 0.1624 (1.33×) | 2,023 | 0.1580 (1.29×) |
| 32 | Network | 3,943 | 0.1837 (1.50×) | 4,044 | 0.1896 (1.55×) | 2,013 | 0.1950 (1.59×) |
| 32 | Per-layout | 3,943 | 0.1878 (1.53×) | 4,045 | 0.1942 (1.59×) | 2,012 | 0.1972 (1.61×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s3.0_w0.2.npz)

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

<a name="separation-50-and-weight-0005"></a>

### Separation 5.0 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=5.0, w=0.005](../figures/posterior_blobs/s5.0_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=5.0, w=0.005](../figures/posterior_blobs/s5.0_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=5.0, w=0.005](../figures/posterior_blobs/s5.0_w0.005.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.566% · 1.4219 (11.61×) | 48.552% · 1.4093 (11.50×) | 2.882% · 10.8681 (88.72×) |
| 4 | Quadratic | 49.050% · 0.7175 (5.86×) | 49.082% · 0.7112 (5.81×) | 1.868% · 4.9419 (40.34×) |
| 4 | Two-piece | 49.021% · 0.6129 (5.00×) | 49.089% · 0.6124 (5.00×) | 1.891% · 1.0487 (8.56×) |
| 4 | Network | 48.803% · 1.0017 (8.18×) | 48.806% · 0.9901 (8.08×) | 2.391% · 8.8173 (71.98×) |
| 4 | Per-layout | 48.859% · 0.9375 (7.65×) | 48.862% · 0.9263 (7.56×) | 2.279% · 8.1892 (66.85×) |
| 32 | Uniform | 49.770% · 0.2796 (2.28×) | 49.630% · 0.2717 (2.22×) | 0.600% · 0.4356 (3.56×) |
| 32 | Quadratic | 49.760% · 0.1625 (1.33×) | 49.630% · 0.1585 (1.29×) | 0.610% · 0.1848 (1.51×) |
| 32 | Two-piece | 49.740% · 0.1578 (1.29×) | 49.620% · 0.1541 (1.26×) | 0.640% · 0.1926 (1.57×) |
| 32 | Network | 49.780% · 0.3061 (2.50×) | 49.640% · 0.2974 (2.43×) | 0.580% · 0.3977 (3.25×) |
| 32 | Per-layout | 49.760% · 0.1652 (1.35×) | 49.630% · 0.1612 (1.32×) | 0.610% · 0.2078 (1.70×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,856 | 1.4189 (11.58×) | 4,850 | 1.3970 (11.40×) | 294 | 4.4502 (36.33×) |
| 4 | Quadratic | 4,905 | 0.7161 (5.85×) | 4,909 | 0.7076 (5.78×) | 186 | 3.0228 (24.68×) |
| 4 | Two-piece | 4,902 | 0.6107 (4.99×) | 4,909 | 0.6084 (4.97×) | 189 | 0.7449 (6.08×) |
| 4 | Network | 4,881 | 1.0042 (8.20×) | 4,885 | 0.9904 (8.08×) | 234 | 4.3224 (35.28×) |
| 4 | Per-layout | 4,886 | 0.9403 (7.68×) | 4,895 | 0.9300 (7.59×) | 219 | 4.1298 (33.71×) |
| 32 | Uniform | 4,977 | 0.2796 (2.28×) | 4,963 | 0.2716 (2.22×) | 60 | 0.4341 (3.54×) |
| 32 | Quadratic | 4,976 | 0.1625 (1.33×) | 4,963 | 0.1585 (1.29×) | 61 | 0.1846 (1.51×) |
| 32 | Two-piece | 4,974 | 0.1577 (1.29×) | 4,962 | 0.1540 (1.26×) | 64 | 0.1899 (1.55×) |
| 32 | Network | 4,978 | 0.3061 (2.50×) | 4,964 | 0.2973 (2.43×) | 58 | 0.3999 (3.26×) |
| 32 | Per-layout | 4,976 | 0.1652 (1.35×) | 4,963 | 0.1611 (1.31×) | 61 | 0.2071 (1.69×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s5.0_w0.005.npz)

<a name="separation-50-and-weight-002"></a>

### Separation 5.0 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=5.0, w=0.02](../figures/posterior_blobs/s5.0_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=5.0, w=0.02](../figures/posterior_blobs/s5.0_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=5.0, w=0.02](../figures/posterior_blobs/s5.0_w0.02.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.330% · 1.3677 (11.16×) | 47.196% · 1.3634 (11.13×) | 4.474% · 7.5242 (61.42×) |
| 4 | Quadratic | 48.883% · 0.6973 (5.69×) | 47.650% · 0.6896 (5.63×) | 3.468% · 2.7710 (22.62×) |
| 4 | Two-piece | 48.733% · 0.5907 (4.82×) | 47.506% · 0.5836 (4.76×) | 3.761% · 1.0677 (8.72×) |
| 4 | Network | 48.457% · 1.0660 (8.70×) | 47.315% · 1.0615 (8.67×) | 4.228% · 6.3525 (51.86×) |
| 4 | Per-layout | 48.519% · 0.9961 (8.13×) | 47.360% · 0.9899 (8.08×) | 4.121% · 5.8827 (48.02×) |
| 32 | Uniform | 49.600% · 0.2682 (2.19×) | 48.430% · 0.2679 (2.19×) | 1.970% · 0.3665 (2.99×) |
| 32 | Quadratic | 49.600% · 0.1566 (1.28×) | 48.430% · 0.1561 (1.27×) | 1.970% · 0.1792 (1.46×) |
| 32 | Two-piece | 49.560% · 0.1517 (1.24×) | 48.370% · 0.1511 (1.23×) | 2.070% · 0.1980 (1.62×) |
| 32 | Network | 49.600% · 0.2868 (2.34×) | 48.430% · 0.2871 (2.34×) | 1.970% · 0.4268 (3.48×) |
| 32 | Per-layout | 49.610% · 0.1699 (1.39×) | 48.430% · 0.1691 (1.38×) | 1.960% · 0.2015 (1.64×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,824 | 1.3656 (11.15×) | 4,711 | 1.3523 (11.04×) | 465 | 4.8754 (39.80×) |
| 4 | Quadratic | 4,888 | 0.6967 (5.69×) | 4,760 | 0.6847 (5.59×) | 352 | 2.2864 (18.66×) |
| 4 | Two-piece | 4,872 | 0.5876 (4.80×) | 4,751 | 0.5814 (4.75×) | 377 | 0.8715 (7.11×) |
| 4 | Network | 4,837 | 1.0617 (8.67×) | 4,731 | 1.0605 (8.66×) | 432 | 4.5117 (36.83×) |
| 4 | Per-layout | 4,850 | 0.9965 (8.14×) | 4,732 | 0.9850 (8.04×) | 418 | 4.1908 (34.21×) |
| 32 | Uniform | 4,960 | 0.2682 (2.19×) | 4,843 | 0.2678 (2.19×) | 197 | 0.3654 (2.98×) |
| 32 | Quadratic | 4,960 | 0.1566 (1.28×) | 4,843 | 0.1560 (1.27×) | 197 | 0.1792 (1.46×) |
| 32 | Two-piece | 4,956 | 0.1517 (1.24×) | 4,837 | 0.1510 (1.23×) | 207 | 0.1959 (1.60×) |
| 32 | Network | 4,960 | 0.2868 (2.34×) | 4,843 | 0.2870 (2.34×) | 197 | 0.4241 (3.46×) |
| 32 | Per-layout | 4,961 | 0.1699 (1.39×) | 4,843 | 0.1690 (1.38×) | 196 | 0.2011 (1.64×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s5.0_w0.02.npz)

<a name="separation-50-and-weight-005"></a>

### Separation 5.0 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=5.0, w=0.05](../figures/posterior_blobs/s5.0_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=5.0, w=0.05](../figures/posterior_blobs/s5.0_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=5.0, w=0.05](../figures/posterior_blobs/s5.0_w0.05.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.864% · 1.4087 (11.50×) | 46.323% · 1.4588 (11.91×) | 7.814% · 4.5875 (37.45×) |
| 4 | Quadratic | 46.376% · 0.7228 (5.90×) | 46.819% · 0.7404 (6.04×) | 6.805% · 1.4158 (11.56×) |
| 4 | Two-piece | 46.138% · 0.6005 (4.90×) | 46.490% · 0.6090 (4.97×) | 7.373% · 0.8611 (7.03×) |
| 4 | Network | 45.963% · 1.1471 (9.36×) | 46.413% · 1.1881 (9.70×) | 7.624% · 3.8598 (31.51×) |
| 4 | Per-layout | 46.071% · 1.0220 (8.34×) | 46.541% · 1.0605 (8.66×) | 7.388% · 3.2147 (26.24×) |
| 32 | Uniform | 47.080% · 0.2731 (2.23×) | 47.470% · 0.2772 (2.26×) | 5.450% · 0.3355 (2.74×) |
| 32 | Quadratic | 47.060% · 0.1584 (1.29×) | 47.470% · 0.1615 (1.32×) | 5.470% · 0.1692 (1.38×) |
| 32 | Two-piece | 47.030% · 0.1540 (1.26×) | 47.440% · 0.1571 (1.28×) | 5.530% · 0.1650 (1.35×) |
| 32 | Network | 47.080% · 0.2849 (2.33×) | 47.482% · 0.2904 (2.37×) | 5.438% · 0.3721 (3.04×) |
| 32 | Per-layout | 47.030% · 0.1606 (1.31×) | 47.460% · 0.1643 (1.34×) | 5.510% · 0.1605 (1.31×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,582 | 1.3987 (11.42×) | 4,628 | 1.4535 (11.87×) | 790 | 3.4989 (28.56×) |
| 4 | Quadratic | 4,637 | 0.7210 (5.89×) | 4,680 | 0.7364 (6.01×) | 683 | 1.2628 (10.31×) |
| 4 | Two-piece | 4,614 | 0.5989 (4.89×) | 4,649 | 0.6070 (4.95×) | 737 | 0.7467 (6.10×) |
| 4 | Network | 4,590 | 1.1407 (9.31×) | 4,640 | 1.1844 (9.67×) | 770 | 3.0781 (25.13×) |
| 4 | Per-layout | 4,603 | 1.0170 (8.30×) | 4,652 | 1.0612 (8.66×) | 745 | 2.6659 (21.76×) |
| 32 | Uniform | 4,708 | 0.2730 (2.23×) | 4,747 | 0.2772 (2.26×) | 545 | 0.3297 (2.69×) |
| 32 | Quadratic | 4,706 | 0.1584 (1.29×) | 4,747 | 0.1615 (1.32×) | 547 | 0.1670 (1.36×) |
| 32 | Two-piece | 4,703 | 0.1539 (1.26×) | 4,744 | 0.1570 (1.28×) | 553 | 0.1622 (1.32×) |
| 32 | Network | 4,708 | 0.2848 (2.33×) | 4,748 | 0.2902 (2.37×) | 544 | 0.3672 (3.00×) |
| 32 | Per-layout | 4,703 | 0.1606 (1.31×) | 4,746 | 0.1643 (1.34×) | 551 | 0.1587 (1.30×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s5.0_w0.05.npz)

<a name="separation-50-and-weight-01"></a>

### Separation 5.0 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=5.0, w=0.1](../figures/posterior_blobs/s5.0_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=5.0, w=0.1](../figures/posterior_blobs/s5.0_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=5.0, w=0.1](../figures/posterior_blobs/s5.0_w0.1.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.135% · 1.4805 (12.09×) | 43.593% · 1.4683 (11.99×) | 12.272% · 3.3105 (27.02×) |
| 4 | Quadratic | 44.570% · 0.7471 (6.10×) | 44.005% · 0.7461 (6.09×) | 11.425% · 1.1904 (9.72×) |
| 4 | Two-piece | 44.381% · 0.6196 (5.06×) | 43.654% · 0.6043 (4.93×) | 11.965% · 0.8240 (6.73×) |
| 4 | Network | 44.232% · 1.2396 (10.12×) | 43.645% · 1.2228 (9.98×) | 12.123% · 2.8119 (22.95×) |
| 4 | Per-layout | 44.269% · 1.1929 (9.74×) | 43.672% · 1.1753 (9.59×) | 12.059% · 2.6733 (21.82×) |
| 32 | Uniform | 45.180% · 0.2760 (2.25×) | 44.691% · 0.2779 (2.27×) | 10.129% · 0.3078 (2.51×) |
| 32 | Quadratic | 45.170% · 0.1600 (1.31×) | 44.670% · 0.1604 (1.31×) | 10.160% · 0.1688 (1.38×) |
| 32 | Two-piece | 45.150% · 0.1559 (1.27×) | 44.610% · 0.1552 (1.27×) | 10.240% · 0.1673 (1.37×) |
| 32 | Network | 45.180% · 0.2817 (2.30×) | 44.680% · 0.2826 (2.31×) | 10.140% · 0.3358 (2.74×) |
| 32 | Per-layout | 45.170% · 0.1626 (1.33×) | 44.680% · 0.1634 (1.33×) | 10.150% · 0.1716 (1.40×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,423 | 1.4909 (12.17×) | 4,358 | 1.4658 (11.97×) | 1,219 | 2.8670 (23.40×) |
| 4 | Quadratic | 4,458 | 0.7470 (6.10×) | 4,399 | 0.7424 (6.06×) | 1,143 | 1.1146 (9.10×) |
| 4 | Two-piece | 4,439 | 0.6185 (5.05×) | 4,366 | 0.6045 (4.93×) | 1,195 | 0.7485 (6.11×) |
| 4 | Network | 4,425 | 1.2410 (10.13×) | 4,361 | 1.2186 (9.95×) | 1,214 | 2.5045 (20.45×) |
| 4 | Per-layout | 4,432 | 1.1953 (9.76×) | 4,366 | 1.1720 (9.57×) | 1,202 | 2.3502 (19.19×) |
| 32 | Uniform | 4,518 | 0.2759 (2.25×) | 4,469 | 0.2778 (2.27×) | 1,013 | 0.3060 (2.50×) |
| 32 | Quadratic | 4,517 | 0.1600 (1.31×) | 4,467 | 0.1604 (1.31×) | 1,016 | 0.1677 (1.37×) |
| 32 | Two-piece | 4,515 | 0.1559 (1.27×) | 4,461 | 0.1553 (1.27×) | 1,024 | 0.1657 (1.35×) |
| 32 | Network | 4,518 | 0.2816 (2.30×) | 4,468 | 0.2826 (2.31×) | 1,014 | 0.3328 (2.72×) |
| 32 | Per-layout | 4,517 | 0.1626 (1.33×) | 4,468 | 0.1634 (1.33×) | 1,015 | 0.1706 (1.39×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s5.0_w0.1.npz)

<a name="separation-50-and-weight-02"></a>

### Separation 5.0 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=5.0, w=0.2](../figures/posterior_blobs/s5.0_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=5.0, w=0.2](../figures/posterior_blobs/s5.0_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=5.0, w=0.2](../figures/posterior_blobs/s5.0_w0.2.png)

**EM estimates** · Weight and variance (multiple of target) at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 38.837% · 1.5043 (12.28×) | 39.704% · 1.5200 (12.41×) | 21.460% · 2.4891 (20.32×) |
| 4 | Quadratic | 39.200% · 0.7486 (6.11×) | 40.187% · 0.7696 (6.28×) | 20.613% · 1.0021 (8.18×) |
| 4 | Two-piece | 39.099% · 0.6138 (5.01×) | 40.028% · 0.6234 (5.09×) | 20.873% · 0.7240 (5.91×) |
| 4 | Network | 38.927% · 1.2816 (10.46×) | 39.819% · 1.2994 (10.61×) | 21.254% · 2.1124 (17.24×) |
| 4 | Per-layout | 38.969% · 1.2134 (9.91×) | 39.872% · 1.2321 (10.06×) | 21.159% · 1.9725 (16.10×) |
| 32 | Uniform | 39.700% · 0.2764 (2.26×) | 40.603% · 0.2760 (2.25×) | 19.697% · 0.3062 (2.50×) |
| 32 | Quadratic | 39.680% · 0.1590 (1.30×) | 40.580% · 0.1587 (1.30×) | 19.740% · 0.1723 (1.41×) |
| 32 | Two-piece | 39.640% · 0.1542 (1.26×) | 40.550% · 0.1544 (1.26×) | 19.810% · 0.1689 (1.38×) |
| 32 | Network | 39.700% · 0.2755 (2.25×) | 40.620% · 0.2775 (2.26×) | 19.679% · 0.3077 (2.51×) |
| 32 | Per-layout | 39.480% · 0.3679 (3.00×) | 40.400% · 0.3716 (3.03×) | 20.120% · 0.4673 (3.81×) |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,895 | 1.5156 (12.37×) | 3,980 | 1.5338 (12.52×) | 2,125 | 2.2808 (18.62×) |
| 4 | Quadratic | 3,923 | 0.7519 (6.14×) | 4,021 | 0.7683 (6.27×) | 2,056 | 0.9595 (7.83×) |
| 4 | Two-piece | 3,910 | 0.6118 (4.99×) | 4,003 | 0.6202 (5.06×) | 2,087 | 0.7005 (5.72×) |
| 4 | Network | 3,900 | 1.2914 (10.54×) | 3,986 | 1.2998 (10.61×) | 2,114 | 1.9703 (16.08×) |
| 4 | Per-layout | 3,902 | 1.2178 (9.94×) | 3,991 | 1.2342 (10.08×) | 2,107 | 1.8598 (15.18×) |
| 32 | Uniform | 3,970 | 0.2764 (2.26×) | 4,061 | 0.2771 (2.26×) | 1,969 | 0.3036 (2.48×) |
| 32 | Quadratic | 3,968 | 0.1591 (1.30×) | 4,058 | 0.1587 (1.30×) | 1,974 | 0.1722 (1.41×) |
| 32 | Two-piece | 3,964 | 0.1542 (1.26×) | 4,055 | 0.1544 (1.26×) | 1,981 | 0.1687 (1.38×) |
| 32 | Network | 3,970 | 0.2755 (2.25×) | 4,062 | 0.2774 (2.26×) | 1,968 | 0.3075 (2.51×) |
| 32 | Per-layout | 3,948 | 0.3673 (3.00×) | 4,040 | 0.3706 (3.03×) | 2,012 | 0.4587 (3.74×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s5.0_w0.2.npz)

## Reproduction

From the repository root, with NumPy, SciPy, PyTorch and Matplotlib installed, run

    PYTHONPATH=src python3 -m experiments.posterior_blobs_experiment

Add `--reuse-samples` to keep the saved denoised coordinates and uniform draws, refit EM, replace labels and regenerate the plots and tables.

The [experiment script](../src/experiments/posterior_blobs_experiment.py) uses seed 940 with separate streams for noisy inputs and posterior draws per layout.
Each [NPZ archive](../results/posterior_blobs/samples/) contains the original generation parameters, `terminal` inputs, `label_uniforms`, and ten outputs.
For example, `two_piece_32` is the array of 10,000 denoised coordinate pairs, `two_piece_32_grid` gives its noise variances and `two_piece_32_labels` gives its sampled labels (0 left, 1 right, 2 rare).
The fixed centers are stored in `two_piece_32_em_means`. The estimates are stored in `two_piece_32_em_variances` and `two_piece_32_em_weights`.
Use `models.blob_em.posterior(points, means, variances, weights)` with those arrays to recover the probabilities.
