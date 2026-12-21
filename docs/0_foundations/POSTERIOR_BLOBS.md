# Blob membership and spread after denoising

We fit a separate three-component Gaussian mixture by **expectation-maximization (EM)** to each set of 10,000 denoised points.
Ten separations and five rare weights give 50 layouts. The variance comparison covers 11 schedules at 4 and 32 steps (1,100 fits). The weight plots, region counts and layout tables cover five of those schedules (500 fits). We **fix the three means at their ground-truth positions** and estimate only the weights and variances.

[Fitted weights](#fitted-weights-by-blob) · [Browse layouts](#layouts) · [Variance heatmaps](#absolute-variance-by-blob) · [Variance data](../../results/posterior_blobs/variance_comparison.csv) · [EM parameters](../../results/posterior_blobs/em_parameters.csv) · [Region counts](../../results/posterior_blobs/regions.csv) · [Sample variances](../../results/posterior_blobs/variances.csv) · [Reproduction](#reproduction)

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

![Fitted rare blob weights for all 500 runs](../../figures/posterior_blobs/rare_weight.png)

![Fitted left blob weights for all 500 runs](../../figures/posterior_blobs/left_weight.png)

![Fitted right blob weights for all 500 runs](../../figures/posterior_blobs/right_weight.png)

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

Each cell reports the median fitted per-axis variance across 50 layouts. The clean per-axis variance is **0.1225**.
EM uses posterior probabilities and squared distances from the fixed center. The sample variances use randomly drawn labels and deviations from each group's sample mean. Both quantities appear in the layout tables.

| Steps | Schedule | Left variance | Right variance | Rare variance |
|---:|:---|---:|---:|---:|
| 4 | Uniform | 1.3178 | 1.3125 | 1.1697 |
| 4 | Quadratic | 0.6679 | 0.6632 | 0.7198 |
| 4 | Power 1.5 | 0.5395 | 0.5419 | 0.6382 |
| 4 | Power 2 | 0.6133 | 0.6121 | 0.6988 |
| 4 | Power 4 | 1.0476 | 1.0494 | 1.1872 |
| 4 | EDM 7 | 1.5236 | 1.5453 | 1.7560 |
| 4 | Geometric | 0.8909 | 0.8850 | 0.9988 |
| 4 | Two-piece | 0.5242 | 0.5188 | 0.6280 |
| 4 | Shared | 0.5081 | 0.5020 | 0.5776 |
| 4 | Network | 0.5788 | 0.5725 | 0.8653 |
| 4 | Per-layout | 0.5906 | 0.5742 | 0.8448 |
| 32 | Uniform | 0.2844 | 0.2860 | 0.3098 |
| 32 | Quadratic | 0.1591 | 0.1589 | 0.1730 |
| 32 | Power 1.5 | 0.1535 | 0.1532 | 0.1637 |
| 32 | Power 2 | 0.1547 | 0.1541 | 0.1653 |
| 32 | Power 4 | 0.1687 | 0.1690 | 0.1837 |
| 32 | EDM 7 | 0.1707 | 0.1719 | 0.1856 |
| 32 | Geometric | 0.1531 | 0.1537 | 0.1627 |
| 32 | Two-piece | 0.1513 | 0.1510 | 0.1616 |
| 32 | Shared | 0.1480 | 0.1482 | 0.1539 |
| 32 | Network | 0.1500 | 0.1517 | 0.1713 |
| 32 | Per-layout | 0.1525 | 0.1536 | 0.1773 |

## Absolute variance by blob

Each heatmap compares [eight hand-designed and three learned schedules](FACTOR_SWEEP.md#hand-designed-and-learned-step-schedules) at **4 and 32 steps**.
Each cell shows the fitted EM variance per axis, rounded to three decimal places. Rows show separation and columns show initial rare weight.
All three figures use the same logarithmic color scale. Select a figure to see it at full resolution or [download the values](../../results/posterior_blobs/variance_comparison.csv).

### Left common blob

[![Left common blob absolute variance across 11 schedules at 4 and 32 steps](../../figures/posterior_blobs/left_variance.png)](../../figures/posterior_blobs/left_variance.png)

### Right common blob

[![Right common blob absolute variance across 11 schedules at 4 and 32 steps](../../figures/posterior_blobs/right_variance.png)](../../figures/posterior_blobs/right_variance.png)

### Rare blob

[![Rare blob absolute variance across 11 schedules at 4 and 32 steps](../../figures/posterior_blobs/rare_variance.png)](../../figures/posterior_blobs/rare_variance.png)

## How a point gets its color

The [EM implementation](../../src/models/blob_em.py) uses one initialization per run. The first E-step uses means $(-s,0)$, $(s,0)$ and $(0,s)$, per-axis variances $0.35^2=0.1225$ and weights $((1-w)/2,(1-w)/2,w)$.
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

The [starter generator](../../src/starter/generate_data.py) draws from the mixture with variance $0.35^2+16$ per axis.
The [starter sampler](../../src/starter/starter.py) uses the exact score and explicit Euler steps from added variance 16 to 0.
All 22 runs within a layout share the same 10,000 noisy inputs. The ten runs in the layout tables also share one independent uniform draw per point for sampling posterior labels.
The variance comparison reuses those ten EM fits and fits the other six schedules at both step counts using the same fixed means.

The [factor sweep](FACTOR_SWEEP.md) defines the schedules. Uniform spaces steps equally in variance, quadratic spaces them equally in noise standard deviation, and two-piece splits the steps equally between noise levels 4 to 1 and 1 to 0.
Shared uses one learned grid per step count across all layouts. Network predicts the grid from the layout. Per-layout fits one grid for each layout and step count.
All three learned methods trained against a smoothed nearest-mean region objective. The labels here come from the fitted EM posterior.

We reused the saved networks and the [shared and per-layout grids](../../results/learned_schedule/schedules.json) from the factor sweep.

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

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.005](../../figures/posterior_blobs/s0.4_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.005](../../figures/posterior_blobs/s0.4_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.005](../../figures/posterior_blobs/s0.4_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.833% · 1.2276 | 46.946% · 1.3580 | 3.220% · 0.8993 |
| 4 | Quadratic | 50.590% · 0.6325 | 48.423% · 0.6752 | 0.988% · 0.4861 |
| 4 | Two-piece | 50.964% · 0.5424 | 48.962% · 0.5703 | 0.074% · 1.6641 |
| 4 | Network | 50.998% · 0.6242 | 48.963% · 0.6580 | 0.039% · 1.0717 |
| 4 | Per-layout | 51.003% · 0.6366 | 48.957% · 0.6713 | 0.040% · 1.0423 |
| 32 | Uniform | 49.977% · 0.2602 | 48.450% · 0.2713 | 1.573% · 0.1387 |
| 32 | Quadratic | 50.603% · 0.1539 | 49.270% · 0.1580 | 0.127% · 0.5974 |
| 32 | Two-piece | 50.598% · 0.1486 | 49.282% · 0.1524 | 0.121% · 0.5882 |
| 32 | Network | 50.601% · 0.1500 | 49.283% · 0.1538 | 0.117% · 0.6009 |
| 32 | Per-layout | 50.601% · 0.1506 | 49.282% · 0.1544 | 0.117% · 0.6033 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 5,032 | 1.2020 | 4,674 | 1.3852 | 294 | 0.9569 |
| 4 | Quadratic | 5,100 | 0.6232 | 4,794 | 0.6850 | 106 | 0.5138 |
| 4 | Two-piece | 5,117 | 0.5361 | 4,877 | 0.5756 | 6 | 1.6344 |
| 4 | Network | 5,130 | 0.6165 | 4,865 | 0.6642 | 5 | 1.8143 |
| 4 | Per-layout | 5,137 | 0.6295 | 4,858 | 0.6777 | 5 | 1.8497 |
| 32 | Uniform | 5,037 | 0.2579 | 4,807 | 0.2696 | 156 | 0.1557 |
| 32 | Quadratic | 5,082 | 0.1529 | 4,907 | 0.1567 | 11 | 0.5436 |
| 32 | Two-piece | 5,080 | 0.1481 | 4,909 | 0.1512 | 11 | 0.5311 |
| 32 | Network | 5,077 | 0.1494 | 4,912 | 0.1526 | 11 | 0.5364 |
| 32 | Per-layout | 5,076 | 0.1499 | 4,913 | 0.1533 | 11 | 0.5382 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.4_w0.005.npz)

<a name="separation-04-and-weight-002"></a>

### Separation 0.4 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.02](../../figures/posterior_blobs/s0.4_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.02](../../figures/posterior_blobs/s0.4_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.02](../../figures/posterior_blobs/s0.4_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.291% · 1.2659 | 48.272% · 1.2350 | 7.437% · 1.5043 |
| 4 | Quadratic | 46.472% · 0.6474 | 49.495% · 0.6361 | 4.034% · 0.7770 |
| 4 | Two-piece | 47.830% · 0.5557 | 50.633% · 0.5471 | 1.537% · 0.7719 |
| 4 | Network | 47.977% · 0.6552 | 50.935% · 0.6453 | 1.088% · 0.9122 |
| 4 | Per-layout | 47.978% · 0.6519 | 50.930% · 0.6421 | 1.092% · 0.9085 |
| 32 | Uniform | 46.899% · 0.2630 | 49.115% · 0.2597 | 3.986% · 0.2687 |
| 32 | Quadratic | 47.885% · 0.1555 | 49.784% · 0.1540 | 2.331% · 0.1927 |
| 32 | Two-piece | 48.028% · 0.1501 | 49.903% · 0.1488 | 2.069% · 0.1993 |
| 32 | Network | 48.156% · 0.1525 | 50.032% · 0.1512 | 1.812% · 0.2156 |
| 32 | Per-layout | 48.164% · 0.1531 | 50.041% · 0.1518 | 1.795% · 0.2175 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,476 | 1.2804 | 4,766 | 1.2318 | 758 | 1.3808 |
| 4 | Quadratic | 4,689 | 0.6546 | 4,906 | 0.6308 | 405 | 0.7282 |
| 4 | Two-piece | 4,849 | 0.5637 | 4,997 | 0.5394 | 154 | 0.7024 |
| 4 | Network | 4,860 | 0.6641 | 5,034 | 0.6351 | 106 | 0.8327 |
| 4 | Per-layout | 4,859 | 0.6609 | 5,033 | 0.6314 | 108 | 0.8310 |
| 32 | Uniform | 4,689 | 0.2613 | 4,893 | 0.2558 | 418 | 0.2485 |
| 32 | Quadratic | 4,796 | 0.1561 | 4,952 | 0.1531 | 252 | 0.1740 |
| 32 | Two-piece | 4,801 | 0.1507 | 4,986 | 0.1482 | 213 | 0.1839 |
| 32 | Network | 4,811 | 0.1532 | 4,996 | 0.1505 | 193 | 0.1952 |
| 32 | Per-layout | 4,816 | 0.1538 | 4,993 | 0.1511 | 191 | 0.1975 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.4_w0.02.npz)

<a name="separation-04-and-weight-005"></a>

### Separation 0.4 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.05](../../figures/posterior_blobs/s0.4_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.05](../../figures/posterior_blobs/s0.4_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.05](../../figures/posterior_blobs/s0.4_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.834% · 1.2835 | 45.845% · 1.3247 | 5.321% · 0.9150 |
| 4 | Quadratic | 49.297% · 0.6543 | 47.084% · 0.6668 | 3.619% · 0.5169 |
| 4 | Two-piece | 50.242% · 0.5579 | 48.256% · 0.5654 | 1.502% · 0.7252 |
| 4 | Network | 50.597% · 0.6907 | 48.475% · 0.7003 | 0.928% · 0.8995 |
| 4 | Per-layout | 50.590% · 0.6830 | 48.477% · 0.6924 | 0.934% · 0.8916 |
| 32 | Uniform | 48.019% · 0.2672 | 46.519% · 0.2700 | 5.463% · 0.1926 |
| 32 | Quadratic | 48.295% · 0.1568 | 47.170% · 0.1581 | 4.535% · 0.1573 |
| 32 | Two-piece | 48.444% · 0.1514 | 47.341% · 0.1527 | 4.215% · 0.1627 |
| 32 | Network | 48.651% · 0.1558 | 47.533% · 0.1570 | 3.816% · 0.1822 |
| 32 | Per-layout | 48.678% · 0.1569 | 47.556% · 0.1581 | 3.766% · 0.1855 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,829 | 1.2864 | 4,593 | 1.3215 | 578 | 0.9340 |
| 4 | Quadratic | 4,857 | 0.6569 | 4,752 | 0.6690 | 391 | 0.5134 |
| 4 | Two-piece | 4,976 | 0.5613 | 4,842 | 0.5685 | 182 | 0.6812 |
| 4 | Network | 5,004 | 0.6907 | 4,872 | 0.7024 | 124 | 0.8377 |
| 4 | Per-layout | 5,002 | 0.6835 | 4,874 | 0.6943 | 124 | 0.8294 |
| 32 | Uniform | 4,766 | 0.2710 | 4,636 | 0.2682 | 598 | 0.1991 |
| 32 | Quadratic | 4,824 | 0.1582 | 4,683 | 0.1580 | 493 | 0.1608 |
| 32 | Two-piece | 4,849 | 0.1531 | 4,696 | 0.1523 | 455 | 0.1654 |
| 32 | Network | 4,877 | 0.1574 | 4,706 | 0.1562 | 417 | 0.1853 |
| 32 | Per-layout | 4,881 | 0.1584 | 4,708 | 0.1576 | 411 | 0.1876 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.4_w0.05.npz)

<a name="separation-04-and-weight-01"></a>

### Separation 0.4 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.1](../../figures/posterior_blobs/s0.4_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.1](../../figures/posterior_blobs/s0.4_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.1](../../figures/posterior_blobs/s0.4_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 46.358% · 1.3149 | 42.971% · 1.3065 | 10.671% · 1.3773 |
| 4 | Quadratic | 46.668% · 0.6723 | 44.142% · 0.6670 | 9.190% · 0.7212 |
| 4 | Two-piece | 47.487% · 0.5760 | 45.097% · 0.5721 | 7.416% · 0.6894 |
| 4 | Network | 47.945% · 0.7604 | 45.282% · 0.7568 | 6.773% · 0.9104 |
| 4 | Per-layout | 47.961% · 0.7583 | 45.301% · 0.7547 | 6.738% · 0.9085 |
| 32 | Uniform | 45.629% · 0.2746 | 43.803% · 0.2718 | 10.569% · 0.2684 |
| 32 | Quadratic | 45.997% · 0.1627 | 44.305% · 0.1610 | 9.698% · 0.1745 |
| 32 | Two-piece | 46.133% · 0.1572 | 44.435% · 0.1557 | 9.432% · 0.1732 |
| 32 | Network | 46.348% · 0.1647 | 44.629% · 0.1632 | 9.023% · 0.1899 |
| 32 | Per-layout | 46.791% · 0.1953 | 45.016% · 0.1937 | 8.193% · 0.2433 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,612 | 1.3487 | 4,317 | 1.2677 | 1,071 | 1.3954 |
| 4 | Quadratic | 4,657 | 0.6834 | 4,439 | 0.6509 | 904 | 0.7458 |
| 4 | Two-piece | 4,737 | 0.5852 | 4,528 | 0.5616 | 735 | 0.7206 |
| 4 | Network | 4,797 | 0.7719 | 4,526 | 0.7392 | 677 | 0.9467 |
| 4 | Per-layout | 4,799 | 0.7698 | 4,524 | 0.7374 | 677 | 0.9444 |
| 32 | Uniform | 4,541 | 0.2786 | 4,374 | 0.2680 | 1,085 | 0.2691 |
| 32 | Quadratic | 4,597 | 0.1654 | 4,415 | 0.1590 | 988 | 0.1822 |
| 32 | Two-piece | 4,601 | 0.1597 | 4,445 | 0.1541 | 954 | 0.1804 |
| 32 | Network | 4,623 | 0.1675 | 4,462 | 0.1619 | 915 | 0.1968 |
| 32 | Per-layout | 4,660 | 0.1986 | 4,526 | 0.1918 | 814 | 0.2542 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.4_w0.1.npz)

<a name="separation-04-and-weight-02"></a>

### Separation 0.4 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.4, w=0.2](../../figures/posterior_blobs/s0.4_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.4, w=0.2](../../figures/posterior_blobs/s0.4_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=0.4, w=0.2](../../figures/posterior_blobs/s0.4_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 40.175% · 1.2912 | 42.649% · 1.2051 | 17.176% · 1.4437 |
| 4 | Quadratic | 40.659% · 0.6570 | 42.571% · 0.6252 | 16.771% · 0.7276 |
| 4 | Two-piece | 41.444% · 0.5654 | 43.277% · 0.5424 | 15.280% · 0.6513 |
| 4 | Network | 41.962% · 0.8275 | 44.084% · 0.7934 | 13.953% · 0.9446 |
| 4 | Per-layout | 41.107% · 0.6685 | 43.035% · 0.6395 | 15.858% · 0.7633 |
| 32 | Uniform | 39.952% · 0.2666 | 41.431% · 0.2584 | 18.617% · 0.2713 |
| 32 | Quadratic | 40.138% · 0.1584 | 41.561% · 0.1550 | 18.300% · 0.1654 |
| 32 | Two-piece | 40.231% · 0.1533 | 41.659% · 0.1500 | 18.109% · 0.1621 |
| 32 | Network | 40.473% · 0.1655 | 41.912% · 0.1618 | 17.615% · 0.1817 |
| 32 | Per-layout | 40.484% · 0.1966 | 41.930% · 0.1916 | 17.586% · 0.2222 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,040 | 1.2952 | 4,253 | 1.2036 | 1,707 | 1.4418 |
| 4 | Quadratic | 4,079 | 0.6564 | 4,242 | 0.6241 | 1,679 | 0.7338 |
| 4 | Two-piece | 4,164 | 0.5620 | 4,279 | 0.5383 | 1,557 | 0.6599 |
| 4 | Network | 4,206 | 0.8243 | 4,371 | 0.7970 | 1,423 | 0.9325 |
| 4 | Per-layout | 4,134 | 0.6669 | 4,264 | 0.6394 | 1,602 | 0.7658 |
| 32 | Uniform | 3,997 | 0.2657 | 4,117 | 0.2595 | 1,886 | 0.2760 |
| 32 | Quadratic | 4,014 | 0.1569 | 4,146 | 0.1557 | 1,840 | 0.1688 |
| 32 | Two-piece | 4,024 | 0.1521 | 4,165 | 0.1513 | 1,811 | 0.1654 |
| 32 | Network | 4,044 | 0.1637 | 4,185 | 0.1618 | 1,771 | 0.1861 |
| 32 | Per-layout | 4,053 | 0.1947 | 4,173 | 0.1913 | 1,774 | 0.2231 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.4_w0.2.npz)

<a name="separation-06-and-weight-0005"></a>

### Separation 0.6 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.005](../../figures/posterior_blobs/s0.6_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.005](../../figures/posterior_blobs/s0.6_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.005](../../figures/posterior_blobs/s0.6_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.773% · 1.2850 | 48.124% · 1.2834 | 4.103% · 1.0981 |
| 4 | Quadratic | 49.482% · 0.6557 | 49.691% · 0.6571 | 0.828% · 0.6505 |
| 4 | Two-piece | 49.912% · 0.5532 | 50.046% · 0.5551 | 0.042% · 0.8960 |
| 4 | Network | 49.919% · 0.6116 | 50.047% · 0.6137 | 0.034% · 1.0442 |
| 4 | Per-layout | 49.920% · 0.6044 | 50.047% · 0.6065 | 0.034% · 1.0330 |
| 32 | Uniform | 49.004% · 0.2695 | 49.066% · 0.2700 | 1.930% · 0.1283 |
| 32 | Quadratic | 49.822% · 0.1576 | 49.690% · 0.1576 | 0.488% · 0.1042 |
| 32 | Two-piece | 49.920% · 0.1510 | 49.759% · 0.1509 | 0.322% · 0.1353 |
| 32 | Network | 49.969% · 0.1509 | 49.801% · 0.1509 | 0.231% · 0.1656 |
| 32 | Per-layout | 49.967% · 0.1508 | 49.799% · 0.1507 | 0.234% · 0.1636 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,714 | 1.2814 | 4,894 | 1.2954 | 392 | 1.0906 |
| 4 | Quadratic | 4,918 | 0.6558 | 5,006 | 0.6593 | 76 | 0.5981 |
| 4 | Two-piece | 4,930 | 0.5520 | 5,065 | 0.5570 | 5 | 0.5986 |
| 4 | Network | 4,932 | 0.6097 | 5,063 | 0.6139 | 5 | 0.6543 |
| 4 | Per-layout | 4,933 | 0.6018 | 5,063 | 0.6059 | 4 | 0.8445 |
| 32 | Uniform | 4,857 | 0.2702 | 4,980 | 0.2723 | 163 | 0.1317 |
| 32 | Quadratic | 4,974 | 0.1594 | 4,988 | 0.1584 | 38 | 0.1210 |
| 32 | Two-piece | 4,985 | 0.1528 | 4,990 | 0.1518 | 25 | 0.1572 |
| 32 | Network | 4,995 | 0.1527 | 4,988 | 0.1515 | 17 | 0.1727 |
| 32 | Per-layout | 4,995 | 0.1525 | 4,988 | 0.1514 | 17 | 0.1725 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.6_w0.005.npz)

<a name="separation-06-and-weight-002"></a>

### Separation 0.6 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.02](../../figures/posterior_blobs/s0.6_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.02](../../figures/posterior_blobs/s0.6_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.02](../../figures/posterior_blobs/s0.6_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.956% · 1.2760 | 47.492% · 1.2696 | 6.552% · 1.3706 |
| 4 | Quadratic | 47.816% · 0.6530 | 49.033% · 0.6542 | 3.151% · 0.8138 |
| 4 | Two-piece | 48.235% · 0.5511 | 49.390% · 0.5540 | 2.375% · 0.9212 |
| 4 | Network | 48.239% · 0.6069 | 49.422% · 0.6099 | 2.339% · 1.0354 |
| 4 | Per-layout | 48.261% · 0.5966 | 49.437% · 0.5996 | 2.301% · 1.0214 |
| 32 | Uniform | 47.608% · 0.2695 | 48.573% · 0.2708 | 3.819% · 0.1957 |
| 32 | Quadratic | 48.261% · 0.1569 | 49.026% · 0.1576 | 2.713% · 0.1762 |
| 32 | Two-piece | 48.359% · 0.1501 | 49.078% · 0.1507 | 2.563% · 0.1844 |
| 32 | Network | 48.405% · 0.1498 | 49.110% · 0.1504 | 2.486% · 0.1940 |
| 32 | Per-layout | 48.404% · 0.1499 | 49.110% · 0.1505 | 2.486% · 0.1944 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,631 | 1.2746 | 4,707 | 1.2581 | 662 | 1.3812 |
| 4 | Quadratic | 4,798 | 0.6591 | 4,877 | 0.6415 | 325 | 0.8473 |
| 4 | Two-piece | 4,846 | 0.5582 | 4,916 | 0.5452 | 238 | 0.9575 |
| 4 | Network | 4,850 | 0.6160 | 4,917 | 0.5990 | 233 | 1.0901 |
| 4 | Per-layout | 4,853 | 0.6038 | 4,916 | 0.5884 | 231 | 1.0835 |
| 32 | Uniform | 4,770 | 0.2724 | 4,835 | 0.2726 | 395 | 0.2015 |
| 32 | Quadratic | 4,814 | 0.1577 | 4,919 | 0.1574 | 267 | 0.1854 |
| 32 | Two-piece | 4,822 | 0.1511 | 4,931 | 0.1509 | 247 | 0.1928 |
| 32 | Network | 4,823 | 0.1505 | 4,936 | 0.1507 | 241 | 0.2023 |
| 32 | Per-layout | 4,823 | 0.1505 | 4,936 | 0.1508 | 241 | 0.2024 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.6_w0.02.npz)

<a name="separation-06-and-weight-005"></a>

### Separation 0.6 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.05](../../figures/posterior_blobs/s0.6_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.05](../../figures/posterior_blobs/s0.6_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.05](../../figures/posterior_blobs/s0.6_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.044% · 1.2639 | 45.742% · 1.2840 | 6.214% · 1.3090 |
| 4 | Quadratic | 48.662% · 0.6532 | 46.844% · 0.6555 | 4.493% · 0.7513 |
| 4 | Two-piece | 48.652% · 0.5564 | 46.998% · 0.5536 | 4.349% · 0.8182 |
| 4 | Network | 48.744% · 0.6261 | 47.078% · 0.6227 | 4.178% · 0.9447 |
| 4 | Per-layout | 48.735% · 0.6221 | 47.071% · 0.6186 | 4.194% · 0.9388 |
| 32 | Uniform | 47.528% · 0.2687 | 46.295% · 0.2676 | 6.177% · 0.2342 |
| 32 | Quadratic | 47.549% · 0.1564 | 46.741% · 0.1550 | 5.710% · 0.1631 |
| 32 | Two-piece | 47.580% · 0.1497 | 46.810% · 0.1482 | 5.610% · 0.1637 |
| 32 | Network | 47.607% · 0.1500 | 46.843% · 0.1484 | 5.549% · 0.1695 |
| 32 | Per-layout | 47.605% · 0.1495 | 46.843% · 0.1480 | 5.552% · 0.1685 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,853 | 1.2659 | 4,557 | 1.2839 | 590 | 1.3082 |
| 4 | Quadratic | 4,930 | 0.6627 | 4,648 | 0.6435 | 422 | 0.7584 |
| 4 | Two-piece | 4,907 | 0.5582 | 4,675 | 0.5388 | 418 | 0.8304 |
| 4 | Network | 4,911 | 0.6290 | 4,684 | 0.6054 | 405 | 0.9600 |
| 4 | Per-layout | 4,913 | 0.6240 | 4,680 | 0.6009 | 407 | 0.9542 |
| 32 | Uniform | 4,783 | 0.2705 | 4,634 | 0.2675 | 583 | 0.2451 |
| 32 | Quadratic | 4,751 | 0.1572 | 4,711 | 0.1566 | 538 | 0.1692 |
| 32 | Two-piece | 4,757 | 0.1505 | 4,716 | 0.1492 | 527 | 0.1680 |
| 32 | Network | 4,757 | 0.1506 | 4,721 | 0.1497 | 522 | 0.1741 |
| 32 | Per-layout | 4,757 | 0.1503 | 4,722 | 0.1493 | 521 | 0.1730 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.6_w0.05.npz)

<a name="separation-06-and-weight-01"></a>

### Separation 0.6 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.1](../../figures/posterior_blobs/s0.6_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.1](../../figures/posterior_blobs/s0.6_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.1](../../figures/posterior_blobs/s0.6_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 46.461% · 1.2876 | 43.751% · 1.2550 | 9.789% · 1.1348 |
| 4 | Quadratic | 46.783% · 0.6570 | 44.905% · 0.6388 | 8.313% · 0.6918 |
| 4 | Two-piece | 46.834% · 0.5586 | 45.202% · 0.5418 | 7.964% · 0.7352 |
| 4 | Network | 47.092% · 0.6519 | 45.344% · 0.6318 | 7.564% · 0.8840 |
| 4 | Per-layout | 47.088% · 0.6324 | 45.366% · 0.6129 | 7.545% · 0.8591 |
| 32 | Uniform | 45.669% · 0.2696 | 44.495% · 0.2627 | 9.836% · 0.2382 |
| 32 | Quadratic | 45.584% · 0.1569 | 44.801% · 0.1532 | 9.615% · 0.1599 |
| 32 | Two-piece | 45.604% · 0.1501 | 44.859% · 0.1466 | 9.537% · 0.1584 |
| 32 | Network | 45.631% · 0.1514 | 44.894% · 0.1478 | 9.475% · 0.1644 |
| 32 | Per-layout | 45.633% · 0.1514 | 44.896% · 0.1478 | 9.471% · 0.1644 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,625 | 1.2656 | 4,421 | 1.2701 | 954 | 1.1208 |
| 4 | Quadratic | 4,696 | 0.6492 | 4,503 | 0.6373 | 801 | 0.7062 |
| 4 | Two-piece | 4,705 | 0.5516 | 4,553 | 0.5431 | 742 | 0.7275 |
| 4 | Network | 4,725 | 0.6415 | 4,568 | 0.6347 | 707 | 0.8686 |
| 4 | Per-layout | 4,727 | 0.6224 | 4,569 | 0.6139 | 704 | 0.8460 |
| 32 | Uniform | 4,592 | 0.2709 | 4,437 | 0.2660 | 971 | 0.2366 |
| 32 | Quadratic | 4,571 | 0.1560 | 4,486 | 0.1535 | 943 | 0.1587 |
| 32 | Two-piece | 4,571 | 0.1492 | 4,493 | 0.1482 | 936 | 0.1568 |
| 32 | Network | 4,575 | 0.1508 | 4,492 | 0.1489 | 933 | 0.1627 |
| 32 | Per-layout | 4,575 | 0.1507 | 4,492 | 0.1489 | 933 | 0.1627 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.6_w0.1.npz)

<a name="separation-06-and-weight-02"></a>

### Separation 0.6 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.6, w=0.2](../../figures/posterior_blobs/s0.6_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.6, w=0.2](../../figures/posterior_blobs/s0.6_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=0.6, w=0.2](../../figures/posterior_blobs/s0.6_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.512% · 1.1850 | 41.905% · 1.2633 | 18.583% · 1.4688 |
| 4 | Quadratic | 40.037% · 0.6246 | 42.019% · 0.6588 | 17.944% · 0.7464 |
| 4 | Two-piece | 40.349% · 0.5373 | 42.292% · 0.5660 | 17.359% · 0.7022 |
| 4 | Network | 40.715% · 0.6691 | 42.759% · 0.7033 | 16.527% · 0.8929 |
| 4 | Per-layout | 40.759% · 0.7710 | 42.880% · 0.8096 | 16.360% · 1.0212 |
| 32 | Uniform | 39.461% · 0.2592 | 41.096% · 0.2731 | 19.443% · 0.2642 |
| 32 | Quadratic | 39.668% · 0.1522 | 40.991% · 0.1604 | 19.341% · 0.1602 |
| 32 | Two-piece | 39.741% · 0.1459 | 41.017% · 0.1538 | 19.242% · 0.1559 |
| 32 | Network | 39.809% · 0.1492 | 41.079% · 0.1574 | 19.113% · 0.1630 |
| 32 | Per-layout | 40.003% · 0.2181 | 41.442% · 0.2306 | 18.554% · 0.2783 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,981 | 1.2122 | 4,205 | 1.2481 | 1,814 | 1.4539 |
| 4 | Quadratic | 4,026 | 0.6389 | 4,235 | 0.6547 | 1,739 | 0.7296 |
| 4 | Two-piece | 4,039 | 0.5479 | 4,280 | 0.5600 | 1,681 | 0.6986 |
| 4 | Network | 4,063 | 0.6812 | 4,336 | 0.6987 | 1,601 | 0.8820 |
| 4 | Per-layout | 4,065 | 0.7858 | 4,355 | 0.8001 | 1,580 | 1.0089 |
| 32 | Uniform | 3,935 | 0.2610 | 4,160 | 0.2785 | 1,905 | 0.2579 |
| 32 | Quadratic | 3,989 | 0.1550 | 4,102 | 0.1619 | 1,909 | 0.1605 |
| 32 | Two-piece | 3,996 | 0.1477 | 4,096 | 0.1536 | 1,908 | 0.1572 |
| 32 | Network | 4,001 | 0.1508 | 4,100 | 0.1570 | 1,899 | 0.1635 |
| 32 | Per-layout | 4,030 | 0.2215 | 4,144 | 0.2320 | 1,826 | 0.2690 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.6_w0.2.npz)

<a name="separation-08-and-weight-0005"></a>

### Separation 0.8 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.005](../../figures/posterior_blobs/s0.8_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.005](../../figures/posterior_blobs/s0.8_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.005](../../figures/posterior_blobs/s0.8_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 50.227% · 1.3207 | 48.274% · 1.2430 | 1.499% · 0.2138 |
| 4 | Quadratic | 50.646% · 0.6708 | 49.318% · 0.6364 | 0.036% · 0.8275 |
| 4 | Two-piece | 50.231% · 0.5424 | 49.112% · 0.5158 | 0.657% · 1.1404 |
| 4 | Network | 50.125% · 0.5722 | 48.995% · 0.5442 | 0.880% · 1.2616 |
| 4 | Per-layout | 50.140% · 0.5659 | 49.017% · 0.5383 | 0.843% · 1.2489 |
| 32 | Uniform | 50.122% · 0.2873 | 49.187% · 0.2751 | 0.690% · 0.0788 |
| 32 | Quadratic | 50.263% · 0.1636 | 49.306% · 0.1564 | 0.432% · 0.1634 |
| 32 | Two-piece | 50.265% · 0.1544 | 49.297% · 0.1476 | 0.438% · 0.1752 |
| 32 | Network | 50.264% · 0.1528 | 49.295% · 0.1461 | 0.441% · 0.1845 |
| 32 | Per-layout | 50.267% · 0.1526 | 49.297% · 0.1460 | 0.435% · 0.1837 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 5,010 | 1.3175 | 4,834 | 1.2689 | 156 | 0.1838 |
| 4 | Quadratic | 5,098 | 0.6742 | 4,901 | 0.6501 | 1 | Undefined (n < 2) |
| 4 | Two-piece | 5,007 | 0.5431 | 4,927 | 0.5220 | 66 | 1.1159 |
| 4 | Network | 4,995 | 0.5704 | 4,917 | 0.5474 | 88 | 1.2746 |
| 4 | Per-layout | 5,000 | 0.5651 | 4,915 | 0.5399 | 85 | 1.2597 |
| 32 | Uniform | 4,999 | 0.2849 | 4,936 | 0.2762 | 65 | 0.0750 |
| 32 | Quadratic | 5,016 | 0.1641 | 4,944 | 0.1577 | 40 | 0.1617 |
| 32 | Two-piece | 5,016 | 0.1546 | 4,942 | 0.1485 | 42 | 0.1631 |
| 32 | Network | 5,018 | 0.1530 | 4,941 | 0.1469 | 41 | 0.1739 |
| 32 | Per-layout | 5,018 | 0.1529 | 4,941 | 0.1467 | 41 | 0.1737 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.8_w0.005.npz)

<a name="separation-08-and-weight-002"></a>

### Separation 0.8 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.02](../../figures/posterior_blobs/s0.8_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.02](../../figures/posterior_blobs/s0.8_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.02](../../figures/posterior_blobs/s0.8_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 46.810% · 1.2057 | 49.561% · 1.2429 | 3.629% · 1.5731 |
| 4 | Quadratic | 47.904% · 0.6225 | 50.175% · 0.6411 | 1.920% · 0.9739 |
| 4 | Two-piece | 47.196% · 0.4999 | 49.406% · 0.5184 | 3.397% · 1.0160 |
| 4 | Network | 47.065% · 0.5166 | 49.293% · 0.5364 | 3.642% · 1.1008 |
| 4 | Per-layout | 47.105% · 0.5125 | 49.324% · 0.5320 | 3.571% · 1.0921 |
| 32 | Uniform | 47.901% · 0.2685 | 49.833% · 0.2765 | 2.266% · 0.2404 |
| 32 | Quadratic | 48.035% · 0.1522 | 49.730% · 0.1568 | 2.235% · 0.1806 |
| 32 | Two-piece | 48.047% · 0.1436 | 49.707% · 0.1479 | 2.246% · 0.1827 |
| 32 | Network | 48.060% · 0.1416 | 49.707% · 0.1459 | 2.232% · 0.1847 |
| 32 | Per-layout | 48.057% · 0.1418 | 49.704% · 0.1460 | 2.238% · 0.1856 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,645 | 1.1923 | 4,998 | 1.2633 | 357 | 1.5172 |
| 4 | Quadratic | 4,777 | 0.6243 | 5,034 | 0.6441 | 189 | 0.8395 |
| 4 | Two-piece | 4,687 | 0.4928 | 4,984 | 0.5200 | 329 | 0.9910 |
| 4 | Network | 4,672 | 0.5079 | 4,970 | 0.5350 | 358 | 1.0929 |
| 4 | Per-layout | 4,679 | 0.5038 | 4,968 | 0.5280 | 353 | 1.0910 |
| 32 | Uniform | 4,767 | 0.2684 | 5,001 | 0.2753 | 232 | 0.2383 |
| 32 | Quadratic | 4,796 | 0.1527 | 4,966 | 0.1560 | 238 | 0.1741 |
| 32 | Two-piece | 4,799 | 0.1442 | 4,961 | 0.1471 | 240 | 0.1727 |
| 32 | Network | 4,791 | 0.1412 | 4,971 | 0.1457 | 238 | 0.1758 |
| 32 | Per-layout | 4,792 | 0.1414 | 4,970 | 0.1457 | 238 | 0.1761 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.8_w0.02.npz)

<a name="separation-08-and-weight-005"></a>

### Separation 0.8 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.05](../../figures/posterior_blobs/s0.8_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.05](../../figures/posterior_blobs/s0.8_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.05](../../figures/posterior_blobs/s0.8_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.240% · 1.2437 | 46.063% · 1.2698 | 9.697% · 1.3607 |
| 4 | Quadratic | 45.759% · 0.6390 | 47.136% · 0.6504 | 7.105% · 0.8186 |
| 4 | Two-piece | 45.203% · 0.5185 | 46.335% · 0.5285 | 8.462% · 0.8449 |
| 4 | Network | 45.147% · 0.5392 | 46.261% · 0.5498 | 8.592% · 0.9232 |
| 4 | Per-layout | 45.149% · 0.5376 | 46.262% · 0.5482 | 8.589% · 0.9198 |
| 32 | Uniform | 46.243% · 0.2753 | 47.165% · 0.2786 | 6.592% · 0.2553 |
| 32 | Quadratic | 46.485% · 0.1558 | 47.102% · 0.1571 | 6.413% · 0.1734 |
| 32 | Two-piece | 46.500% · 0.1470 | 47.095% · 0.1482 | 6.406% · 0.1711 |
| 32 | Network | 46.520% · 0.1450 | 47.109% · 0.1463 | 6.371% · 0.1715 |
| 32 | Per-layout | 46.518% · 0.1450 | 47.108% · 0.1462 | 6.374% · 0.1715 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,500 | 1.2210 | 4,494 | 1.2545 | 1,006 | 1.3355 |
| 4 | Quadratic | 4,612 | 0.6282 | 4,655 | 0.6553 | 733 | 0.8033 |
| 4 | Two-piece | 4,526 | 0.5051 | 4,577 | 0.5260 | 897 | 0.8308 |
| 4 | Network | 4,525 | 0.5242 | 4,562 | 0.5425 | 913 | 0.9113 |
| 4 | Per-layout | 4,523 | 0.5218 | 4,565 | 0.5425 | 912 | 0.9084 |
| 32 | Uniform | 4,630 | 0.2728 | 4,682 | 0.2786 | 688 | 0.2564 |
| 32 | Quadratic | 4,648 | 0.1561 | 4,702 | 0.1563 | 650 | 0.1829 |
| 32 | Two-piece | 4,650 | 0.1476 | 4,693 | 0.1470 | 657 | 0.1808 |
| 32 | Network | 4,658 | 0.1462 | 4,691 | 0.1449 | 651 | 0.1809 |
| 32 | Per-layout | 4,658 | 0.1461 | 4,690 | 0.1448 | 652 | 0.1806 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.8_w0.05.npz)

<a name="separation-08-and-weight-01"></a>

### Separation 0.8 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.1](../../figures/posterior_blobs/s0.8_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.1](../../figures/posterior_blobs/s0.8_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.1](../../figures/posterior_blobs/s0.8_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 42.433% · 1.2859 | 43.462% · 1.2070 | 14.106% · 1.3131 |
| 4 | Quadratic | 43.662% · 0.6554 | 44.445% · 0.6214 | 11.893% · 0.7675 |
| 4 | Two-piece | 43.185% · 0.5360 | 43.818% · 0.5081 | 12.997% · 0.7593 |
| 4 | Network | 43.173% · 0.5683 | 43.800% · 0.5390 | 13.027% · 0.8466 |
| 4 | Per-layout | 43.155% · 0.5696 | 43.780% · 0.5401 | 13.065% · 0.8483 |
| 32 | Uniform | 44.024% · 0.2797 | 44.651% · 0.2667 | 11.325% · 0.2813 |
| 32 | Quadratic | 44.041% · 0.1585 | 44.784% · 0.1517 | 11.175% · 0.1770 |
| 32 | Two-piece | 44.024% · 0.1495 | 44.820% · 0.1433 | 11.156% · 0.1712 |
| 32 | Network | 44.033% · 0.1478 | 44.847% · 0.1418 | 11.120% · 0.1711 |
| 32 | Per-layout | 44.031% · 0.1477 | 44.845% · 0.1417 | 11.124% · 0.1709 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,198 | 1.2737 | 4,398 | 1.1887 | 1,404 | 1.3419 |
| 4 | Quadratic | 4,372 | 0.6516 | 4,456 | 0.6207 | 1,172 | 0.7727 |
| 4 | Two-piece | 4,327 | 0.5245 | 4,386 | 0.4960 | 1,287 | 0.7665 |
| 4 | Network | 4,323 | 0.5546 | 4,391 | 0.5280 | 1,286 | 0.8494 |
| 4 | Per-layout | 4,321 | 0.5555 | 4,391 | 0.5280 | 1,288 | 0.8513 |
| 32 | Uniform | 4,392 | 0.2751 | 4,514 | 0.2650 | 1,094 | 0.2934 |
| 32 | Quadratic | 4,398 | 0.1580 | 4,491 | 0.1511 | 1,111 | 0.1792 |
| 32 | Two-piece | 4,395 | 0.1486 | 4,489 | 0.1431 | 1,116 | 0.1743 |
| 32 | Network | 4,395 | 0.1464 | 4,494 | 0.1416 | 1,111 | 0.1729 |
| 32 | Per-layout | 4,395 | 0.1463 | 4,494 | 0.1415 | 1,111 | 0.1728 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.8_w0.1.npz)

<a name="separation-08-and-weight-02"></a>

### Separation 0.8 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=0.8, w=0.2](../../figures/posterior_blobs/s0.8_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=0.8, w=0.2](../../figures/posterior_blobs/s0.8_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=0.8, w=0.2](../../figures/posterior_blobs/s0.8_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.605% · 1.2846 | 38.530% · 1.2914 | 21.866% · 1.1629 |
| 4 | Quadratic | 40.233% · 0.6592 | 39.301% · 0.6572 | 20.466% · 0.6623 |
| 4 | Two-piece | 40.180% · 0.5454 | 39.180% · 0.5401 | 20.640% · 0.6390 |
| 4 | Network | 40.365% · 0.6035 | 39.331% · 0.5971 | 20.304% · 0.7483 |
| 4 | Per-layout | 40.368% · 0.6658 | 39.308% · 0.6587 | 20.325% · 0.8414 |
| 32 | Uniform | 40.089% · 0.2784 | 39.167% · 0.2759 | 20.744% · 0.2525 |
| 32 | Quadratic | 40.171% · 0.1586 | 39.258% · 0.1558 | 20.571% · 0.1492 |
| 32 | Two-piece | 40.211% · 0.1501 | 39.306% · 0.1472 | 20.483% · 0.1421 |
| 32 | Network | 40.249% · 0.1493 | 39.346% · 0.1465 | 20.405% · 0.1419 |
| 32 | Per-layout | 40.278% · 0.1767 | 39.374% · 0.1733 | 20.348% · 0.1743 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,977 | 1.2804 | 3,845 | 1.2884 | 2,178 | 1.1607 |
| 4 | Quadratic | 4,003 | 0.6591 | 3,960 | 0.6614 | 2,037 | 0.6363 |
| 4 | Two-piece | 4,014 | 0.5446 | 3,941 | 0.5389 | 2,045 | 0.6192 |
| 4 | Network | 4,027 | 0.5973 | 3,958 | 0.5867 | 2,015 | 0.7445 |
| 4 | Per-layout | 4,019 | 0.6590 | 3,962 | 0.6472 | 2,019 | 0.8504 |
| 32 | Uniform | 4,020 | 0.2788 | 3,901 | 0.2742 | 2,079 | 0.2479 |
| 32 | Quadratic | 4,012 | 0.1567 | 3,919 | 0.1550 | 2,069 | 0.1478 |
| 32 | Two-piece | 4,016 | 0.1485 | 3,936 | 0.1476 | 2,048 | 0.1400 |
| 32 | Network | 4,024 | 0.1486 | 3,938 | 0.1470 | 2,038 | 0.1402 |
| 32 | Per-layout | 4,020 | 0.1726 | 3,940 | 0.1710 | 2,040 | 0.1676 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s0.8_w0.2.npz)

<a name="separation-10-and-weight-0005"></a>

### Separation 1.0 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.005](../../figures/posterior_blobs/s1.0_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.005](../../figures/posterior_blobs/s1.0_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.005](../../figures/posterior_blobs/s1.0_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.205% · 1.2916 | 48.320% · 1.2550 | 3.475% · 1.1015 |
| 4 | Quadratic | 49.494% · 0.6563 | 49.395% · 0.6399 | 1.111% · 0.9598 |
| 4 | Two-piece | 48.816% · 0.5076 | 48.623% · 0.4916 | 2.561% · 1.0156 |
| 4 | Network | 48.690% · 0.5137 | 48.497% · 0.4975 | 2.813% · 1.1077 |
| 4 | Per-layout | 48.698% · 0.5123 | 48.506% · 0.4961 | 2.796% · 1.1023 |
| 32 | Uniform | 49.621% · 0.2932 | 49.514% · 0.2860 | 0.865% · 0.2139 |
| 32 | Quadratic | 49.600% · 0.1619 | 49.483% · 0.1570 | 0.917% · 0.1814 |
| 32 | Two-piece | 49.607% · 0.1516 | 49.496% · 0.1471 | 0.897% · 0.1839 |
| 32 | Network | 49.613% · 0.1491 | 49.505% · 0.1447 | 0.882% · 0.1862 |
| 32 | Per-layout | 49.615% · 0.1490 | 49.507% · 0.1446 | 0.877% · 0.1866 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,825 | 1.3018 | 4,848 | 1.2521 | 327 | 1.0986 |
| 4 | Quadratic | 4,973 | 0.6577 | 4,913 | 0.6308 | 114 | 0.9772 |
| 4 | Two-piece | 4,895 | 0.5072 | 4,857 | 0.4833 | 248 | 1.0493 |
| 4 | Network | 4,878 | 0.5099 | 4,847 | 0.4864 | 275 | 1.1619 |
| 4 | Per-layout | 4,879 | 0.5086 | 4,846 | 0.4837 | 275 | 1.1588 |
| 32 | Uniform | 4,963 | 0.2902 | 4,952 | 0.2831 | 85 | 0.2620 |
| 32 | Quadratic | 4,978 | 0.1627 | 4,949 | 0.1575 | 73 | 0.1867 |
| 32 | Two-piece | 4,968 | 0.1517 | 4,954 | 0.1477 | 78 | 0.1819 |
| 32 | Network | 4,967 | 0.1492 | 4,954 | 0.1449 | 79 | 0.1848 |
| 32 | Per-layout | 4,967 | 0.1491 | 4,955 | 0.1451 | 78 | 0.1814 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.0_w0.005.npz)

<a name="separation-10-and-weight-002"></a>

### Separation 1.0 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.02](../../figures/posterior_blobs/s1.0_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.02](../../figures/posterior_blobs/s1.0_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.02](../../figures/posterior_blobs/s1.0_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.852% · 1.2669 | 46.584% · 1.2826 | 5.564% · 1.0921 |
| 4 | Quadratic | 48.953% · 0.6467 | 47.793% · 0.6484 | 3.254% · 0.8226 |
| 4 | Two-piece | 47.756% · 0.5008 | 46.691% · 0.5000 | 5.553% · 0.8547 |
| 4 | Network | 47.753% · 0.4969 | 46.689% · 0.4956 | 5.558% · 0.8981 |
| 4 | Per-layout | 47.716% · 0.4989 | 46.650% · 0.4977 | 5.634% · 0.9047 |
| 32 | Uniform | 49.320% · 0.2902 | 48.276% · 0.2895 | 2.404% · 0.2564 |
| 32 | Quadratic | 49.130% · 0.1592 | 48.176% · 0.1590 | 2.693% · 0.1672 |
| 32 | Two-piece | 49.118% · 0.1490 | 48.168% · 0.1489 | 2.714% · 0.1641 |
| 32 | Network | 49.137% · 0.1461 | 48.189% · 0.1460 | 2.674% · 0.1628 |
| 32 | Per-layout | 49.132% · 0.1462 | 48.184% · 0.1462 | 2.684% · 0.1632 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,801 | 1.2780 | 4,670 | 1.2926 | 529 | 1.0395 |
| 4 | Quadratic | 4,872 | 0.6417 | 4,828 | 0.6464 | 300 | 0.7972 |
| 4 | Two-piece | 4,770 | 0.4930 | 4,703 | 0.4972 | 527 | 0.8534 |
| 4 | Network | 4,776 | 0.4864 | 4,691 | 0.4881 | 533 | 0.8942 |
| 4 | Per-layout | 4,776 | 0.4883 | 4,683 | 0.4875 | 541 | 0.9225 |
| 32 | Uniform | 4,912 | 0.2890 | 4,868 | 0.2898 | 220 | 0.2527 |
| 32 | Quadratic | 4,916 | 0.1590 | 4,825 | 0.1595 | 259 | 0.1702 |
| 32 | Two-piece | 4,919 | 0.1489 | 4,819 | 0.1491 | 262 | 0.1619 |
| 32 | Network | 4,920 | 0.1461 | 4,824 | 0.1465 | 256 | 0.1580 |
| 32 | Per-layout | 4,920 | 0.1462 | 4,824 | 0.1467 | 256 | 0.1580 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.0_w0.02.npz)

<a name="separation-10-and-weight-005"></a>

### Separation 1.0 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.05](../../figures/posterior_blobs/s1.0_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.05](../../figures/posterior_blobs/s1.0_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.05](../../figures/posterior_blobs/s1.0_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.251% · 1.3032 | 47.332% · 1.3153 | 5.416% · 0.7248 |
| 4 | Quadratic | 47.501% · 0.6632 | 47.355% · 0.6668 | 5.144% · 0.6170 |
| 4 | Two-piece | 46.257% · 0.5208 | 46.004% · 0.5192 | 7.740% · 0.6446 |
| 4 | Network | 46.314% · 0.5162 | 46.051% · 0.5143 | 7.634% · 0.6739 |
| 4 | Per-layout | 46.282% · 0.5167 | 46.021% · 0.5148 | 7.697% · 0.6746 |
| 32 | Uniform | 47.675% · 0.2942 | 47.444% · 0.2950 | 4.880% · 0.2251 |
| 32 | Quadratic | 47.404% · 0.1622 | 47.113% · 0.1616 | 5.483% · 0.1416 |
| 32 | Two-piece | 47.369% · 0.1517 | 47.088% · 0.1511 | 5.543% · 0.1353 |
| 32 | Network | 47.395% · 0.1488 | 47.114% · 0.1482 | 5.491% · 0.1336 |
| 32 | Per-layout | 47.391% · 0.1488 | 47.110% · 0.1482 | 5.499% · 0.1334 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,723 | 1.3153 | 4,729 | 1.3176 | 548 | 0.6978 |
| 4 | Quadratic | 4,741 | 0.6705 | 4,755 | 0.6729 | 504 | 0.6264 |
| 4 | Two-piece | 4,615 | 0.5183 | 4,620 | 0.5264 | 765 | 0.6274 |
| 4 | Network | 4,623 | 0.5125 | 4,618 | 0.5178 | 759 | 0.6563 |
| 4 | Per-layout | 4,616 | 0.5122 | 4,620 | 0.5194 | 764 | 0.6554 |
| 32 | Uniform | 4,767 | 0.2938 | 4,767 | 0.2966 | 466 | 0.2263 |
| 32 | Quadratic | 4,739 | 0.1619 | 4,724 | 0.1625 | 537 | 0.1395 |
| 32 | Two-piece | 4,733 | 0.1509 | 4,728 | 0.1518 | 539 | 0.1313 |
| 32 | Network | 4,735 | 0.1478 | 4,731 | 0.1492 | 534 | 0.1310 |
| 32 | Per-layout | 4,735 | 0.1478 | 4,729 | 0.1490 | 536 | 0.1308 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.0_w0.05.npz)

<a name="separation-10-and-weight-01"></a>

### Separation 1.0 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.1](../../figures/posterior_blobs/s1.0_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.1](../../figures/posterior_blobs/s1.0_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.1](../../figures/posterior_blobs/s1.0_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 43.852% · 1.2361 | 44.906% · 1.2727 | 11.241% · 1.1136 |
| 4 | Quadratic | 44.166% · 0.6342 | 45.196% · 0.6507 | 10.638% · 0.6818 |
| 4 | Two-piece | 43.096% · 0.4973 | 44.058% · 0.5114 | 12.846% · 0.6222 |
| 4 | Network | 43.185% · 0.4977 | 44.122% · 0.5114 | 12.692% · 0.6512 |
| 4 | Per-layout | 43.192% · 0.4948 | 44.128% · 0.5084 | 12.680% · 0.6437 |
| 32 | Uniform | 44.548% · 0.2845 | 45.376% · 0.2905 | 10.076% · 0.2653 |
| 32 | Quadratic | 44.607% · 0.1582 | 44.876% · 0.1582 | 10.517% · 0.1533 |
| 32 | Two-piece | 44.624% · 0.1480 | 44.846% · 0.1478 | 10.530% · 0.1442 |
| 32 | Network | 44.663% · 0.1453 | 44.874% · 0.1450 | 10.463% · 0.1422 |
| 32 | Per-layout | 44.661% · 0.1453 | 44.872% · 0.1449 | 10.467% · 0.1419 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,347 | 1.2671 | 4,517 | 1.2786 | 1,136 | 1.1315 |
| 4 | Quadratic | 4,415 | 0.6452 | 4,496 | 0.6553 | 1,089 | 0.7092 |
| 4 | Two-piece | 4,306 | 0.5007 | 4,375 | 0.5146 | 1,319 | 0.6304 |
| 4 | Network | 4,313 | 0.4971 | 4,385 | 0.5118 | 1,302 | 0.6553 |
| 4 | Per-layout | 4,312 | 0.4942 | 4,388 | 0.5102 | 1,300 | 0.6489 |
| 32 | Uniform | 4,457 | 0.2851 | 4,511 | 0.2895 | 1,032 | 0.2632 |
| 32 | Quadratic | 4,459 | 0.1584 | 4,478 | 0.1575 | 1,063 | 0.1520 |
| 32 | Two-piece | 4,453 | 0.1472 | 4,489 | 0.1481 | 1,058 | 0.1402 |
| 32 | Network | 4,460 | 0.1444 | 4,498 | 0.1458 | 1,042 | 0.1365 |
| 32 | Per-layout | 4,459 | 0.1443 | 4,499 | 0.1459 | 1,042 | 0.1364 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.0_w0.1.npz)

<a name="separation-10-and-weight-02"></a>

### Separation 1.0 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.0, w=0.2](../../figures/posterior_blobs/s1.0_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.0, w=0.2](../../figures/posterior_blobs/s1.0_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=1.0, w=0.2](../../figures/posterior_blobs/s1.0_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 40.583% · 1.2959 | 38.941% · 1.2733 | 20.476% · 1.2013 |
| 4 | Quadratic | 40.951% · 0.6669 | 39.336% · 0.6509 | 19.712% · 0.6853 |
| 4 | Two-piece | 40.453% · 0.5291 | 38.982% · 0.5103 | 20.565% · 0.5977 |
| 4 | Network | 40.570% · 0.5418 | 39.115% · 0.5226 | 20.315% · 0.6384 |
| 4 | Per-layout | 40.464% · 0.5950 | 38.993% · 0.5737 | 20.543% · 0.7346 |
| 32 | Uniform | 40.831% · 0.2963 | 39.453% · 0.2860 | 19.716% · 0.2828 |
| 32 | Quadratic | 40.485% · 0.1626 | 39.687% · 0.1576 | 19.828% · 0.1566 |
| 32 | Two-piece | 40.493% · 0.1522 | 39.735% · 0.1474 | 19.772% · 0.1462 |
| 32 | Network | 40.526% · 0.1496 | 39.774% · 0.1450 | 19.700% · 0.1441 |
| 32 | Per-layout | 40.525% · 0.1529 | 39.774% · 0.1481 | 19.701% · 0.1471 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,060 | 1.2973 | 3,909 | 1.2653 | 2,031 | 1.2426 |
| 4 | Quadratic | 4,106 | 0.6658 | 3,938 | 0.6488 | 1,956 | 0.6898 |
| 4 | Two-piece | 4,060 | 0.5227 | 3,899 | 0.5057 | 2,041 | 0.5888 |
| 4 | Network | 4,072 | 0.5336 | 3,905 | 0.5130 | 2,023 | 0.6278 |
| 4 | Per-layout | 4,078 | 0.5844 | 3,875 | 0.5547 | 2,047 | 0.7136 |
| 32 | Uniform | 4,081 | 0.2918 | 3,939 | 0.2838 | 1,980 | 0.2787 |
| 32 | Quadratic | 4,052 | 0.1619 | 3,977 | 0.1584 | 1,971 | 0.1553 |
| 32 | Two-piece | 4,063 | 0.1526 | 3,984 | 0.1488 | 1,953 | 0.1440 |
| 32 | Network | 4,065 | 0.1498 | 3,991 | 0.1460 | 1,944 | 0.1407 |
| 32 | Per-layout | 4,066 | 0.1531 | 3,988 | 0.1484 | 1,946 | 0.1432 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.0_w0.2.npz)

<a name="separation-12-and-weight-0005"></a>

### Separation 1.2 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.005](../../figures/posterior_blobs/s1.2_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.005](../../figures/posterior_blobs/s1.2_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.005](../../figures/posterior_blobs/s1.2_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.881% · 1.2900 | 49.260% · 1.2542 | 2.859% · 0.6808 |
| 4 | Quadratic | 49.138% · 0.6543 | 49.850% · 0.6356 | 1.012% · 0.5043 |
| 4 | Two-piece | 48.084% · 0.4892 | 48.962% · 0.4776 | 2.954% · 0.7111 |
| 4 | Network | 48.063% · 0.4817 | 48.970% · 0.4713 | 2.967% · 0.7577 |
| 4 | Per-layout | 48.109% · 0.4798 | 49.008% · 0.4693 | 2.883% · 0.7478 |
| 32 | Uniform | 49.425% · 0.2996 | 50.003% · 0.2893 | 0.573% · 0.1350 |
| 32 | Quadratic | 49.185% · 0.1614 | 50.070% · 0.1575 | 0.745% · 0.1203 |
| 32 | Two-piece | 49.171% · 0.1507 | 50.080% · 0.1472 | 0.750% · 0.1227 |
| 32 | Network | 49.181% · 0.1476 | 50.089% · 0.1442 | 0.730% · 0.1230 |
| 32 | Per-layout | 49.184% · 0.1476 | 50.091% · 0.1442 | 0.724% · 0.1232 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,806 | 1.2643 | 4,938 | 1.2647 | 256 | 0.7113 |
| 4 | Quadratic | 4,934 | 0.6580 | 4,978 | 0.6390 | 88 | 0.4403 |
| 4 | Two-piece | 4,809 | 0.4840 | 4,912 | 0.4749 | 279 | 0.6388 |
| 4 | Network | 4,816 | 0.4751 | 4,904 | 0.4649 | 280 | 0.6931 |
| 4 | Per-layout | 4,814 | 0.4732 | 4,914 | 0.4657 | 272 | 0.6590 |
| 32 | Uniform | 4,937 | 0.2963 | 5,000 | 0.2882 | 63 | 0.1314 |
| 32 | Quadratic | 4,922 | 0.1618 | 5,002 | 0.1568 | 76 | 0.1226 |
| 32 | Two-piece | 4,918 | 0.1508 | 5,004 | 0.1468 | 78 | 0.1240 |
| 32 | Network | 4,921 | 0.1481 | 5,005 | 0.1438 | 74 | 0.1246 |
| 32 | Per-layout | 4,922 | 0.1482 | 5,005 | 0.1437 | 73 | 0.1258 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.2_w0.005.npz)

<a name="separation-12-and-weight-002"></a>

### Separation 1.2 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.02](../../figures/posterior_blobs/s1.2_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.02](../../figures/posterior_blobs/s1.2_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.02](../../figures/posterior_blobs/s1.2_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.679% · 1.2768 | 47.920% · 1.2723 | 4.401% · 0.9959 |
| 4 | Quadratic | 48.240% · 0.6495 | 48.547% · 0.6454 | 3.213% · 0.7629 |
| 4 | Two-piece | 46.957% · 0.4881 | 47.013% · 0.4832 | 6.030% · 0.6384 |
| 4 | Network | 47.138% · 0.4747 | 47.199% · 0.4700 | 5.663% · 0.6453 |
| 4 | Per-layout | 47.117% · 0.4752 | 47.174% · 0.4704 | 5.710% · 0.6456 |
| 32 | Uniform | 48.764% · 0.2986 | 48.974% · 0.2962 | 2.261% · 0.2965 |
| 32 | Quadratic | 48.592% · 0.1605 | 48.695% · 0.1586 | 2.713% · 0.1727 |
| 32 | Two-piece | 48.606% · 0.1499 | 48.701% · 0.1480 | 2.693% · 0.1591 |
| 32 | Network | 48.641% · 0.1466 | 48.732% · 0.1448 | 2.627% · 0.1574 |
| 32 | Per-layout | 48.639% · 0.1467 | 48.731% · 0.1448 | 2.630% · 0.1569 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,688 | 1.2524 | 4,863 | 1.2626 | 449 | 0.9856 |
| 4 | Quadratic | 4,839 | 0.6482 | 4,832 | 0.6387 | 329 | 0.7085 |
| 4 | Two-piece | 4,713 | 0.4842 | 4,663 | 0.4680 | 624 | 0.5867 |
| 4 | Network | 4,719 | 0.4686 | 4,696 | 0.4579 | 585 | 0.5883 |
| 4 | Per-layout | 4,718 | 0.4693 | 4,690 | 0.4563 | 592 | 0.5915 |
| 32 | Uniform | 4,875 | 0.2984 | 4,883 | 0.2925 | 242 | 0.2858 |
| 32 | Quadratic | 4,860 | 0.1607 | 4,859 | 0.1575 | 281 | 0.1726 |
| 32 | Two-piece | 4,860 | 0.1500 | 4,861 | 0.1469 | 279 | 0.1643 |
| 32 | Network | 4,862 | 0.1464 | 4,869 | 0.1444 | 269 | 0.1607 |
| 32 | Per-layout | 4,862 | 0.1464 | 4,869 | 0.1444 | 269 | 0.1603 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.2_w0.02.npz)

<a name="separation-12-and-weight-005"></a>

### Separation 1.2 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.05](../../figures/posterior_blobs/s1.2_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.05](../../figures/posterior_blobs/s1.2_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.05](../../figures/posterior_blobs/s1.2_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.664% · 1.2770 | 47.321% · 1.3033 | 7.014% · 0.8389 |
| 4 | Quadratic | 46.131% · 0.6475 | 47.473% · 0.6592 | 6.396% · 0.6360 |
| 4 | Two-piece | 44.690% · 0.4870 | 45.828% · 0.4939 | 9.481% · 0.5394 |
| 4 | Network | 44.959% · 0.4742 | 46.082% · 0.4805 | 8.960% · 0.5416 |
| 4 | Per-layout | 44.938% · 0.4728 | 46.060% · 0.4791 | 9.003% · 0.5375 |
| 32 | Uniform | 46.889% · 0.2997 | 47.943% · 0.3019 | 5.168% · 0.2821 |
| 32 | Quadratic | 46.515% · 0.1600 | 47.608% · 0.1612 | 5.877% · 0.1621 |
| 32 | Two-piece | 46.520% · 0.1493 | 47.597% · 0.1502 | 5.884% · 0.1477 |
| 32 | Network | 46.577% · 0.1462 | 47.640% · 0.1469 | 5.783% · 0.1465 |
| 32 | Per-layout | 46.575% · 0.1462 | 47.637% · 0.1469 | 5.787% · 0.1461 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,541 | 1.2946 | 4,735 | 1.2996 | 724 | 0.8855 |
| 4 | Quadratic | 4,593 | 0.6516 | 4,750 | 0.6624 | 657 | 0.6754 |
| 4 | Two-piece | 4,436 | 0.4809 | 4,593 | 0.4973 | 971 | 0.5597 |
| 4 | Network | 4,466 | 0.4690 | 4,630 | 0.4864 | 904 | 0.5501 |
| 4 | Per-layout | 4,466 | 0.4678 | 4,627 | 0.4841 | 907 | 0.5439 |
| 32 | Uniform | 4,692 | 0.3008 | 4,795 | 0.3022 | 513 | 0.2846 |
| 32 | Quadratic | 4,652 | 0.1603 | 4,772 | 0.1626 | 576 | 0.1637 |
| 32 | Two-piece | 4,655 | 0.1498 | 4,768 | 0.1508 | 577 | 0.1469 |
| 32 | Network | 4,660 | 0.1467 | 4,772 | 0.1475 | 568 | 0.1446 |
| 32 | Per-layout | 4,659 | 0.1466 | 4,773 | 0.1477 | 568 | 0.1443 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.2_w0.05.npz)

<a name="separation-12-and-weight-01"></a>

### Separation 1.2 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.1](../../figures/posterior_blobs/s1.2_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.1](../../figures/posterior_blobs/s1.2_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.1](../../figures/posterior_blobs/s1.2_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.322% · 1.2811 | 44.998% · 1.2994 | 10.680% · 1.0486 |
| 4 | Quadratic | 44.428% · 0.6530 | 44.630% · 0.6595 | 10.942% · 0.6403 |
| 4 | Two-piece | 43.350% · 0.4926 | 43.127% · 0.4944 | 13.523% · 0.5126 |
| 4 | Network | 43.585% · 0.4826 | 43.339% · 0.4842 | 13.076% · 0.5194 |
| 4 | Per-layout | 43.589% · 0.4806 | 43.342% · 0.4821 | 13.069% · 0.5147 |
| 32 | Uniform | 45.211% · 0.3026 | 44.707% · 0.2973 | 10.083% · 0.2806 |
| 32 | Quadratic | 44.983% · 0.1628 | 44.326% · 0.1585 | 10.691% · 0.1549 |
| 32 | Two-piece | 44.980% · 0.1515 | 44.313% · 0.1476 | 10.708% · 0.1416 |
| 32 | Network | 45.035% · 0.1485 | 44.359% · 0.1446 | 10.606% · 0.1400 |
| 32 | Per-layout | 45.034% · 0.1484 | 44.358% · 0.1446 | 10.608% · 0.1399 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,447 | 1.2721 | 4,485 | 1.2886 | 1,068 | 1.0667 |
| 4 | Quadratic | 4,455 | 0.6467 | 4,448 | 0.6534 | 1,097 | 0.6490 |
| 4 | Two-piece | 4,364 | 0.4873 | 4,285 | 0.4741 | 1,351 | 0.5015 |
| 4 | Network | 4,383 | 0.4761 | 4,308 | 0.4654 | 1,309 | 0.5058 |
| 4 | Per-layout | 4,383 | 0.4744 | 4,310 | 0.4656 | 1,307 | 0.4983 |
| 32 | Uniform | 4,526 | 0.3002 | 4,469 | 0.2952 | 1,005 | 0.2765 |
| 32 | Quadratic | 4,502 | 0.1634 | 4,430 | 0.1581 | 1,068 | 0.1531 |
| 32 | Two-piece | 4,495 | 0.1509 | 4,432 | 0.1472 | 1,073 | 0.1397 |
| 32 | Network | 4,500 | 0.1477 | 4,433 | 0.1439 | 1,067 | 0.1391 |
| 32 | Per-layout | 4,500 | 0.1477 | 4,433 | 0.1439 | 1,067 | 0.1390 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.2_w0.1.npz)

<a name="separation-12-and-weight-02"></a>

### Separation 1.2 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.2, w=0.2](../../figures/posterior_blobs/s1.2_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.2, w=0.2](../../figures/posterior_blobs/s1.2_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=1.2, w=0.2](../../figures/posterior_blobs/s1.2_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.359% · 1.2501 | 39.933% · 1.2919 | 20.708% · 1.1392 |
| 4 | Quadratic | 39.558% · 0.6398 | 39.816% · 0.6588 | 20.626% · 0.6493 |
| 4 | Two-piece | 39.104% · 0.4815 | 39.204% · 0.4963 | 21.692% · 0.5021 |
| 4 | Network | 39.296% · 0.4787 | 39.381% · 0.4933 | 21.323% · 0.5121 |
| 4 | Per-layout | 39.221% · 0.4925 | 39.312% · 0.5080 | 21.467% · 0.5358 |
| 32 | Uniform | 39.703% · 0.2940 | 39.679% · 0.2996 | 20.618% · 0.3020 |
| 32 | Quadratic | 39.662% · 0.1570 | 39.661% · 0.1610 | 20.677% · 0.1618 |
| 32 | Two-piece | 39.712% · 0.1461 | 39.696% · 0.1498 | 20.592% · 0.1479 |
| 32 | Network | 39.758% · 0.1432 | 39.740% · 0.1469 | 20.502% · 0.1457 |
| 32 | Per-layout | 39.759% · 0.1436 | 39.741% · 0.1473 | 20.500% · 0.1459 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,953 | 1.2411 | 3,949 | 1.3065 | 2,098 | 1.1478 |
| 4 | Quadratic | 3,961 | 0.6289 | 3,972 | 0.6701 | 2,067 | 0.6402 |
| 4 | Two-piece | 3,943 | 0.4797 | 3,877 | 0.4832 | 2,180 | 0.4936 |
| 4 | Network | 3,957 | 0.4758 | 3,914 | 0.4839 | 2,129 | 0.5020 |
| 4 | Per-layout | 3,953 | 0.4870 | 3,909 | 0.4953 | 2,138 | 0.5190 |
| 32 | Uniform | 4,000 | 0.2953 | 3,932 | 0.2977 | 2,068 | 0.3001 |
| 32 | Quadratic | 3,962 | 0.1555 | 3,959 | 0.1602 | 2,079 | 0.1605 |
| 32 | Two-piece | 3,962 | 0.1448 | 3,967 | 0.1498 | 2,071 | 0.1477 |
| 32 | Network | 3,964 | 0.1417 | 3,972 | 0.1470 | 2,064 | 0.1458 |
| 32 | Per-layout | 3,964 | 0.1421 | 3,972 | 0.1474 | 2,064 | 0.1458 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.2_w0.2.npz)

<a name="separation-16-and-weight-0005"></a>

### Separation 1.6 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.005](../../figures/posterior_blobs/s1.6_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.005](../../figures/posterior_blobs/s1.6_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.005](../../figures/posterior_blobs/s1.6_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.082% · 1.3326 | 49.357% · 1.3122 | 2.561% · 0.4675 |
| 4 | Quadratic | 48.625% · 0.6689 | 49.813% · 0.6585 | 1.561% · 0.6203 |
| 4 | Two-piece | 47.612% · 0.4861 | 48.724% · 0.4774 | 3.664% · 0.4888 |
| 4 | Network | 47.838% · 0.4695 | 48.995% · 0.4620 | 3.166% · 0.5102 |
| 4 | Per-layout | 47.824% · 0.4684 | 48.977% · 0.4608 | 3.199% · 0.5049 |
| 32 | Uniform | 49.003% · 0.3025 | 50.212% · 0.2971 | 0.785% · 0.3859 |
| 32 | Quadratic | 48.908% · 0.1608 | 50.194% · 0.1588 | 0.899% · 0.2219 |
| 32 | Two-piece | 48.906% · 0.1510 | 50.205% · 0.1492 | 0.889% · 0.1799 |
| 32 | Network | 48.942% · 0.1473 | 50.232% · 0.1455 | 0.826% · 0.1829 |
| 32 | Per-layout | 48.948% · 0.1474 | 50.237% · 0.1456 | 0.815% · 0.1841 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,844 | 1.3309 | 4,892 | 1.2965 | 264 | 0.4745 |
| 4 | Quadratic | 4,841 | 0.6645 | 4,988 | 0.6560 | 171 | 0.5704 |
| 4 | Two-piece | 4,746 | 0.4826 | 4,906 | 0.4834 | 348 | 0.4483 |
| 4 | Network | 4,768 | 0.4645 | 4,928 | 0.4666 | 304 | 0.4777 |
| 4 | Per-layout | 4,770 | 0.4640 | 4,925 | 0.4652 | 305 | 0.4697 |
| 32 | Uniform | 4,889 | 0.3000 | 5,030 | 0.2991 | 81 | 0.3819 |
| 32 | Quadratic | 4,893 | 0.1610 | 5,017 | 0.1584 | 90 | 0.2053 |
| 32 | Two-piece | 4,892 | 0.1511 | 5,020 | 0.1492 | 88 | 0.1770 |
| 32 | Network | 4,893 | 0.1471 | 5,022 | 0.1453 | 85 | 0.1896 |
| 32 | Per-layout | 4,894 | 0.1472 | 5,023 | 0.1455 | 83 | 0.1877 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.6_w0.005.npz)

<a name="separation-16-and-weight-002"></a>

### Separation 1.6 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.02](../../figures/posterior_blobs/s1.6_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.02](../../figures/posterior_blobs/s1.6_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.02](../../figures/posterior_blobs/s1.6_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.920% · 1.3019 | 48.713% · 1.3725 | 2.367% · 0.8699 |
| 4 | Quadratic | 48.484% · 0.6532 | 48.594% · 0.6927 | 2.922% · 0.6457 |
| 4 | Two-piece | 46.939% · 0.4709 | 47.299% · 0.5079 | 5.761% · 0.4369 |
| 4 | Network | 47.450% · 0.4646 | 47.757% · 0.4980 | 4.793% · 0.4690 |
| 4 | Per-layout | 47.413% · 0.4624 | 47.725% · 0.4959 | 4.861% · 0.4650 |
| 32 | Uniform | 48.934% · 0.2967 | 48.948% · 0.3153 | 2.118% · 0.3493 |
| 32 | Quadratic | 48.976% · 0.1594 | 48.687% · 0.1650 | 2.337% · 0.1740 |
| 32 | Two-piece | 48.947% · 0.1491 | 48.682% · 0.1547 | 2.371% · 0.1476 |
| 32 | Network | 49.012% · 0.1461 | 48.718% · 0.1513 | 2.270% · 0.1511 |
| 32 | Per-layout | 49.016% · 0.1465 | 48.719% · 0.1517 | 2.265% · 0.1524 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,893 | 1.2979 | 4,874 | 1.3593 | 233 | 0.9515 |
| 4 | Quadratic | 4,854 | 0.6555 | 4,878 | 0.6970 | 268 | 0.6633 |
| 4 | Two-piece | 4,688 | 0.4677 | 4,742 | 0.5106 | 570 | 0.4206 |
| 4 | Network | 4,742 | 0.4622 | 4,786 | 0.5008 | 472 | 0.4597 |
| 4 | Per-layout | 4,739 | 0.4603 | 4,780 | 0.4969 | 481 | 0.4556 |
| 32 | Uniform | 4,890 | 0.2960 | 4,900 | 0.3158 | 210 | 0.3210 |
| 32 | Quadratic | 4,900 | 0.1600 | 4,872 | 0.1656 | 228 | 0.1610 |
| 32 | Two-piece | 4,894 | 0.1489 | 4,869 | 0.1548 | 237 | 0.1475 |
| 32 | Network | 4,902 | 0.1462 | 4,872 | 0.1512 | 226 | 0.1503 |
| 32 | Per-layout | 4,903 | 0.1467 | 4,872 | 0.1516 | 225 | 0.1482 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.6_w0.02.npz)

<a name="separation-16-and-weight-005"></a>

### Separation 1.6 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.05](../../figures/posterior_blobs/s1.6_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.05](../../figures/posterior_blobs/s1.6_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.05](../../figures/posterior_blobs/s1.6_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.632% · 1.3340 | 46.203% · 1.2954 | 6.165% · 0.8673 |
| 4 | Quadratic | 47.035% · 0.6731 | 45.995% · 0.6535 | 6.970% · 0.6183 |
| 4 | Two-piece | 45.388% · 0.4867 | 44.713% · 0.4774 | 9.899% · 0.4156 |
| 4 | Network | 46.010% · 0.4883 | 45.337% · 0.4788 | 8.653% · 0.4601 |
| 4 | Per-layout | 46.031% · 0.4898 | 45.355% · 0.4802 | 8.614% · 0.4621 |
| 32 | Uniform | 47.399% · 0.3054 | 46.771% · 0.3019 | 5.830% · 0.3629 |
| 32 | Quadratic | 47.346% · 0.1611 | 46.807% · 0.1593 | 5.846% · 0.1727 |
| 32 | Two-piece | 47.304% · 0.1508 | 46.783% · 0.1488 | 5.913% · 0.1501 |
| 32 | Network | 47.399% · 0.1483 | 46.863% · 0.1466 | 5.738% · 0.1539 |
| 32 | Per-layout | 47.402% · 0.1491 | 46.866% · 0.1473 | 5.732% · 0.1557 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,773 | 1.3239 | 4,619 | 1.2868 | 608 | 0.8175 |
| 4 | Quadratic | 4,684 | 0.6706 | 4,634 | 0.6599 | 682 | 0.5891 |
| 4 | Two-piece | 4,534 | 0.4807 | 4,495 | 0.4777 | 971 | 0.3789 |
| 4 | Network | 4,595 | 0.4825 | 4,570 | 0.4822 | 835 | 0.4289 |
| 4 | Per-layout | 4,597 | 0.4841 | 4,571 | 0.4825 | 832 | 0.4312 |
| 32 | Uniform | 4,744 | 0.3055 | 4,687 | 0.3028 | 569 | 0.3230 |
| 32 | Quadratic | 4,731 | 0.1603 | 4,684 | 0.1599 | 585 | 0.1705 |
| 32 | Two-piece | 4,727 | 0.1500 | 4,680 | 0.1490 | 593 | 0.1493 |
| 32 | Network | 4,736 | 0.1476 | 4,687 | 0.1467 | 577 | 0.1549 |
| 32 | Per-layout | 4,736 | 0.1482 | 4,688 | 0.1476 | 576 | 0.1567 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.6_w0.05.npz)

<a name="separation-16-and-weight-01"></a>

### Separation 1.6 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.1](../../figures/posterior_blobs/s1.6_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.1](../../figures/posterior_blobs/s1.6_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.1](../../figures/posterior_blobs/s1.6_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.519% · 1.3330 | 43.808% · 1.3128 | 10.673% · 1.0715 |
| 4 | Quadratic | 44.934% · 0.6723 | 43.227% · 0.6554 | 11.840% · 0.6372 |
| 4 | Two-piece | 43.582% · 0.4888 | 42.015% · 0.4748 | 14.403% · 0.4352 |
| 4 | Network | 44.159% · 0.4960 | 42.546% · 0.4822 | 13.295% · 0.4809 |
| 4 | Per-layout | 44.279% · 0.5072 | 42.655% · 0.4932 | 13.066% · 0.4928 |
| 32 | Uniform | 45.361% · 0.3068 | 43.785% · 0.2993 | 10.854% · 0.3554 |
| 32 | Quadratic | 45.380% · 0.1618 | 43.905% · 0.1596 | 10.714% · 0.1711 |
| 32 | Two-piece | 45.356% · 0.1511 | 43.885% · 0.1493 | 10.759% · 0.1503 |
| 32 | Network | 45.429% · 0.1490 | 43.994% · 0.1476 | 10.577% · 0.1524 |
| 32 | Per-layout | 45.425% · 0.1491 | 43.991% · 0.1477 | 10.584% · 0.1525 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,531 | 1.3435 | 4,372 | 1.3368 | 1,097 | 1.0466 |
| 4 | Quadratic | 4,486 | 0.6735 | 4,306 | 0.6508 | 1,208 | 0.6319 |
| 4 | Two-piece | 4,349 | 0.4798 | 4,185 | 0.4670 | 1,466 | 0.4403 |
| 4 | Network | 4,394 | 0.4872 | 4,240 | 0.4793 | 1,366 | 0.4914 |
| 4 | Per-layout | 4,405 | 0.5001 | 4,251 | 0.4931 | 1,344 | 0.5070 |
| 32 | Uniform | 4,536 | 0.3069 | 4,369 | 0.2991 | 1,095 | 0.3428 |
| 32 | Quadratic | 4,537 | 0.1615 | 4,390 | 0.1595 | 1,073 | 0.1694 |
| 32 | Two-piece | 4,535 | 0.1509 | 4,386 | 0.1491 | 1,079 | 0.1512 |
| 32 | Network | 4,542 | 0.1487 | 4,400 | 0.1477 | 1,058 | 0.1523 |
| 32 | Per-layout | 4,542 | 0.1489 | 4,400 | 0.1478 | 1,058 | 0.1518 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.6_w0.1.npz)

<a name="separation-16-and-weight-02"></a>

### Separation 1.6 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=1.6, w=0.2](../../figures/posterior_blobs/s1.6_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=1.6, w=0.2](../../figures/posterior_blobs/s1.6_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=1.6, w=0.2](../../figures/posterior_blobs/s1.6_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 38.251% · 1.3430 | 41.337% · 1.2466 | 20.412% · 1.2080 |
| 4 | Quadratic | 38.220% · 0.6766 | 41.007% · 0.6328 | 20.774% · 0.6556 |
| 4 | Two-piece | 37.700% · 0.4869 | 40.516% · 0.4575 | 21.783% · 0.4410 |
| 4 | Network | 37.990% · 0.5013 | 40.796% · 0.4711 | 21.213% · 0.4839 |
| 4 | Per-layout | 37.957% · 0.4980 | 40.768% · 0.4682 | 21.275% · 0.4807 |
| 32 | Uniform | 38.283% · 0.3111 | 41.074% · 0.2903 | 20.643% · 0.3482 |
| 32 | Quadratic | 38.390% · 0.1631 | 41.362% · 0.1535 | 20.248% · 0.1696 |
| 32 | Two-piece | 38.407% · 0.1519 | 41.378% · 0.1429 | 20.215% · 0.1509 |
| 32 | Network | 38.468% · 0.1500 | 41.423% · 0.1410 | 20.109% · 0.1522 |
| 32 | Per-layout | 38.471% · 0.1509 | 41.426% · 0.1419 | 20.104% · 0.1538 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,843 | 1.3401 | 4,099 | 1.2442 | 2,058 | 1.1877 |
| 4 | Quadratic | 3,837 | 0.6797 | 4,060 | 0.6272 | 2,103 | 0.6660 |
| 4 | Two-piece | 3,769 | 0.4861 | 4,043 | 0.4542 | 2,188 | 0.4447 |
| 4 | Network | 3,802 | 0.4997 | 4,078 | 0.4714 | 2,120 | 0.4920 |
| 4 | Per-layout | 3,790 | 0.4939 | 4,080 | 0.4717 | 2,130 | 0.4875 |
| 32 | Uniform | 3,834 | 0.3100 | 4,103 | 0.2878 | 2,063 | 0.3463 |
| 32 | Quadratic | 3,845 | 0.1642 | 4,139 | 0.1540 | 2,016 | 0.1678 |
| 32 | Two-piece | 3,845 | 0.1525 | 4,139 | 0.1432 | 2,016 | 0.1496 |
| 32 | Network | 3,851 | 0.1505 | 4,144 | 0.1413 | 2,005 | 0.1506 |
| 32 | Per-layout | 3,851 | 0.1514 | 4,144 | 0.1421 | 2,005 | 0.1522 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s1.6_w0.2.npz)

<a name="separation-20-and-weight-0005"></a>

### Separation 2.0 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.005](../../figures/posterior_blobs/s2.0_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.005](../../figures/posterior_blobs/s2.0_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.005](../../figures/posterior_blobs/s2.0_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.200% · 1.3764 | 49.559% · 1.4097 | 1.242% · 0.4865 |
| 4 | Quadratic | 49.046% · 0.6806 | 49.390% · 0.7006 | 1.564% · 0.6301 |
| 4 | Two-piece | 48.144% · 0.4980 | 48.446% · 0.5110 | 3.410% · 0.4048 |
| 4 | Network | 48.544% · 0.4889 | 48.842% · 0.5019 | 2.614% · 0.4581 |
| 4 | Per-layout | 48.558% · 0.4902 | 48.856% · 0.5033 | 2.586% · 0.4597 |
| 32 | Uniform | 49.113% · 0.2861 | 49.437% · 0.2964 | 1.451% · 0.9415 |
| 32 | Quadratic | 49.407% · 0.1581 | 49.697% · 0.1628 | 0.895% · 0.2134 |
| 32 | Two-piece | 49.402% · 0.1500 | 49.695% · 0.1544 | 0.903% · 0.1673 |
| 32 | Network | 49.432% · 0.1473 | 49.748% · 0.1521 | 0.820% · 0.1629 |
| 32 | Per-layout | 49.430% · 0.1482 | 49.735% · 0.1527 | 0.836% · 0.1886 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,918 | 1.3668 | 4,957 | 1.4055 | 125 | 0.5047 |
| 4 | Quadratic | 4,900 | 0.6762 | 4,946 | 0.7054 | 154 | 0.6615 |
| 4 | Two-piece | 4,812 | 0.4962 | 4,847 | 0.5139 | 341 | 0.4065 |
| 4 | Network | 4,858 | 0.4890 | 4,875 | 0.5005 | 267 | 0.4675 |
| 4 | Per-layout | 4,859 | 0.4900 | 4,878 | 0.5026 | 263 | 0.4636 |
| 32 | Uniform | 4,910 | 0.2846 | 4,943 | 0.2963 | 147 | 0.6675 |
| 32 | Quadratic | 4,940 | 0.1580 | 4,972 | 0.1634 | 88 | 0.1927 |
| 32 | Two-piece | 4,940 | 0.1500 | 4,970 | 0.1545 | 90 | 0.1624 |
| 32 | Network | 4,943 | 0.1472 | 4,977 | 0.1528 | 80 | 0.1417 |
| 32 | Per-layout | 4,943 | 0.1481 | 4,974 | 0.1529 | 83 | 0.1784 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.0_w0.005.npz)

<a name="separation-20-and-weight-002"></a>

### Separation 2.0 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.02](../../figures/posterior_blobs/s2.0_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.02](../../figures/posterior_blobs/s2.0_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.02](../../figures/posterior_blobs/s2.0_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.670% · 1.4267 | 47.528% · 1.4385 | 2.802% · 0.6678 |
| 4 | Quadratic | 48.962% · 0.7000 | 47.073% · 0.7110 | 3.965% · 0.5708 |
| 4 | Two-piece | 47.567% · 0.5079 | 45.720% · 0.5124 | 6.713% · 0.3943 |
| 4 | Network | 48.402% · 0.5257 | 46.511% · 0.5323 | 5.088% · 0.4733 |
| 4 | Per-layout | 48.470% · 0.5367 | 46.582% · 0.5438 | 4.947% · 0.4878 |
| 32 | Uniform | 49.397% · 0.2977 | 47.492% · 0.3020 | 3.111% · 0.4750 |
| 32 | Quadratic | 49.553% · 0.1629 | 47.635% · 0.1647 | 2.812% · 0.1822 |
| 32 | Two-piece | 49.461% · 0.1533 | 47.579% · 0.1556 | 2.961% · 0.1580 |
| 32 | Network | 49.616% · 0.1540 | 47.661% · 0.1550 | 2.724% · 0.1587 |
| 32 | Per-layout | 49.618% · 0.1548 | 47.661% · 0.1558 | 2.721% · 0.1622 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,994 | 1.4260 | 4,731 | 1.4200 | 275 | 0.6561 |
| 4 | Quadratic | 4,875 | 0.6948 | 4,722 | 0.7161 | 403 | 0.5676 |
| 4 | Two-piece | 4,751 | 0.5070 | 4,587 | 0.5155 | 662 | 0.3892 |
| 4 | Network | 4,837 | 0.5250 | 4,661 | 0.5334 | 502 | 0.4754 |
| 4 | Per-layout | 4,844 | 0.5363 | 4,668 | 0.5448 | 488 | 0.4861 |
| 32 | Uniform | 4,940 | 0.2976 | 4,754 | 0.3030 | 306 | 0.4153 |
| 32 | Quadratic | 4,954 | 0.1626 | 4,763 | 0.1646 | 283 | 0.1845 |
| 32 | Two-piece | 4,947 | 0.1535 | 4,757 | 0.1554 | 296 | 0.1567 |
| 32 | Network | 4,961 | 0.1539 | 4,767 | 0.1553 | 272 | 0.1606 |
| 32 | Per-layout | 4,961 | 0.1546 | 4,767 | 0.1560 | 272 | 0.1643 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.0_w0.02.npz)

<a name="separation-20-and-weight-005"></a>

### Separation 2.0 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.05](../../figures/posterior_blobs/s2.0_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.05](../../figures/posterior_blobs/s2.0_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.05](../../figures/posterior_blobs/s2.0_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.973% · 1.3740 | 47.948% · 1.4238 | 6.078% · 1.1011 |
| 4 | Quadratic | 45.219% · 0.6698 | 47.188% · 0.7094 | 7.593% · 0.6662 |
| 4 | Two-piece | 44.163% · 0.4871 | 45.695% · 0.5094 | 10.142% · 0.4200 |
| 4 | Network | 44.894% · 0.5212 | 46.666% · 0.5499 | 8.440% · 0.5367 |
| 4 | Per-layout | 44.929% · 0.5294 | 46.720% · 0.5589 | 8.351% · 0.5485 |
| 32 | Uniform | 45.746% · 0.2850 | 47.583% · 0.3008 | 6.671% · 0.4897 |
| 32 | Quadratic | 46.092% · 0.1564 | 47.817% · 0.1622 | 6.091% · 0.1873 |
| 32 | Two-piece | 46.057% · 0.1478 | 47.800% · 0.1538 | 6.143% · 0.1548 |
| 32 | Network | 46.138% · 0.1486 | 47.847% · 0.1540 | 6.015% · 0.1738 |
| 32 | Per-layout | 46.140% · 0.1498 | 47.847% · 0.1551 | 6.013% · 0.1776 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,610 | 1.3570 | 4,793 | 1.4071 | 597 | 1.1584 |
| 4 | Quadratic | 4,512 | 0.6625 | 4,720 | 0.7065 | 768 | 0.6630 |
| 4 | Two-piece | 4,410 | 0.4844 | 4,569 | 0.5079 | 1,021 | 0.4243 |
| 4 | Network | 4,481 | 0.5172 | 4,667 | 0.5518 | 852 | 0.5526 |
| 4 | Per-layout | 4,484 | 0.5259 | 4,675 | 0.5619 | 841 | 0.5618 |
| 32 | Uniform | 4,565 | 0.2823 | 4,770 | 0.3026 | 665 | 0.4651 |
| 32 | Quadratic | 4,607 | 0.1559 | 4,781 | 0.1620 | 612 | 0.1919 |
| 32 | Two-piece | 4,605 | 0.1477 | 4,780 | 0.1538 | 615 | 0.1561 |
| 32 | Network | 4,613 | 0.1484 | 4,784 | 0.1538 | 603 | 0.1768 |
| 32 | Per-layout | 4,614 | 0.1497 | 4,784 | 0.1549 | 602 | 0.1794 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.0_w0.05.npz)

<a name="separation-20-and-weight-01"></a>

### Separation 2.0 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.1](../../figures/posterior_blobs/s2.0_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.1](../../figures/posterior_blobs/s2.0_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.1](../../figures/posterior_blobs/s2.0_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 45.356% · 1.4264 | 44.969% · 1.4079 | 9.675% · 1.1765 |
| 4 | Quadratic | 44.267% · 0.7062 | 44.067% · 0.6994 | 11.665% · 0.6621 |
| 4 | Two-piece | 42.908% · 0.5055 | 42.957% · 0.5054 | 14.135% · 0.4244 |
| 4 | Network | 43.806% · 0.5589 | 43.708% · 0.5553 | 12.486% · 0.5404 |
| 4 | Per-layout | 43.887% · 0.5743 | 43.771% · 0.5703 | 12.342% · 0.5588 |
| 32 | Uniform | 44.570% · 0.3026 | 44.488% · 0.3037 | 10.942% · 0.4255 |
| 32 | Quadratic | 44.837% · 0.1630 | 44.781% · 0.1638 | 10.382% · 0.1781 |
| 32 | Two-piece | 44.763% · 0.1530 | 44.736% · 0.1537 | 10.501% · 0.1551 |
| 32 | Network | 44.889% · 0.1551 | 44.823% · 0.1555 | 10.289% · 0.1646 |
| 32 | Per-layout | 44.893% · 0.1584 | 44.824% · 0.1589 | 10.283% · 0.1716 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,524 | 1.3990 | 4,490 | 1.3818 | 986 | 1.1572 |
| 4 | Quadratic | 4,450 | 0.7093 | 4,387 | 0.6912 | 1,163 | 0.6639 |
| 4 | Two-piece | 4,306 | 0.5087 | 4,302 | 0.5071 | 1,392 | 0.4161 |
| 4 | Network | 4,392 | 0.5620 | 4,369 | 0.5566 | 1,239 | 0.5348 |
| 4 | Per-layout | 4,400 | 0.5762 | 4,373 | 0.5685 | 1,227 | 0.5564 |
| 32 | Uniform | 4,446 | 0.3011 | 4,457 | 0.3055 | 1,097 | 0.4068 |
| 32 | Quadratic | 4,483 | 0.1628 | 4,479 | 0.1639 | 1,038 | 0.1768 |
| 32 | Two-piece | 4,476 | 0.1529 | 4,474 | 0.1538 | 1,050 | 0.1547 |
| 32 | Network | 4,486 | 0.1545 | 4,485 | 0.1562 | 1,029 | 0.1648 |
| 32 | Per-layout | 4,486 | 0.1578 | 4,485 | 0.1595 | 1,029 | 0.1723 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.0_w0.1.npz)

<a name="separation-20-and-weight-02"></a>

### Separation 2.0 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.0, w=0.2](../../figures/posterior_blobs/s2.0_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.0, w=0.2](../../figures/posterior_blobs/s2.0_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=2.0, w=0.2](../../figures/posterior_blobs/s2.0_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.390% · 1.3522 | 40.529% · 1.4156 | 20.081% · 1.3110 |
| 4 | Quadratic | 38.855% · 0.6634 | 40.146% · 0.7109 | 20.999% · 0.6877 |
| 4 | Two-piece | 38.470% · 0.4783 | 39.490% · 0.5080 | 22.040% · 0.4411 |
| 4 | Network | 38.780% · 0.5344 | 39.994% · 0.5734 | 21.226% · 0.5568 |
| 4 | Per-layout | 38.779% · 0.5360 | 39.988% · 0.5748 | 21.233% · 0.5591 |
| 32 | Uniform | 39.043% · 0.2876 | 40.300% · 0.3165 | 20.657% · 0.3819 |
| 32 | Quadratic | 39.392% · 0.1553 | 40.484% · 0.1674 | 20.124% · 0.1743 |
| 32 | Two-piece | 39.373% · 0.1458 | 40.417% · 0.1559 | 20.210% · 0.1563 |
| 32 | Network | 39.419% · 0.1473 | 40.555% · 0.1593 | 20.025% · 0.1627 |
| 32 | Per-layout | 39.412% · 0.1560 | 40.549% · 0.1689 | 20.039% · 0.1770 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,915 | 1.3432 | 4,090 | 1.4131 | 1,995 | 1.2937 |
| 4 | Quadratic | 3,872 | 0.6547 | 4,043 | 0.7159 | 2,085 | 0.6831 |
| 4 | Two-piece | 3,856 | 0.4788 | 3,949 | 0.5060 | 2,195 | 0.4329 |
| 4 | Network | 3,871 | 0.5327 | 4,014 | 0.5781 | 2,115 | 0.5611 |
| 4 | Per-layout | 3,873 | 0.5342 | 4,009 | 0.5770 | 2,118 | 0.5646 |
| 32 | Uniform | 3,906 | 0.2897 | 4,038 | 0.3173 | 2,056 | 0.3741 |
| 32 | Quadratic | 3,938 | 0.1551 | 4,049 | 0.1675 | 2,013 | 0.1743 |
| 32 | Two-piece | 3,936 | 0.1456 | 4,043 | 0.1562 | 2,021 | 0.1562 |
| 32 | Network | 3,942 | 0.1474 | 4,052 | 0.1586 | 2,006 | 0.1645 |
| 32 | Per-layout | 3,941 | 0.1560 | 4,054 | 0.1688 | 2,005 | 0.1773 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.0_w0.2.npz)

<a name="separation-24-and-weight-0005"></a>

### Separation 2.4 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.005](../../figures/posterior_blobs/s2.4_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.005](../../figures/posterior_blobs/s2.4_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.005](../../figures/posterior_blobs/s2.4_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.307% · 1.4755 | 50.065% · 1.4717 | 0.628% · 0.6567 |
| 4 | Quadratic | 48.817% · 0.7157 | 49.650% · 0.7184 | 1.533% · 0.7322 |
| 4 | Two-piece | 47.969% · 0.5276 | 48.628% · 0.5259 | 3.403% · 0.4327 |
| 4 | Network | 48.527% · 0.5422 | 49.316% · 0.5425 | 2.157% · 0.5873 |
| 4 | Per-layout | 48.549% · 0.5484 | 49.339% · 0.5487 | 2.111% · 0.6012 |
| 32 | Uniform | 48.758% · 0.2777 | 49.667% · 0.2791 | 1.575% · 2.0043 |
| 32 | Quadratic | 49.209% · 0.1611 | 50.150% · 0.1620 | 0.641% · 0.1904 |
| 32 | Two-piece | 49.180% · 0.1538 | 50.100% · 0.1544 | 0.720% · 0.1710 |
| 32 | Network | 49.230% · 0.1560 | 50.150% · 0.1564 | 0.620% · 0.1836 |
| 32 | Per-layout | 49.230% · 0.1572 | 50.150% · 0.1577 | 0.620% · 0.1978 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,940 | 1.4606 | 5,001 | 1.4471 | 59 | 0.6928 |
| 4 | Quadratic | 4,881 | 0.7120 | 4,970 | 0.7147 | 149 | 0.7265 |
| 4 | Two-piece | 4,793 | 0.5253 | 4,861 | 0.5232 | 346 | 0.4401 |
| 4 | Network | 4,852 | 0.5415 | 4,929 | 0.5397 | 219 | 0.6128 |
| 4 | Per-layout | 4,853 | 0.5468 | 4,932 | 0.5462 | 215 | 0.6254 |
| 32 | Uniform | 4,875 | 0.2772 | 4,956 | 0.2775 | 169 | 1.1443 |
| 32 | Quadratic | 4,921 | 0.1611 | 5,015 | 0.1620 | 64 | 0.1854 |
| 32 | Two-piece | 4,918 | 0.1538 | 5,010 | 0.1543 | 72 | 0.1689 |
| 32 | Network | 4,923 | 0.1560 | 5,015 | 0.1563 | 62 | 0.1843 |
| 32 | Per-layout | 4,923 | 0.1573 | 5,015 | 0.1576 | 62 | 0.1979 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.4_w0.005.npz)

<a name="separation-24-and-weight-002"></a>

### Separation 2.4 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.02](../../figures/posterior_blobs/s2.4_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.02](../../figures/posterior_blobs/s2.4_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.02](../../figures/posterior_blobs/s2.4_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 50.372% · 1.4734 | 47.536% · 1.4654 | 2.092% · 0.9782 |
| 4 | Quadratic | 49.606% · 0.7177 | 46.432% · 0.6969 | 3.962% · 0.6851 |
| 4 | Two-piece | 48.408% · 0.5201 | 45.428% · 0.5132 | 6.164% · 0.4204 |
| 4 | Network | 49.352% · 0.5853 | 46.252% · 0.5715 | 4.396% · 0.6070 |
| 4 | Per-layout | 49.354% · 0.5863 | 46.253% · 0.5724 | 4.393% · 0.6095 |
| 32 | Uniform | 49.944% · 0.2807 | 46.978% · 0.2812 | 3.078% · 0.7111 |
| 32 | Quadratic | 50.223% · 0.1590 | 47.310% · 0.1590 | 2.467% · 0.1753 |
| 32 | Two-piece | 50.169% · 0.1521 | 47.250% · 0.1520 | 2.581% · 0.1522 |
| 32 | Network | 50.270% · 0.1578 | 47.317% · 0.1574 | 2.413% · 0.1647 |
| 32 | Per-layout | 50.270% · 0.1591 | 47.312% · 0.1584 | 2.418% · 0.1723 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 5,026 | 1.4561 | 4,752 | 1.4590 | 222 | 0.9944 |
| 4 | Quadratic | 4,960 | 0.7138 | 4,642 | 0.6933 | 398 | 0.6758 |
| 4 | Two-piece | 4,844 | 0.5212 | 4,536 | 0.5087 | 620 | 0.4340 |
| 4 | Network | 4,924 | 0.5796 | 4,639 | 0.5772 | 437 | 0.6055 |
| 4 | Per-layout | 4,924 | 0.5805 | 4,639 | 0.5792 | 437 | 0.6099 |
| 32 | Uniform | 4,995 | 0.2810 | 4,692 | 0.2802 | 313 | 0.6140 |
| 32 | Quadratic | 5,023 | 0.1592 | 4,731 | 0.1590 | 246 | 0.1709 |
| 32 | Two-piece | 5,017 | 0.1521 | 4,725 | 0.1520 | 258 | 0.1513 |
| 32 | Network | 5,027 | 0.1578 | 4,731 | 0.1571 | 242 | 0.1689 |
| 32 | Per-layout | 5,027 | 0.1591 | 4,731 | 0.1584 | 242 | 0.1728 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.4_w0.02.npz)

<a name="separation-24-and-weight-005"></a>

### Separation 2.4 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.05](../../figures/posterior_blobs/s2.4_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.05](../../figures/posterior_blobs/s2.4_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.05](../../figures/posterior_blobs/s2.4_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.784% · 1.4791 | 47.557% · 1.4589 | 4.659% · 1.2428 |
| 4 | Quadratic | 46.507% · 0.7113 | 46.434% · 0.7007 | 7.059% · 0.7184 |
| 4 | Two-piece | 45.167% · 0.5145 | 45.244% · 0.5073 | 9.588% · 0.4430 |
| 4 | Network | 46.309% · 0.6101 | 46.254% · 0.5999 | 7.437% · 0.6629 |
| 4 | Per-layout | 46.407% · 0.6365 | 46.339% · 0.6261 | 7.254% · 0.6982 |
| 32 | Uniform | 47.204% · 0.2867 | 46.952% · 0.2795 | 5.844% · 0.5762 |
| 32 | Quadratic | 47.459% · 0.1596 | 47.313% · 0.1585 | 5.228% · 0.1877 |
| 32 | Two-piece | 47.380% · 0.1519 | 47.203% · 0.1503 | 5.417% · 0.1670 |
| 32 | Network | 47.485% · 0.1598 | 47.349% · 0.1587 | 5.166% · 0.1862 |
| 32 | Per-layout | 47.491% · 0.1611 | 47.350% · 0.1599 | 5.159% · 0.1868 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,777 | 1.4550 | 4,770 | 1.4458 | 453 | 1.2211 |
| 4 | Quadratic | 4,660 | 0.7130 | 4,639 | 0.6978 | 701 | 0.6987 |
| 4 | Two-piece | 4,525 | 0.5162 | 4,523 | 0.5049 | 952 | 0.4296 |
| 4 | Network | 4,643 | 0.6139 | 4,620 | 0.5957 | 737 | 0.6399 |
| 4 | Per-layout | 4,655 | 0.6416 | 4,635 | 0.6252 | 710 | 0.6693 |
| 32 | Uniform | 4,721 | 0.2865 | 4,696 | 0.2797 | 583 | 0.5117 |
| 32 | Quadratic | 4,745 | 0.1594 | 4,731 | 0.1584 | 524 | 0.1892 |
| 32 | Two-piece | 4,738 | 0.1519 | 4,720 | 0.1502 | 542 | 0.1668 |
| 32 | Network | 4,750 | 0.1603 | 4,735 | 0.1588 | 515 | 0.1818 |
| 32 | Per-layout | 4,751 | 0.1617 | 4,735 | 0.1599 | 514 | 0.1819 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.4_w0.05.npz)

<a name="separation-24-and-weight-01"></a>

### Separation 2.4 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.1](../../figures/posterior_blobs/s2.4_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.1](../../figures/posterior_blobs/s2.4_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.1](../../figures/posterior_blobs/s2.4_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.146% · 1.4562 | 45.022% · 1.4755 | 10.832% · 1.3770 |
| 4 | Quadratic | 42.990% · 0.7002 | 44.002% · 0.7230 | 13.008% · 0.7523 |
| 4 | Two-piece | 42.119% · 0.5088 | 42.920% · 0.5212 | 14.960% · 0.4599 |
| 4 | Network | 42.896% · 0.6170 | 43.910% · 0.6391 | 13.194% · 0.6915 |
| 4 | Per-layout | 42.920% · 0.6284 | 43.934% · 0.6505 | 13.146% · 0.7082 |
| 32 | Uniform | 43.620% · 0.2839 | 44.747% · 0.2967 | 11.633% · 0.4869 |
| 32 | Quadratic | 44.020% · 0.1584 | 45.071% · 0.1627 | 10.909% · 0.1808 |
| 32 | Two-piece | 43.910% · 0.1497 | 45.020% · 0.1547 | 11.070% · 0.1595 |
| 32 | Network | 44.050% · 0.1589 | 45.108% · 0.1635 | 10.843% · 0.1806 |
| 32 | Per-layout | 44.049% · 0.1722 | 45.113% · 0.1773 | 10.839% · 0.2058 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,410 | 1.4200 | 4,526 | 1.4631 | 1,064 | 1.3229 |
| 4 | Quadratic | 4,312 | 0.7036 | 4,378 | 0.7104 | 1,310 | 0.7323 |
| 4 | Two-piece | 4,213 | 0.5083 | 4,285 | 0.5166 | 1,502 | 0.4585 |
| 4 | Network | 4,290 | 0.6178 | 4,376 | 0.6333 | 1,334 | 0.6845 |
| 4 | Per-layout | 4,294 | 0.6294 | 4,380 | 0.6452 | 1,326 | 0.6971 |
| 32 | Uniform | 4,358 | 0.2821 | 4,476 | 0.2960 | 1,166 | 0.4627 |
| 32 | Quadratic | 4,402 | 0.1583 | 4,507 | 0.1624 | 1,091 | 0.1800 |
| 32 | Two-piece | 4,392 | 0.1501 | 4,502 | 0.1545 | 1,106 | 0.1583 |
| 32 | Network | 4,405 | 0.1589 | 4,511 | 0.1634 | 1,084 | 0.1797 |
| 32 | Per-layout | 4,405 | 0.1721 | 4,512 | 0.1773 | 1,083 | 0.2035 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.4_w0.1.npz)

<a name="separation-24-and-weight-02"></a>

### Separation 2.4 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=2.4, w=0.2](../../figures/posterior_blobs/s2.4_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=2.4, w=0.2](../../figures/posterior_blobs/s2.4_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=2.4, w=0.2](../../figures/posterior_blobs/s2.4_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 40.155% · 1.4803 | 39.570% · 1.4715 | 20.275% · 1.3921 |
| 4 | Quadratic | 39.381% · 0.7144 | 39.111% · 0.7191 | 21.509% · 0.7077 |
| 4 | Two-piece | 38.907% · 0.5174 | 38.647% · 0.5180 | 22.446% · 0.4520 |
| 4 | Network | 39.377% · 0.6440 | 39.101% · 0.6473 | 21.521% · 0.6507 |
| 4 | Per-layout | 39.377% · 0.6431 | 39.100% · 0.6463 | 21.522% · 0.6495 |
| 32 | Uniform | 39.745% · 0.2968 | 39.444% · 0.2987 | 20.811% · 0.3693 |
| 32 | Quadratic | 39.939% · 0.1615 | 39.568% · 0.1606 | 20.492% · 0.1692 |
| 32 | Two-piece | 39.900% · 0.1530 | 39.547% · 0.1526 | 20.553% · 0.1517 |
| 32 | Network | 39.961% · 0.1617 | 39.608% · 0.1613 | 20.430% · 0.1688 |
| 32 | Per-layout | 39.961% · 0.1672 | 39.606% · 0.1667 | 20.433% · 0.1766 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,032 | 1.4741 | 3,964 | 1.4586 | 2,004 | 1.3872 |
| 4 | Quadratic | 3,959 | 0.7232 | 3,906 | 0.7145 | 2,135 | 0.6936 |
| 4 | Two-piece | 3,894 | 0.5177 | 3,867 | 0.5169 | 2,239 | 0.4469 |
| 4 | Network | 3,961 | 0.6566 | 3,914 | 0.6474 | 2,125 | 0.6349 |
| 4 | Per-layout | 3,963 | 0.6568 | 3,910 | 0.6440 | 2,127 | 0.6345 |
| 32 | Uniform | 3,975 | 0.2969 | 3,949 | 0.3000 | 2,076 | 0.3580 |
| 32 | Quadratic | 3,994 | 0.1616 | 3,957 | 0.1606 | 2,049 | 0.1686 |
| 32 | Two-piece | 3,990 | 0.1530 | 3,954 | 0.1522 | 2,056 | 0.1520 |
| 32 | Network | 3,997 | 0.1620 | 3,961 | 0.1614 | 2,042 | 0.1682 |
| 32 | Per-layout | 3,997 | 0.1676 | 3,960 | 0.1666 | 2,043 | 0.1765 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s2.4_w0.2.npz)

<a name="separation-32-and-weight-0005"></a>

### Separation 3.2 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.005](../../figures/posterior_blobs/s3.2_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.005](../../figures/posterior_blobs/s3.2_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.005](../../figures/posterior_blobs/s3.2_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 50.425% · 1.5526 | 49.164% · 1.5683 | 0.411% · 0.8182 |
| 4 | Quadratic | 49.617% · 0.7161 | 48.452% · 0.7336 | 1.931% · 1.1824 |
| 4 | Two-piece | 49.118% · 0.5547 | 47.813% · 0.5581 | 3.069% · 0.5371 |
| 4 | Network | 49.650% · 0.6538 | 48.455% · 0.6673 | 1.895% · 1.2501 |
| 4 | Per-layout | 49.639% · 0.6667 | 48.445% · 0.6810 | 1.916% · 1.3930 |
| 32 | Uniform | 50.155% · 0.2723 | 49.075% · 0.2782 | 0.770% · 1.3009 |
| 32 | Quadratic | 50.240% · 0.1577 | 49.210% · 0.1612 | 0.550% · 0.1576 |
| 32 | Two-piece | 50.170% · 0.1515 | 49.120% · 0.1549 | 0.710% · 0.2141 |
| 32 | Network | 50.250% · 0.1791 | 49.210% · 0.1828 | 0.540% · 0.1965 |
| 32 | Per-layout | 50.210% · 0.1566 | 49.190% · 0.1601 | 0.600% · 0.1831 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 5,050 | 1.5456 | 4,913 | 1.5465 | 37 | 0.7203 |
| 4 | Quadratic | 4,951 | 0.7070 | 4,846 | 0.7310 | 203 | 0.8798 |
| 4 | Two-piece | 4,911 | 0.5534 | 4,781 | 0.5554 | 308 | 0.4690 |
| 4 | Network | 4,963 | 0.6500 | 4,840 | 0.6621 | 197 | 0.9833 |
| 4 | Per-layout | 4,961 | 0.6631 | 4,842 | 0.6774 | 197 | 1.1041 |
| 32 | Uniform | 5,019 | 0.2737 | 4,905 | 0.2769 | 76 | 0.9946 |
| 32 | Quadratic | 5,024 | 0.1577 | 4,921 | 0.1612 | 55 | 0.1533 |
| 32 | Two-piece | 5,017 | 0.1515 | 4,912 | 0.1548 | 71 | 0.2004 |
| 32 | Network | 5,025 | 0.1791 | 4,921 | 0.1827 | 54 | 0.1936 |
| 32 | Per-layout | 5,021 | 0.1566 | 4,919 | 0.1601 | 60 | 0.1808 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s3.2_w0.005.npz)

<a name="separation-32-and-weight-002"></a>

### Separation 3.2 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.02](../../figures/posterior_blobs/s3.2_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.02](../../figures/posterior_blobs/s3.2_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.02](../../figures/posterior_blobs/s3.2_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.532% · 1.6126 | 48.432% · 1.5924 | 2.037% · 1.5464 |
| 4 | Quadratic | 48.395% · 0.7476 | 47.227% · 0.7360 | 4.378% · 1.1214 |
| 4 | Two-piece | 47.612% · 0.5687 | 46.455% · 0.5601 | 5.933% · 0.5902 |
| 4 | Network | 48.494% · 0.7637 | 47.322% · 0.7513 | 4.183% · 1.3092 |
| 4 | Per-layout | 48.505% · 0.7701 | 47.332% · 0.7575 | 4.163% · 1.3205 |
| 32 | Uniform | 49.302% · 0.2842 | 48.262% · 0.2842 | 2.436% · 0.6154 |
| 32 | Quadratic | 49.360% · 0.1628 | 48.360% · 0.1633 | 2.280% · 0.1860 |
| 32 | Two-piece | 49.310% · 0.1574 | 48.300% · 0.1573 | 2.390% · 0.1688 |
| 32 | Network | 49.360% · 0.1900 | 48.361% · 0.1903 | 2.279% · 0.2722 |
| 32 | Per-layout | 49.360% · 0.1787 | 48.389% · 0.1805 | 2.251% · 0.2032 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,946 | 1.5874 | 4,842 | 1.5767 | 212 | 1.3881 |
| 4 | Quadratic | 4,828 | 0.7369 | 4,722 | 0.7363 | 450 | 1.0092 |
| 4 | Two-piece | 4,760 | 0.5656 | 4,648 | 0.5598 | 592 | 0.5353 |
| 4 | Network | 4,835 | 0.7512 | 4,737 | 0.7552 | 428 | 1.1526 |
| 4 | Per-layout | 4,838 | 0.7584 | 4,739 | 0.7624 | 423 | 1.1611 |
| 32 | Uniform | 4,930 | 0.2841 | 4,826 | 0.2839 | 244 | 0.5785 |
| 32 | Quadratic | 4,936 | 0.1628 | 4,836 | 0.1633 | 228 | 0.1831 |
| 32 | Two-piece | 4,931 | 0.1574 | 4,830 | 0.1573 | 239 | 0.1661 |
| 32 | Network | 4,936 | 0.1900 | 4,836 | 0.1903 | 228 | 0.2677 |
| 32 | Per-layout | 4,936 | 0.1787 | 4,839 | 0.1805 | 225 | 0.2007 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s3.2_w0.02.npz)

<a name="separation-32-and-weight-005"></a>

### Separation 3.2 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.05](../../figures/posterior_blobs/s3.2_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.05](../../figures/posterior_blobs/s3.2_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.05](../../figures/posterior_blobs/s3.2_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.755% · 1.5703 | 47.002% · 1.5771 | 5.244% · 1.6200 |
| 4 | Quadratic | 46.572% · 0.7259 | 45.985% · 0.7340 | 7.444% · 0.9510 |
| 4 | Two-piece | 45.946% · 0.5539 | 45.283% · 0.5563 | 8.771% · 0.5400 |
| 4 | Network | 46.741% · 0.7865 | 46.154% · 0.7969 | 7.105% · 1.0896 |
| 4 | Per-layout | 46.751% · 0.7945 | 46.165% · 0.8051 | 7.084% · 1.1018 |
| 32 | Uniform | 47.616% · 0.2800 | 46.836% · 0.2789 | 5.548% · 0.4305 |
| 32 | Quadratic | 47.700% · 0.1591 | 46.880% · 0.1585 | 5.420% · 0.1733 |
| 32 | Two-piece | 47.590% · 0.1527 | 46.820% · 0.1530 | 5.590% · 0.1614 |
| 32 | Network | 47.739% · 0.1888 | 46.934% · 0.1883 | 5.327% · 0.2031 |
| 32 | Per-layout | 47.738% · 0.1915 | 46.933% · 0.1910 | 5.329% · 0.2076 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,768 | 1.5387 | 4,712 | 1.5673 | 520 | 1.5037 |
| 4 | Quadratic | 4,656 | 0.7209 | 4,604 | 0.7346 | 740 | 0.8856 |
| 4 | Two-piece | 4,591 | 0.5487 | 4,528 | 0.5539 | 881 | 0.5221 |
| 4 | Network | 4,671 | 0.7810 | 4,619 | 0.7949 | 710 | 1.0159 |
| 4 | Per-layout | 4,670 | 0.7870 | 4,621 | 0.8045 | 709 | 1.0261 |
| 32 | Uniform | 4,762 | 0.2796 | 4,684 | 0.2790 | 554 | 0.4138 |
| 32 | Quadratic | 4,770 | 0.1589 | 4,688 | 0.1585 | 542 | 0.1725 |
| 32 | Two-piece | 4,759 | 0.1525 | 4,682 | 0.1530 | 559 | 0.1601 |
| 32 | Network | 4,774 | 0.1887 | 4,694 | 0.1887 | 532 | 0.1989 |
| 32 | Per-layout | 4,774 | 0.1913 | 4,694 | 0.1914 | 532 | 0.2028 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s3.2_w0.05.npz)

<a name="separation-32-and-weight-01"></a>

### Separation 3.2 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.1](../../figures/posterior_blobs/s3.2_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.1](../../figures/posterior_blobs/s3.2_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.1](../../figures/posterior_blobs/s3.2_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.264% · 1.5765 | 44.968% · 1.5778 | 10.768% · 1.7283 |
| 4 | Quadratic | 43.312% · 0.7443 | 44.058% · 0.7421 | 12.630% · 0.9041 |
| 4 | Two-piece | 42.672% · 0.5601 | 43.631% · 0.5648 | 13.697% · 0.5509 |
| 4 | Network | 43.475% · 0.8332 | 44.180% · 0.8298 | 12.345% · 1.0687 |
| 4 | Per-layout | 43.527% · 0.8785 | 44.222% · 0.8747 | 12.251% · 1.1295 |
| 32 | Uniform | 44.405% · 0.2908 | 44.935% · 0.2878 | 10.660% · 0.4081 |
| 32 | Quadratic | 44.480% · 0.1631 | 44.990% · 0.1615 | 10.530% · 0.1778 |
| 32 | Two-piece | 44.410% · 0.1571 | 44.920% · 0.1555 | 10.670% · 0.1624 |
| 32 | Network | 44.519% · 0.1932 | 45.004% · 0.1904 | 10.477% · 0.2223 |
| 32 | Per-layout | 44.519% · 0.2067 | 45.002% · 0.2036 | 10.479% · 0.2436 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,416 | 1.5549 | 4,503 | 1.5790 | 1,081 | 1.6542 |
| 4 | Quadratic | 4,342 | 0.7455 | 4,409 | 0.7405 | 1,249 | 0.8443 |
| 4 | Two-piece | 4,269 | 0.5594 | 4,367 | 0.5665 | 1,364 | 0.5305 |
| 4 | Network | 4,349 | 0.8302 | 4,415 | 0.8290 | 1,236 | 1.0188 |
| 4 | Per-layout | 4,356 | 0.8763 | 4,415 | 0.8693 | 1,229 | 1.0723 |
| 32 | Uniform | 4,439 | 0.2899 | 4,494 | 0.2878 | 1,067 | 0.4082 |
| 32 | Quadratic | 4,448 | 0.1630 | 4,499 | 0.1616 | 1,053 | 0.1778 |
| 32 | Two-piece | 4,441 | 0.1570 | 4,492 | 0.1556 | 1,067 | 0.1625 |
| 32 | Network | 4,452 | 0.1932 | 4,501 | 0.1908 | 1,047 | 0.2207 |
| 32 | Per-layout | 4,453 | 0.2073 | 4,500 | 0.2035 | 1,047 | 0.2415 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s3.2_w0.1.npz)

<a name="separation-32-and-weight-02"></a>

### Separation 3.2 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=3.2, w=0.2](../../figures/posterior_blobs/s3.2_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=3.2, w=0.2](../../figures/posterior_blobs/s3.2_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=3.2, w=0.2](../../figures/posterior_blobs/s3.2_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 39.458% · 1.6384 | 40.846% · 1.5731 | 19.696% · 1.7328 |
| 4 | Quadratic | 38.797% · 0.7665 | 40.239% · 0.7470 | 20.965% · 0.8667 |
| 4 | Two-piece | 38.429% · 0.5731 | 39.873% · 0.5611 | 21.698% · 0.5541 |
| 4 | Network | 38.904% · 0.8783 | 40.361% · 0.8565 | 20.735% · 1.0271 |
| 4 | Per-layout | 38.872% · 0.8233 | 40.329% · 0.8028 | 20.799% · 0.9565 |
| 32 | Uniform | 39.573% · 0.3056 | 41.040% · 0.2933 | 19.387% · 0.3618 |
| 32 | Quadratic | 39.630% · 0.1690 | 41.070% · 0.1617 | 19.300% · 0.1726 |
| 32 | Two-piece | 39.550% · 0.1618 | 41.040% · 0.1559 | 19.410% · 0.1611 |
| 32 | Network | 39.652% · 0.1987 | 41.089% · 0.1897 | 19.259% · 0.2091 |
| 32 | Per-layout | 39.649% · 0.2265 | 41.084% · 0.2159 | 19.266% · 0.2459 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,950 | 1.6275 | 4,068 | 1.5518 | 1,982 | 1.6775 |
| 4 | Quadratic | 3,886 | 0.7661 | 4,022 | 0.7434 | 2,092 | 0.8432 |
| 4 | Two-piece | 3,846 | 0.5746 | 3,984 | 0.5564 | 2,170 | 0.5442 |
| 4 | Network | 3,889 | 0.8718 | 4,027 | 0.8501 | 2,084 | 1.0099 |
| 4 | Per-layout | 3,895 | 0.8236 | 4,027 | 0.7971 | 2,078 | 0.9294 |
| 32 | Uniform | 3,959 | 0.3064 | 4,103 | 0.2925 | 1,938 | 0.3566 |
| 32 | Quadratic | 3,963 | 0.1690 | 4,107 | 0.1616 | 1,930 | 0.1721 |
| 32 | Two-piece | 3,955 | 0.1619 | 4,104 | 0.1558 | 1,941 | 0.1606 |
| 32 | Network | 3,965 | 0.1986 | 4,109 | 0.1897 | 1,926 | 0.2085 |
| 32 | Per-layout | 3,965 | 0.2266 | 4,109 | 0.2161 | 1,926 | 0.2442 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s3.2_w0.2.npz)

<a name="separation-40-and-weight-0005"></a>

### Separation 4.0 and weight 0.005

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.005](../../figures/posterior_blobs/s4.0_w0.005_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.005](../../figures/posterior_blobs/s4.0_w0.005_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.005](../../figures/posterior_blobs/s4.0_w0.005.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 49.720% · 1.5398 | 49.365% · 1.5169 | 0.916% · 3.5671 |
| 4 | Quadratic | 48.922% · 0.6886 | 48.639% · 0.6813 | 2.439% · 4.0838 |
| 4 | Two-piece | 48.881% · 0.5772 | 48.567% · 0.5696 | 2.552% · 0.8592 |
| 4 | Network | 48.962% · 0.7760 | 48.647% · 0.7651 | 2.391% · 5.0587 |
| 4 | Per-layout | 49.003% · 0.6997 | 48.695% · 0.6902 | 2.302% · 4.3052 |
| 32 | Uniform | 49.900% · 0.2726 | 49.590% · 0.2691 | 0.510% · 0.4699 |
| 32 | Quadratic | 49.900% · 0.1575 | 49.590% · 0.1558 | 0.510% · 0.1981 |
| 32 | Two-piece | 49.890% · 0.1531 | 49.590% · 0.1516 | 0.520% · 0.1640 |
| 32 | Network | 49.910% · 0.2239 | 49.590% · 0.2211 | 0.500% · 0.3541 |
| 32 | Per-layout | 49.900% · 0.1671 | 49.590% · 0.1654 | 0.510% · 0.2101 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,958 | 1.5155 | 4,949 | 1.5269 | 93 | 2.2178 |
| 4 | Quadratic | 4,886 | 0.6840 | 4,860 | 0.6784 | 254 | 2.4528 |
| 4 | Two-piece | 4,889 | 0.5763 | 4,856 | 0.5668 | 255 | 0.6533 |
| 4 | Network | 4,888 | 0.7691 | 4,868 | 0.7664 | 244 | 2.8245 |
| 4 | Per-layout | 4,895 | 0.6959 | 4,870 | 0.6919 | 235 | 2.7574 |
| 32 | Uniform | 4,990 | 0.2726 | 4,959 | 0.2691 | 51 | 0.4427 |
| 32 | Quadratic | 4,990 | 0.1575 | 4,959 | 0.1558 | 51 | 0.1912 |
| 32 | Two-piece | 4,989 | 0.1531 | 4,959 | 0.1516 | 52 | 0.1583 |
| 32 | Network | 4,991 | 0.2239 | 4,959 | 0.2212 | 50 | 0.3442 |
| 32 | Per-layout | 4,990 | 0.1671 | 4,959 | 0.1654 | 51 | 0.2041 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s4.0_w0.005.npz)

<a name="separation-40-and-weight-002"></a>

### Separation 4.0 and weight 0.02

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.02](../../figures/posterior_blobs/s4.0_w0.02_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.02](../../figures/posterior_blobs/s4.0_w0.02_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.02](../../figures/posterior_blobs/s4.0_w0.02.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 48.949% · 1.5656 | 48.138% · 1.5458 | 2.913% · 2.7279 |
| 4 | Quadratic | 48.354% · 0.7186 | 47.585% · 0.7084 | 4.061% · 1.8272 |
| 4 | Two-piece | 48.054% · 0.5874 | 47.380% · 0.5827 | 4.567% · 0.7212 |
| 4 | Network | 48.201% · 0.8947 | 47.409% · 0.8811 | 4.390% · 3.3197 |
| 4 | Per-layout | 48.238% · 0.8295 | 47.454% · 0.8174 | 4.309% · 2.9432 |
| 32 | Uniform | 49.265% · 0.2758 | 48.469% · 0.2723 | 2.266% · 0.3686 |
| 32 | Quadratic | 49.260% · 0.1591 | 48.470% · 0.1576 | 2.270% · 0.1733 |
| 32 | Two-piece | 49.230% · 0.1545 | 48.420% · 0.1524 | 2.350% · 0.1662 |
| 32 | Network | 49.280% · 0.2294 | 48.474% · 0.2261 | 2.246% · 0.2902 |
| 32 | Per-layout | 49.274% · 0.2182 | 48.480% · 0.2158 | 2.246% · 0.2635 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,910 | 1.5777 | 4,820 | 1.5508 | 270 | 2.1808 |
| 4 | Quadratic | 4,834 | 0.7150 | 4,759 | 0.7092 | 407 | 1.4455 |
| 4 | Two-piece | 4,804 | 0.5838 | 4,737 | 0.5795 | 459 | 0.6342 |
| 4 | Network | 4,815 | 0.8862 | 4,733 | 0.8769 | 452 | 2.5091 |
| 4 | Per-layout | 4,825 | 0.8263 | 4,737 | 0.8124 | 438 | 2.2899 |
| 32 | Uniform | 4,927 | 0.2761 | 4,847 | 0.2724 | 226 | 0.3552 |
| 32 | Quadratic | 4,926 | 0.1591 | 4,847 | 0.1576 | 227 | 0.1732 |
| 32 | Two-piece | 4,923 | 0.1544 | 4,842 | 0.1524 | 235 | 0.1653 |
| 32 | Network | 4,928 | 0.2294 | 4,848 | 0.2267 | 224 | 0.2788 |
| 32 | Per-layout | 4,927 | 0.2179 | 4,848 | 0.2159 | 225 | 0.2697 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s4.0_w0.02.npz)

<a name="separation-40-and-weight-005"></a>

### Separation 4.0 and weight 0.05

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.05](../../figures/posterior_blobs/s4.0_w0.05_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.05](../../figures/posterior_blobs/s4.0_w0.05_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.05](../../figures/posterior_blobs/s4.0_w0.05.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 47.579% · 1.5567 | 46.108% · 1.6105 | 6.313% · 2.6167 |
| 4 | Quadratic | 47.038% · 0.7232 | 45.571% · 0.7461 | 7.391% · 1.2894 |
| 4 | Two-piece | 46.638% · 0.5761 | 45.123% · 0.5948 | 8.239% · 0.7273 |
| 4 | Network | 47.076% · 0.9673 | 45.582% · 0.9936 | 7.342% · 2.1160 |
| 4 | Per-layout | 47.075% · 0.9043 | 45.579% · 0.9282 | 7.346% · 1.9236 |
| 32 | Uniform | 48.090% · 0.2756 | 46.550% · 0.2819 | 5.361% · 0.3900 |
| 32 | Quadratic | 48.090% · 0.1590 | 46.550% · 0.1627 | 5.360% · 0.1917 |
| 32 | Two-piece | 48.050% · 0.1546 | 46.480% · 0.1573 | 5.470% · 0.1818 |
| 32 | Network | 48.099% · 0.2273 | 46.570% · 0.2326 | 5.330% · 0.3050 |
| 32 | Per-layout | 48.100% · 0.2251 | 46.579% · 0.2312 | 5.321% · 0.2903 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,780 | 1.5697 | 4,612 | 1.6036 | 608 | 2.2760 |
| 4 | Quadratic | 4,709 | 0.7244 | 4,559 | 0.7459 | 732 | 1.1153 |
| 4 | Two-piece | 4,665 | 0.5752 | 4,512 | 0.5915 | 823 | 0.6559 |
| 4 | Network | 4,717 | 0.9690 | 4,558 | 0.9939 | 725 | 1.8033 |
| 4 | Per-layout | 4,718 | 0.9077 | 4,562 | 0.9346 | 720 | 1.6217 |
| 32 | Uniform | 4,809 | 0.2757 | 4,656 | 0.2827 | 535 | 0.3791 |
| 32 | Quadratic | 4,809 | 0.1590 | 4,655 | 0.1626 | 536 | 0.1907 |
| 32 | Two-piece | 4,805 | 0.1546 | 4,648 | 0.1572 | 547 | 0.1804 |
| 32 | Network | 4,810 | 0.2273 | 4,657 | 0.2325 | 533 | 0.3024 |
| 32 | Per-layout | 4,810 | 0.2251 | 4,658 | 0.2313 | 532 | 0.2877 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s4.0_w0.05.npz)

<a name="separation-40-and-weight-01"></a>

### Separation 4.0 and weight 0.1

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.1](../../figures/posterior_blobs/s4.0_w0.1_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.1](../../figures/posterior_blobs/s4.0_w0.1_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.1](../../figures/posterior_blobs/s4.0_w0.1.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 44.611% · 1.6106 | 44.096% · 1.6045 | 11.293% · 2.2702 |
| 4 | Quadratic | 44.125% · 0.7486 | 43.658% · 0.7499 | 12.216% · 1.1182 |
| 4 | Two-piece | 43.780% · 0.5946 | 43.420% · 0.5983 | 12.800% · 0.6649 |
| 4 | Network | 44.184% · 1.0382 | 43.736% · 1.0373 | 12.080% · 1.7075 |
| 4 | Per-layout | 44.176% · 0.9951 | 43.725% · 0.9942 | 12.099% · 1.6294 |
| 32 | Uniform | 45.077% · 0.2815 | 44.713% · 0.2874 | 10.210% · 0.3478 |
| 32 | Quadratic | 45.070% · 0.1610 | 44.710% · 0.1640 | 10.220% · 0.1712 |
| 32 | Two-piece | 45.060% · 0.1571 | 44.630% · 0.1585 | 10.310% · 0.1641 |
| 32 | Network | 45.110% · 0.2303 | 44.732% · 0.2334 | 10.158% · 0.2640 |
| 32 | Per-layout | 45.110% · 0.2185 | 44.732% · 0.2215 | 10.158% · 0.2443 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,452 | 1.5917 | 4,409 | 1.5926 | 1,139 | 2.0591 |
| 4 | Quadratic | 4,416 | 0.7477 | 4,356 | 0.7384 | 1,228 | 1.0509 |
| 4 | Two-piece | 4,378 | 0.5924 | 4,342 | 0.5956 | 1,280 | 0.6191 |
| 4 | Network | 4,418 | 1.0341 | 4,371 | 1.0303 | 1,211 | 1.5563 |
| 4 | Per-layout | 4,422 | 0.9953 | 4,371 | 0.9899 | 1,207 | 1.4828 |
| 32 | Uniform | 4,508 | 0.2818 | 4,471 | 0.2871 | 1,021 | 0.3458 |
| 32 | Quadratic | 4,507 | 0.1610 | 4,471 | 0.1640 | 1,022 | 0.1705 |
| 32 | Two-piece | 4,506 | 0.1571 | 4,463 | 0.1584 | 1,031 | 0.1632 |
| 32 | Network | 4,511 | 0.2303 | 4,473 | 0.2331 | 1,016 | 0.2631 |
| 32 | Per-layout | 4,511 | 0.2185 | 4,473 | 0.2212 | 1,016 | 0.2439 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s4.0_w0.1.npz)

<a name="separation-40-and-weight-02"></a>

### Separation 4.0 and weight 0.2

[Back to layout table](#layouts)

**4 steps by blob**

![Separate blobs and nearest-mean boundaries at 4 steps, s=4.0, w=0.2](../../figures/posterior_blobs/s4.0_w0.2_regions_4.png)

**32 steps by blob**

![Separate blobs and nearest-mean boundaries at 32 steps, s=4.0, w=0.2](../../figures/posterior_blobs/s4.0_w0.2_regions_32.png)

**All blobs together**

![Posterior draws for s=4.0, w=0.2](../../figures/posterior_blobs/s4.0_w0.2.png)

**EM estimates** · Weight and per-axis variance at the fixed means.

| Steps | Schedule | Left | Right | Rare |
|---:|:---|:---|:---|:---|
| 4 | Uniform | 38.761% · 1.5880 | 39.553% · 1.6643 | 21.686% · 2.0140 |
| 4 | Quadratic | 38.705% · 0.7521 | 39.464% · 0.7953 | 21.831% · 0.9173 |
| 4 | Two-piece | 38.488% · 0.5906 | 39.132% · 0.6147 | 22.379% · 0.6337 |
| 4 | Network | 38.669% · 1.0628 | 39.448% · 1.1178 | 21.883% · 1.4087 |
| 4 | Per-layout | 38.685% · 0.9688 | 39.464% · 1.0209 | 21.852% · 1.2649 |
| 32 | Uniform | 39.323% · 0.2795 | 40.069% · 0.2922 | 20.608% · 0.3176 |
| 32 | Quadratic | 39.310% · 0.1589 | 40.080% · 0.1667 | 20.610% · 0.1667 |
| 32 | Two-piece | 39.280% · 0.1540 | 40.010% · 0.1607 | 20.710% · 0.1618 |
| 32 | Network | 39.344% · 0.2238 | 40.080% · 0.2327 | 20.576% · 0.2441 |
| 32 | Per-layout | 39.280% · 0.1524 | 40.030% · 0.1594 | 20.690% · 0.1582 |

**Sampled labels** · Count and average of the x and y sample variances with denominator $n-1$.

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,881 | 1.5774 | 3,950 | 1.6491 | 2,169 | 1.9297 |
| 4 | Quadratic | 3,868 | 0.7477 | 3,949 | 0.7939 | 2,183 | 0.8894 |
| 4 | Two-piece | 3,848 | 0.5879 | 3,914 | 0.6131 | 2,238 | 0.6168 |
| 4 | Network | 3,872 | 1.0618 | 3,943 | 1.1140 | 2,185 | 1.3452 |
| 4 | Per-layout | 3,873 | 0.9691 | 3,942 | 1.0138 | 2,185 | 1.2168 |
| 32 | Uniform | 3,932 | 0.2793 | 4,007 | 0.2923 | 2,061 | 0.3165 |
| 32 | Quadratic | 3,931 | 0.1589 | 4,008 | 0.1667 | 2,061 | 0.1663 |
| 32 | Two-piece | 3,928 | 0.1540 | 4,001 | 0.1607 | 2,071 | 0.1613 |
| 32 | Network | 3,935 | 0.2244 | 4,008 | 0.2327 | 2,057 | 0.2422 |
| 32 | Per-layout | 3,928 | 0.1524 | 4,003 | 0.1594 | 2,069 | 0.1579 |

[Back to layout table](#layouts) · [Sample arrays](../../results/posterior_blobs/samples/s4.0_w0.2.npz)

## Reproduction

From the repository root, with NumPy, SciPy, PyTorch and Matplotlib installed, run

    PYTHONPATH=src python3 -m experiments.posterior_blobs_experiment

Add `--reuse-samples` to keep the saved denoised coordinates and uniform draws, refit EM, replace labels and regenerate the plots and tables.

The [experiment script](../../src/experiments/posterior_blobs_experiment.py) uses seed 940 with separate streams for noisy inputs and posterior draws per layout.
Each [NPZ archive](../../results/posterior_blobs/samples/) contains the original generation parameters, `terminal` inputs, `label_uniforms`, and ten outputs.
For example, `two_piece_32` is the array of 10,000 denoised coordinate pairs, `two_piece_32_grid` gives its noise variances and `two_piece_32_labels` gives its sampled labels (0 left, 1 right, 2 rare).
The fixed centers are stored in `two_piece_32_em_means`. The estimates are stored in `two_piece_32_em_variances` and `two_piece_32_em_weights`.
Use `models.blob_em.posterior(points, means, variances, weights)` with those arrays to recover the probabilities.
