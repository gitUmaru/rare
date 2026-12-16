# Blob membership and spread after denoising

Each of 30 layouts starts with 10,000 noisy points. Five schedules and two step counts give 300 runs.
Each point gets **one sampled Gaussian component label** after denoising. This determines which blob's plot and variance it contributes to.

[Relative variance](#relative-variance-by-blob) · [Browse layouts](#layouts) · [Blob and region counts](../results/posterior_blobs/regions.csv) · [All variances](../results/posterior_blobs/variances.csv) · [Reproduction](#reproduction)

## Where points from each blob land

Each layout has two figures with **one row per posterior-sampled blob** and one column per schedule.
The dark lines separate the starter's nearest-mean regions. The rare region lies above $y=|x|$. Below that V, the ray $x=0, y\leq 0$ separates left and right.
These boundaries depend on geometry alone. The posterior also uses the mixture weights.

Points keep their sampled blob's color in every region. **Outside** gives the percentage of that row's blob closer to another mean. The two counts below it show how many points fall in each of the other regions.
The plots show final positions. Overlap occurs even in clean Gaussian draws, so a point outside its own region does not by itself imply a sampling error or a trajectory crossing.

### Example with overlapping blobs

At [separation 0.4 and weight 0.005](#separation-04-and-weight-0005), the 32-step two-piece sampler gives the following counts.

| Sampled blob | Left region | Right region | Rare region | Outside own region |
|:---|---:|---:|---:|---:|
| Left | 3,791 | 377 | 869 | 24.7% |
| Right | 393 | 3,690 | 823 | 24.8% |
| Rare | 10 | 9 | 38 | 33.3% |

Of the 1,730 points in the rare region, **1,692 (97.8%)** have a left or right blob label. Only 38 have a rare blob label.


## Results

The clean variance is **0.1225** on each axis of each blob. The table shows the median across 30 layouts, giving each layout equal weight.
For each layout and blob, the reported variance is the average of the two sample variances, $(s_x^2+s_y^2)/2$, around that group's own sample means with denominator $n-1$.
The value in parentheses gives the variance as a multiple of the clean target.

| Steps | Schedule | Left variance | Right variance | Rare variance |
|---:|:---|---:|---:|---:|
| 4 | Uniform | 1.2837 (10.48×) | 1.2851 (10.49×) | 0.9484 (7.74×) |
| 4 | Quadratic | 0.6720 (5.49×) | 0.6773 (5.53×) | 0.7079 (5.78×) |
| 4 | Two-piece | 0.5133 (4.19×) | 0.5153 (4.21×) | 0.4725 (3.86×) |
| 4 | Network | 0.5775 (4.71×) | 0.5804 (4.74×) | 0.7059 (5.76×) |
| 4 | Per-layout | 0.5967 (4.87×) | 0.5942 (4.85×) | 0.7086 (5.78×) |
| 32 | Uniform | 0.2760 (2.25×) | 0.2772 (2.26×) | 0.3385 (2.76×) |
| 32 | Quadratic | 0.1587 (1.30×) | 0.1593 (1.30×) | 0.1694 (1.38×) |
| 32 | Two-piece | 0.1530 (1.25×) | 0.1538 (1.26×) | 0.1573 (1.28×) |
| 32 | Network | 0.1646 (1.34×) | 0.1668 (1.36×) | 0.1828 (1.49×) |
| 32 | Per-layout | 0.1611 (1.32×) | 0.1626 (1.33×) | 0.1709 (1.40×) |

- **More steps reduced spread in 450 of 450 paired comparisons** across 30 layouts, five schedules and three blobs. Two-piece gave the closest median to the clean variance for each blob at both budgets.
- **Count and spread measure different things.** At [separation 4.0 and weight 0.005](#separation-40-and-weight-0005), the 32-step network schedule assigned 50 points to the rare blob (expected clean count 50). Their variance was 0.3442, or 2.81 times the target. Two-piece assigned 52 points with variance 0.1583.
- Each layout uses one noisy sample and one set of posterior draws. Estimates for small groups can vary substantially across draws.

## Relative variance by blob

Each heatmap shows all 300 runs on the same logarithmic color scale. Each cell divides the blob's mean axis variance by 0.1225. A value of 1.00× matches the clean variance.
We calculate each common blob's variance separately, including all points assigned to it across the three regions.

### Left common blob

![Left common blob relative variance for all 300 runs](../figures/posterior_blobs/left_variance.png)

### Right common blob

![Right common blob relative variance for all 300 runs](../figures/posterior_blobs/right_variance.png)

### Rare blob

![Rare blob relative variance for all 300 runs](../figures/posterior_blobs/rare_variance.png)

## How a point gets its color

The clean mixture has means $(-s,0)$, $(s,0)$ and $(0,s)$, with weights $\pi=((1-w)/2,(1-w)/2,w)$ and common standard deviation $\sigma=0.35$.
For each denoised point $z=(x,y)$, the clean mixture gives the following posterior for blob $k$.

$$
P(K=k\mid z)=
\frac{\pi_k \exp(-\lVert z-\mu_k\rVert^2/(2\sigma^2))}
{\sum_{j=1}^3\pi_j \exp(-\lVert z-\mu_j\rVert^2/(2\sigma^2))}.
$$

We sample $K$ from these three probabilities. A point can receive any blob label with positive posterior probability.
For example, the origin is equally far from all three means, so its rare posterior is exactly $w$.
The label represents a draw from the clean model's posterior at the output point. The original component of the noisy input remains unknown.

The [starter generator](../src/starter/generate_data.py) draws from the mixture with variance $0.35^2+16$ per axis.
The [starter sampler](../src/starter/starter.py) uses the exact score and explicit Euler steps from added variance 16 to 0.
Within a layout all ten runs share the noisy inputs and one independent uniform draw per point for sampling the label from each run's posterior.

The [factor sweep](FACTOR_SWEEP.md) defines the schedules. Uniform spaces steps equally in variance, quadratic spaces them equally in noise standard deviation, and two-piece splits the steps equally between noise levels 4 to 1 and 1 to 0.
Network predicts the grid from the layout. Per-layout fits one grid for each layout and step count.
Both learned methods trained against a smoothed nearest-mean region objective. The posterior labels here measure component membership.

We reused the saved networks and 40 matching per-layout grids. For separations 3.0 and 5.0 we fitted [20 additional grids](../results/posterior_blobs/extra_schedules.json) on independent draws with the original optimizer and settings (300 iterations of 8,192 points each).
At separation **5.0** the network extrapolates beyond its training range of 0.4 to 4.0.

<a name="layouts"></a>

## Layouts

Select a rare weight in the row for the desired separation. Crosses mark the clean means. Axes match within each figure.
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,823 | 0.8505 (6.94×) | 4,752 | 0.8562 (6.99×) | 425 | 0.4212 (3.44×) |
| 4 | Quadratic | 4,925 | 0.4681 (3.82×) | 4,859 | 0.4748 (3.88×) | 216 | 0.2843 (2.32×) |
| 4 | Two-piece | 4,957 | 0.3995 (3.26×) | 4,883 | 0.4028 (3.29×) | 160 | 0.2463 (2.01×) |
| 4 | Network | 4,964 | 0.4439 (3.62×) | 4,859 | 0.4476 (3.65×) | 177 | 0.2736 (2.23×) |
| 4 | Per-layout | 4,960 | 0.4512 (3.68×) | 4,861 | 0.4543 (3.71×) | 179 | 0.2802 (2.29×) |
| 32 | Uniform | 5,016 | 0.2213 (1.81×) | 4,894 | 0.2237 (1.83×) | 90 | 0.1755 (1.43×) |
| 32 | Quadratic | 5,021 | 0.1445 (1.18×) | 4,917 | 0.1470 (1.20×) | 62 | 0.1576 (1.29×) |
| 32 | Two-piece | 5,037 | 0.1406 (1.15×) | 4,906 | 0.1433 (1.17×) | 57 | 0.1490 (1.22×) |
| 32 | Network | 5,036 | 0.1417 (1.16×) | 4,907 | 0.1441 (1.18×) | 57 | 0.1498 (1.22×) |
| 32 | Per-layout | 5,038 | 0.1422 (1.16×) | 4,905 | 0.1442 (1.18×) | 57 | 0.1504 (1.23×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,538 | 0.8213 (6.70×) | 4,622 | 0.8053 (6.57×) | 840 | 0.4877 (3.98×) |
| 4 | Quadratic | 4,692 | 0.4599 (3.75×) | 4,744 | 0.4472 (3.65×) | 564 | 0.3034 (2.48×) |
| 4 | Two-piece | 4,751 | 0.3964 (3.24×) | 4,787 | 0.3823 (3.12×) | 462 | 0.2754 (2.25×) |
| 4 | Network | 4,730 | 0.4447 (3.63×) | 4,776 | 0.4336 (3.54×) | 494 | 0.3140 (2.56×) |
| 4 | Per-layout | 4,732 | 0.4431 (3.62×) | 4,776 | 0.4320 (3.53×) | 492 | 0.3131 (2.56×) |
| 32 | Uniform | 4,819 | 0.2227 (1.82×) | 4,843 | 0.2156 (1.76×) | 338 | 0.1691 (1.38×) |
| 32 | Quadratic | 4,845 | 0.1473 (1.20×) | 4,912 | 0.1446 (1.18×) | 243 | 0.1300 (1.06×) |
| 32 | Two-piece | 4,850 | 0.1435 (1.17×) | 4,911 | 0.1406 (1.15×) | 239 | 0.1286 (1.05×) |
| 32 | Network | 4,852 | 0.1448 (1.18×) | 4,907 | 0.1416 (1.16×) | 241 | 0.1304 (1.06×) |
| 32 | Per-layout | 4,852 | 0.1451 (1.18×) | 4,907 | 0.1421 (1.16×) | 241 | 0.1308 (1.07×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,415 | 0.7862 (6.42×) | 4,285 | 0.8071 (6.59×) | 1,300 | 0.5101 (4.16×) |
| 4 | Quadratic | 4,570 | 0.4438 (3.62×) | 4,418 | 0.4501 (3.67×) | 1,012 | 0.2901 (2.37×) |
| 4 | Two-piece | 4,593 | 0.3810 (3.11×) | 4,490 | 0.3864 (3.15×) | 917 | 0.2700 (2.20×) |
| 4 | Network | 4,576 | 0.4439 (3.62×) | 4,449 | 0.4523 (3.69×) | 975 | 0.3152 (2.57×) |
| 4 | Per-layout | 4,579 | 0.4403 (3.59×) | 4,447 | 0.4471 (3.65×) | 974 | 0.3122 (2.55×) |
| 32 | Uniform | 4,679 | 0.2170 (1.77×) | 4,611 | 0.2191 (1.79×) | 710 | 0.1637 (1.34×) |
| 32 | Quadratic | 4,745 | 0.1462 (1.19×) | 4,683 | 0.1475 (1.20×) | 572 | 0.1338 (1.09×) |
| 32 | Two-piece | 4,760 | 0.1427 (1.16×) | 4,681 | 0.1435 (1.17×) | 559 | 0.1330 (1.09×) |
| 32 | Network | 4,758 | 0.1455 (1.19×) | 4,679 | 0.1463 (1.19×) | 563 | 0.1367 (1.12×) |
| 32 | Per-layout | 4,760 | 0.1462 (1.19×) | 4,676 | 0.1471 (1.20×) | 564 | 0.1373 (1.12×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,197 | 0.8042 (6.56×) | 4,175 | 0.7936 (6.48×) | 1,628 | 0.5500 (4.49×) |
| 4 | Quadratic | 4,318 | 0.4500 (3.67×) | 4,312 | 0.4425 (3.61×) | 1,370 | 0.3331 (2.72×) |
| 4 | Two-piece | 4,360 | 0.3879 (3.17×) | 4,347 | 0.3808 (3.11×) | 1,293 | 0.3015 (2.46×) |
| 4 | Network | 4,328 | 0.4747 (3.88×) | 4,316 | 0.4712 (3.85×) | 1,356 | 0.3671 (3.00×) |
| 4 | Per-layout | 4,328 | 0.4731 (3.86×) | 4,321 | 0.4711 (3.85×) | 1,351 | 0.3670 (3.00×) |
| 32 | Uniform | 4,435 | 0.2219 (1.81×) | 4,370 | 0.2144 (1.75×) | 1,195 | 0.1872 (1.53×) |
| 32 | Quadratic | 4,511 | 0.1509 (1.23×) | 4,439 | 0.1466 (1.20×) | 1,050 | 0.1415 (1.16×) |
| 32 | Two-piece | 4,521 | 0.1474 (1.20×) | 4,441 | 0.1431 (1.17×) | 1,038 | 0.1393 (1.14×) |
| 32 | Network | 4,513 | 0.1521 (1.24×) | 4,450 | 0.1476 (1.21×) | 1,037 | 0.1442 (1.18×) |
| 32 | Per-layout | 4,507 | 0.1707 (1.39×) | 4,433 | 0.1657 (1.35×) | 1,060 | 0.1617 (1.32×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,845 | 0.7613 (6.21×) | 3,965 | 0.7615 (6.22×) | 2,190 | 0.5689 (4.64×) |
| 4 | Quadratic | 3,902 | 0.4226 (3.45×) | 3,996 | 0.4235 (3.46×) | 2,102 | 0.3445 (2.81×) |
| 4 | Two-piece | 3,938 | 0.3667 (2.99×) | 4,003 | 0.3650 (2.98×) | 2,059 | 0.3092 (2.52×) |
| 4 | Network | 3,907 | 0.4883 (3.99×) | 4,042 | 0.4882 (3.99×) | 2,051 | 0.3967 (3.24×) |
| 4 | Per-layout | 3,927 | 0.4196 (3.43×) | 3,994 | 0.4176 (3.41×) | 2,079 | 0.3476 (2.84×) |
| 32 | Uniform | 3,936 | 0.2090 (1.71×) | 3,967 | 0.2062 (1.68×) | 2,097 | 0.1913 (1.56×) |
| 32 | Quadratic | 3,973 | 0.1443 (1.18×) | 4,023 | 0.1434 (1.17×) | 2,004 | 0.1435 (1.17×) |
| 32 | Two-piece | 3,973 | 0.1408 (1.15×) | 4,039 | 0.1408 (1.15×) | 1,988 | 0.1421 (1.16×) |
| 32 | Network | 3,978 | 0.1478 (1.21×) | 4,037 | 0.1470 (1.20×) | 1,985 | 0.1486 (1.21×) |
| 32 | Per-layout | 3,966 | 0.1671 (1.36×) | 4,035 | 0.1648 (1.35×) | 1,999 | 0.1644 (1.34×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,432 | 0.9122 (7.45×) | 4,479 | 0.8828 (7.21×) | 1,089 | 0.4745 (3.87×) |
| 4 | Quadratic | 4,713 | 0.5316 (4.34×) | 4,684 | 0.5080 (4.15×) | 603 | 0.2898 (2.37×) |
| 4 | Two-piece | 4,791 | 0.4308 (3.52×) | 4,758 | 0.4117 (3.36×) | 451 | 0.2923 (2.39×) |
| 4 | Network | 4,804 | 0.4330 (3.53×) | 4,743 | 0.4110 (3.35×) | 453 | 0.2996 (2.45×) |
| 4 | Per-layout | 4,804 | 0.4320 (3.53×) | 4,743 | 0.4100 (3.35×) | 453 | 0.2991 (2.44×) |
| 32 | Uniform | 4,898 | 0.2718 (2.22×) | 4,882 | 0.2641 (2.16×) | 220 | 0.1356 (1.11×) |
| 32 | Quadratic | 4,966 | 0.1603 (1.31×) | 4,952 | 0.1561 (1.27×) | 82 | 0.1259 (1.03×) |
| 32 | Two-piece | 4,965 | 0.1505 (1.23×) | 4,961 | 0.1471 (1.20×) | 74 | 0.1291 (1.05×) |
| 32 | Network | 4,966 | 0.1482 (1.21×) | 4,962 | 0.1448 (1.18×) | 72 | 0.1286 (1.05×) |
| 32 | Per-layout | 4,966 | 0.1482 (1.21×) | 4,962 | 0.1447 (1.18×) | 72 | 0.1289 (1.05×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,337 | 0.8769 (7.16×) | 4,251 | 0.8837 (7.21×) | 1,412 | 0.5310 (4.33×) |
| 4 | Quadratic | 4,541 | 0.5052 (4.12×) | 4,523 | 0.5115 (4.18×) | 936 | 0.3434 (2.80×) |
| 4 | Two-piece | 4,634 | 0.4105 (3.35×) | 4,581 | 0.4128 (3.37×) | 785 | 0.3258 (2.66×) |
| 4 | Network | 4,645 | 0.4060 (3.31×) | 4,584 | 0.4071 (3.32×) | 771 | 0.3238 (2.64×) |
| 4 | Per-layout | 4,642 | 0.4069 (3.32×) | 4,583 | 0.4083 (3.33×) | 775 | 0.3235 (2.64×) |
| 32 | Uniform | 4,788 | 0.2627 (2.14×) | 4,737 | 0.2651 (2.16×) | 475 | 0.1775 (1.45×) |
| 32 | Quadratic | 4,911 | 0.1571 (1.28×) | 4,812 | 0.1567 (1.28×) | 277 | 0.1464 (1.19×) |
| 32 | Two-piece | 4,923 | 0.1487 (1.21×) | 4,814 | 0.1477 (1.21×) | 263 | 0.1435 (1.17×) |
| 32 | Network | 4,928 | 0.1462 (1.19×) | 4,816 | 0.1448 (1.18×) | 256 | 0.1404 (1.15×) |
| 32 | Per-layout | 4,928 | 0.1464 (1.20×) | 4,816 | 0.1450 (1.18×) | 256 | 0.1404 (1.15×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,137 | 0.8910 (7.27×) | 4,180 | 0.8887 (7.25×) | 1,683 | 0.5005 (4.09×) |
| 4 | Quadratic | 4,376 | 0.5143 (4.20×) | 4,391 | 0.5119 (4.18×) | 1,233 | 0.3152 (2.57×) |
| 4 | Two-piece | 4,445 | 0.4158 (3.39×) | 4,436 | 0.4119 (3.36×) | 1,119 | 0.2890 (2.36×) |
| 4 | Network | 4,456 | 0.4101 (3.35×) | 4,442 | 0.4062 (3.32×) | 1,102 | 0.2919 (2.38×) |
| 4 | Per-layout | 4,454 | 0.4103 (3.35×) | 4,439 | 0.4061 (3.32×) | 1,107 | 0.2914 (2.38×) |
| 32 | Uniform | 4,611 | 0.2641 (2.16×) | 4,589 | 0.2638 (2.15×) | 800 | 0.1815 (1.48×) |
| 32 | Quadratic | 4,705 | 0.1579 (1.29×) | 4,699 | 0.1585 (1.29×) | 596 | 0.1374 (1.12×) |
| 32 | Two-piece | 4,719 | 0.1490 (1.22×) | 4,706 | 0.1497 (1.22×) | 575 | 0.1307 (1.07×) |
| 32 | Network | 4,724 | 0.1463 (1.19×) | 4,714 | 0.1470 (1.20×) | 562 | 0.1302 (1.06×) |
| 32 | Per-layout | 4,724 | 0.1463 (1.19×) | 4,713 | 0.1469 (1.20×) | 563 | 0.1299 (1.06×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,987 | 0.8449 (6.90×) | 4,020 | 0.8644 (7.06×) | 1,993 | 0.5589 (4.56×) |
| 4 | Quadratic | 4,158 | 0.4920 (4.02×) | 4,198 | 0.4963 (4.05×) | 1,644 | 0.3597 (2.94×) |
| 4 | Two-piece | 4,206 | 0.3977 (3.25×) | 4,245 | 0.4000 (3.27×) | 1,549 | 0.3111 (2.54×) |
| 4 | Network | 4,218 | 0.3948 (3.22×) | 4,249 | 0.3963 (3.24×) | 1,533 | 0.3156 (2.58×) |
| 4 | Per-layout | 4,220 | 0.3939 (3.22×) | 4,248 | 0.3944 (3.22×) | 1,532 | 0.3134 (2.56×) |
| 32 | Uniform | 4,317 | 0.2548 (2.08×) | 4,369 | 0.2578 (2.10×) | 1,314 | 0.2087 (1.70×) |
| 32 | Quadratic | 4,430 | 0.1538 (1.26×) | 4,469 | 0.1542 (1.26×) | 1,101 | 0.1416 (1.16×) |
| 32 | Two-piece | 4,441 | 0.1448 (1.18×) | 4,475 | 0.1452 (1.19×) | 1,084 | 0.1336 (1.09×) |
| 32 | Network | 4,446 | 0.1425 (1.16×) | 4,483 | 0.1433 (1.17×) | 1,071 | 0.1320 (1.08×) |
| 32 | Per-layout | 4,445 | 0.1424 (1.16×) | 4,484 | 0.1435 (1.17×) | 1,071 | 0.1318 (1.08×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,800 | 0.8697 (7.10×) | 3,723 | 0.8522 (6.96×) | 2,477 | 0.6067 (4.95×) |
| 4 | Quadratic | 3,876 | 0.5024 (4.10×) | 3,804 | 0.4919 (4.02×) | 2,320 | 0.3856 (3.15×) |
| 4 | Two-piece | 3,888 | 0.4032 (3.29×) | 3,857 | 0.3981 (3.25×) | 2,255 | 0.3276 (2.67×) |
| 4 | Network | 3,898 | 0.4058 (3.31×) | 3,866 | 0.4009 (3.27×) | 2,236 | 0.3335 (2.72×) |
| 4 | Per-layout | 3,901 | 0.4302 (3.51×) | 3,859 | 0.4225 (3.45×) | 2,240 | 0.3506 (2.86×) |
| 32 | Uniform | 3,943 | 0.2593 (2.12×) | 3,905 | 0.2576 (2.10×) | 2,152 | 0.2226 (1.82×) |
| 32 | Quadratic | 4,028 | 0.1575 (1.29×) | 3,955 | 0.1541 (1.26×) | 2,017 | 0.1485 (1.21×) |
| 32 | Two-piece | 4,045 | 0.1494 (1.22×) | 3,969 | 0.1451 (1.18×) | 1,986 | 0.1397 (1.14×) |
| 32 | Network | 4,045 | 0.1468 (1.20×) | 3,976 | 0.1429 (1.17×) | 1,979 | 0.1381 (1.13×) |
| 32 | Per-layout | 4,048 | 0.1496 (1.22×) | 3,977 | 0.1454 (1.19×) | 1,975 | 0.1396 (1.14×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,542 | 1.1563 (9.44×) | 4,558 | 1.1864 (9.68×) | 900 | 0.6687 (5.46×) |
| 4 | Quadratic | 4,788 | 0.6310 (5.15×) | 4,804 | 0.6467 (5.28×) | 408 | 0.5638 (4.60×) |
| 4 | Two-piece | 4,781 | 0.4834 (3.95×) | 4,800 | 0.4946 (4.04×) | 419 | 0.4468 (3.65×) |
| 4 | Network | 4,817 | 0.4737 (3.87×) | 4,843 | 0.4846 (3.96×) | 340 | 0.5011 (4.09×) |
| 4 | Per-layout | 4,817 | 0.4747 (3.87×) | 4,843 | 0.4856 (3.96×) | 340 | 0.5046 (4.12×) |
| 32 | Uniform | 4,928 | 0.2886 (2.36×) | 4,955 | 0.2970 (2.42×) | 117 | 0.3951 (3.23×) |
| 32 | Quadratic | 4,941 | 0.1581 (1.29×) | 4,971 | 0.1631 (1.33×) | 88 | 0.1899 (1.55×) |
| 32 | Two-piece | 4,940 | 0.1500 (1.22×) | 4,970 | 0.1545 (1.26×) | 90 | 0.1624 (1.33×) |
| 32 | Network | 4,944 | 0.1476 (1.20×) | 4,976 | 0.1524 (1.24×) | 80 | 0.1417 (1.16×) |
| 32 | Per-layout | 4,943 | 0.1481 (1.21×) | 4,975 | 0.1533 (1.25×) | 82 | 0.1657 (1.35×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,506 | 1.1827 (9.65×) | 4,352 | 1.1970 (9.77×) | 1,142 | 0.7510 (6.13×) |
| 4 | Quadratic | 4,739 | 0.6396 (5.22×) | 4,578 | 0.6563 (5.36×) | 683 | 0.5881 (4.80×) |
| 4 | Two-piece | 4,717 | 0.4905 (4.00×) | 4,530 | 0.4939 (4.03×) | 753 | 0.4197 (3.43×) |
| 4 | Network | 4,778 | 0.5018 (4.10×) | 4,596 | 0.5091 (4.16×) | 626 | 0.5038 (4.11×) |
| 4 | Per-layout | 4,780 | 0.5110 (4.17×) | 4,600 | 0.5195 (4.24×) | 620 | 0.5141 (4.20×) |
| 32 | Uniform | 4,938 | 0.2960 (2.42×) | 4,737 | 0.2969 (2.42×) | 325 | 0.3819 (3.12×) |
| 32 | Quadratic | 4,954 | 0.1626 (1.33×) | 4,763 | 0.1646 (1.34×) | 283 | 0.1845 (1.51×) |
| 32 | Two-piece | 4,947 | 0.1535 (1.25×) | 4,757 | 0.1554 (1.27×) | 296 | 0.1567 (1.28×) |
| 32 | Network | 4,962 | 0.1541 (1.26×) | 4,767 | 0.1553 (1.27×) | 271 | 0.1544 (1.26×) |
| 32 | Per-layout | 4,961 | 0.1546 (1.26×) | 4,768 | 0.1565 (1.28×) | 271 | 0.1582 (1.29×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,226 | 1.1362 (9.27×) | 4,388 | 1.1870 (9.69×) | 1,386 | 0.8239 (6.73×) |
| 4 | Quadratic | 4,419 | 0.6200 (5.06×) | 4,564 | 0.6470 (5.28×) | 1,017 | 0.6269 (5.12×) |
| 4 | Two-piece | 4,380 | 0.4706 (3.84×) | 4,513 | 0.4864 (3.97×) | 1,107 | 0.4364 (3.56×) |
| 4 | Network | 4,435 | 0.4971 (4.06×) | 4,579 | 0.5176 (4.22×) | 986 | 0.5450 (4.45×) |
| 4 | Per-layout | 4,434 | 0.5034 (4.11×) | 4,581 | 0.5249 (4.29×) | 985 | 0.5558 (4.54×) |
| 32 | Uniform | 4,583 | 0.2844 (2.32×) | 4,767 | 0.3000 (2.45×) | 650 | 0.3991 (3.26×) |
| 32 | Quadratic | 4,610 | 0.1565 (1.28×) | 4,781 | 0.1620 (1.32×) | 609 | 0.1873 (1.53×) |
| 32 | Two-piece | 4,606 | 0.1479 (1.21×) | 4,780 | 0.1538 (1.26×) | 614 | 0.1545 (1.26×) |
| 32 | Network | 4,615 | 0.1489 (1.22×) | 4,785 | 0.1540 (1.26×) | 600 | 0.1716 (1.40×) |
| 32 | Per-layout | 4,615 | 0.1500 (1.22×) | 4,785 | 0.1551 (1.27×) | 600 | 0.1755 (1.43×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,136 | 1.1714 (9.56×) | 4,149 | 1.1692 (9.54×) | 1,715 | 0.8800 (7.18×) |
| 4 | Quadratic | 4,283 | 0.6406 (5.23×) | 4,292 | 0.6438 (5.26×) | 1,425 | 0.6176 (5.04×) |
| 4 | Two-piece | 4,248 | 0.4844 (3.95×) | 4,245 | 0.4833 (3.94×) | 1,507 | 0.4336 (3.54×) |
| 4 | Network | 4,303 | 0.5246 (4.28×) | 4,316 | 0.5284 (4.31×) | 1,381 | 0.5274 (4.31×) |
| 4 | Per-layout | 4,307 | 0.5373 (4.39×) | 4,316 | 0.5406 (4.41×) | 1,377 | 0.5422 (4.43×) |
| 32 | Uniform | 4,450 | 0.2983 (2.43×) | 4,460 | 0.3033 (2.48×) | 1,090 | 0.3746 (3.06×) |
| 32 | Quadratic | 4,483 | 0.1628 (1.33×) | 4,479 | 0.1639 (1.34×) | 1,038 | 0.1768 (1.44×) |
| 32 | Two-piece | 4,476 | 0.1529 (1.25×) | 4,474 | 0.1538 (1.26×) | 1,050 | 0.1547 (1.26×) |
| 32 | Network | 4,486 | 0.1545 (1.26×) | 4,484 | 0.1559 (1.27×) | 1,030 | 0.1653 (1.35×) |
| 32 | Per-layout | 4,487 | 0.1579 (1.29×) | 4,485 | 0.1595 (1.30×) | 1,028 | 0.1712 (1.40×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,766 | 1.1215 (9.16×) | 3,841 | 1.1740 (9.58×) | 2,393 | 0.9468 (7.73×) |
| 4 | Quadratic | 3,855 | 0.6215 (5.07×) | 3,926 | 0.6506 (5.31×) | 2,219 | 0.6074 (4.96×) |
| 4 | Two-piece | 3,835 | 0.4649 (3.79×) | 3,910 | 0.4863 (3.97×) | 2,255 | 0.4273 (3.49×) |
| 4 | Network | 3,867 | 0.5152 (4.21×) | 3,947 | 0.5403 (4.41×) | 2,186 | 0.5156 (4.21×) |
| 4 | Per-layout | 3,867 | 0.5164 (4.22×) | 3,947 | 0.5420 (4.42×) | 2,186 | 0.5169 (4.22×) |
| 32 | Uniform | 3,924 | 0.2895 (2.36×) | 4,031 | 0.3121 (2.55×) | 2,045 | 0.3490 (2.85×) |
| 32 | Quadratic | 3,939 | 0.1553 (1.27×) | 4,047 | 0.1669 (1.36×) | 2,014 | 0.1744 (1.42×) |
| 32 | Two-piece | 3,937 | 0.1457 (1.19×) | 4,043 | 0.1562 (1.28×) | 2,020 | 0.1555 (1.27×) |
| 32 | Network | 3,943 | 0.1475 (1.20×) | 4,054 | 0.1589 (1.30×) | 2,003 | 0.1627 (1.33×) |
| 32 | Per-layout | 3,944 | 0.1566 (1.28×) | 4,054 | 0.1687 (1.38×) | 2,002 | 0.1756 (1.43×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,796 | 1.4033 (11.46×) | 4,729 | 1.3890 (11.34×) | 475 | 0.9499 (7.75×) |
| 4 | Quadratic | 4,925 | 0.7199 (5.88×) | 4,836 | 0.7056 (5.76×) | 239 | 0.9181 (7.49×) |
| 4 | Two-piece | 4,873 | 0.5535 (4.52×) | 4,794 | 0.5485 (4.48×) | 333 | 0.5016 (4.09×) |
| 4 | Network | 4,936 | 0.6303 (5.15×) | 4,849 | 0.6206 (5.07×) | 215 | 0.8874 (7.24×) |
| 4 | Per-layout | 4,936 | 0.6560 (5.36×) | 4,850 | 0.6465 (5.28×) | 214 | 0.9468 (7.73×) |
| 32 | Uniform | 5,004 | 0.2842 (2.32×) | 4,929 | 0.2830 (2.31×) | 67 | 0.5606 (4.58×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,711 | 1.3847 (11.30×) | 4,584 | 1.3732 (11.21×) | 705 | 1.2264 (10.01×) |
| 4 | Quadratic | 4,805 | 0.7067 (5.77×) | 4,673 | 0.6984 (5.70×) | 522 | 0.9087 (7.42×) |
| 4 | Two-piece | 4,744 | 0.5429 (4.43×) | 4,616 | 0.5360 (4.38×) | 640 | 0.5169 (4.22×) |
| 4 | Network | 4,821 | 0.6870 (5.61×) | 4,688 | 0.6787 (5.54×) | 491 | 0.9377 (7.65×) |
| 4 | Per-layout | 4,823 | 0.7042 (5.75×) | 4,687 | 0.6941 (5.67×) | 490 | 0.9662 (7.89×) |
| 32 | Uniform | 4,950 | 0.2883 (2.35×) | 4,796 | 0.2836 (2.32×) | 254 | 0.4937 (4.03×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,512 | 1.3926 (11.37×) | 4,549 | 1.3765 (11.24×) | 939 | 1.2769 (10.42×) |
| 4 | Quadratic | 4,573 | 0.7034 (5.74×) | 4,631 | 0.7049 (5.75×) | 796 | 0.8399 (6.86×) |
| 4 | Two-piece | 4,525 | 0.5420 (4.42×) | 4,568 | 0.5383 (4.39×) | 907 | 0.4981 (4.07×) |
| 4 | Network | 4,591 | 0.7228 (5.90×) | 4,640 | 0.7199 (5.88×) | 769 | 0.9089 (7.42×) |
| 4 | Per-layout | 4,590 | 0.7125 (5.82×) | 4,642 | 0.7120 (5.81×) | 768 | 0.8936 (7.29×) |
| 32 | Uniform | 4,723 | 0.2876 (2.35×) | 4,761 | 0.2845 (2.32×) | 516 | 0.3991 (3.26×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,281 | 1.3864 (11.32×) | 4,302 | 1.4151 (11.55×) | 1,417 | 1.4512 (11.85×) |
| 4 | Quadratic | 4,340 | 0.7086 (5.78×) | 4,350 | 0.7212 (5.89×) | 1,310 | 0.8452 (6.90×) |
| 4 | Two-piece | 4,272 | 0.5360 (4.38×) | 4,296 | 0.5480 (4.47×) | 1,432 | 0.5545 (4.53×) |
| 4 | Network | 4,352 | 0.7469 (6.10×) | 4,361 | 0.7608 (6.21×) | 1,287 | 0.9228 (7.53×) |
| 4 | Per-layout | 4,352 | 0.7419 (6.06×) | 4,360 | 0.7553 (6.17×) | 1,288 | 0.9167 (7.48×) |
| 32 | Uniform | 4,458 | 0.2862 (2.34×) | 4,480 | 0.2945 (2.40×) | 1,062 | 0.3817 (3.12×) |
| 32 | Quadratic | 4,461 | 0.1593 (1.30×) | 4,479 | 0.1628 (1.33×) | 1,060 | 0.1821 (1.49×) |
| 32 | Two-piece | 4,458 | 0.1537 (1.25×) | 4,473 | 0.1563 (1.28×) | 1,069 | 0.1637 (1.34×) |
| 32 | Network | 4,465 | 0.1806 (1.47×) | 4,482 | 0.1838 (1.50×) | 1,053 | 0.2110 (1.72×) |
| 32 | Per-layout | 4,466 | 0.1976 (1.61×) | 4,482 | 0.2006 (1.64×) | 1,052 | 0.2371 (1.94×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,826 | 1.4127 (11.53×) | 3,909 | 1.4572 (11.90×) | 2,265 | 1.3902 (11.35×) |
| 4 | Quadratic | 3,846 | 0.7229 (5.90×) | 3,948 | 0.7540 (6.16×) | 2,206 | 0.7888 (6.44×) |
| 4 | Two-piece | 3,812 | 0.5418 (4.42×) | 3,917 | 0.5666 (4.62×) | 2,271 | 0.5320 (4.34×) |
| 4 | Network | 3,859 | 0.7810 (6.38×) | 3,954 | 0.8110 (6.62×) | 2,187 | 0.8668 (7.08×) |
| 4 | Per-layout | 3,857 | 0.7740 (6.32×) | 3,955 | 0.8054 (6.57×) | 2,188 | 0.8613 (7.03×) |
| 32 | Uniform | 3,939 | 0.2993 (2.44×) | 4,043 | 0.3107 (2.54×) | 2,018 | 0.3432 (2.80×) |
| 32 | Quadratic | 3,942 | 0.1635 (1.33×) | 4,044 | 0.1694 (1.38×) | 2,014 | 0.1684 (1.37×) |
| 32 | Two-piece | 3,939 | 0.1571 (1.28×) | 4,038 | 0.1624 (1.33×) | 2,023 | 0.1580 (1.29×) |
| 32 | Network | 3,943 | 0.1837 (1.50×) | 4,045 | 0.1901 (1.55×) | 2,012 | 0.1939 (1.58×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,894 | 1.4431 (11.78×) | 4,867 | 1.4317 (11.69×) | 239 | 1.5895 (12.98×) |
| 4 | Quadratic | 4,932 | 0.7190 (5.87×) | 4,909 | 0.7189 (5.87×) | 159 | 1.1114 (9.07×) |
| 4 | Two-piece | 4,888 | 0.5756 (4.70×) | 4,857 | 0.5678 (4.63×) | 255 | 0.6319 (5.16×) |
| 4 | Network | 4,938 | 0.8087 (6.60×) | 4,915 | 0.8081 (6.60×) | 147 | 1.4895 (12.16×) |
| 4 | Per-layout | 4,939 | 0.7298 (5.96×) | 4,913 | 0.7272 (5.94×) | 148 | 1.2585 (10.27×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,831 | 1.4809 (12.09×) | 4,755 | 1.4627 (11.94×) | 414 | 1.8975 (15.49×) |
| 4 | Quadratic | 4,856 | 0.7353 (6.00×) | 4,775 | 0.7208 (5.88×) | 369 | 1.0112 (8.25×) |
| 4 | Two-piece | 4,805 | 0.5845 (4.77×) | 4,736 | 0.5784 (4.72×) | 459 | 0.6315 (5.16×) |
| 4 | Network | 4,863 | 0.9280 (7.58×) | 4,786 | 0.9157 (7.47×) | 351 | 1.4159 (11.56×) |
| 4 | Per-layout | 4,863 | 0.8608 (7.03×) | 4,785 | 0.8486 (6.93×) | 352 | 1.3056 (10.66×) |
| 32 | Uniform | 4,927 | 0.2761 (2.25×) | 4,847 | 0.2724 (2.22×) | 226 | 0.3552 (2.90×) |
| 32 | Quadratic | 4,926 | 0.1591 (1.30×) | 4,847 | 0.1576 (1.29×) | 227 | 0.1732 (1.41×) |
| 32 | Two-piece | 4,923 | 0.1544 (1.26×) | 4,842 | 0.1524 (1.24×) | 235 | 0.1653 (1.35×) |
| 32 | Network | 4,928 | 0.2294 (1.87×) | 4,848 | 0.2267 (1.85×) | 224 | 0.2788 (2.28×) |
| 32 | Per-layout | 4,928 | 0.2187 (1.78×) | 4,848 | 0.2159 (1.76×) | 224 | 0.2534 (2.07×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,707 | 1.4820 (12.10×) | 4,555 | 1.5218 (12.42×) | 738 | 2.0153 (16.45×) |
| 4 | Quadratic | 4,713 | 0.7281 (5.94×) | 4,567 | 0.7510 (6.13×) | 720 | 1.0305 (8.41×) |
| 4 | Two-piece | 4,664 | 0.5743 (4.69×) | 4,511 | 0.5906 (4.82×) | 825 | 0.6612 (5.40×) |
| 4 | Network | 4,727 | 0.9763 (7.97×) | 4,579 | 1.0042 (8.20×) | 694 | 1.4843 (12.12×) |
| 4 | Per-layout | 4,730 | 0.9175 (7.49×) | 4,578 | 0.9401 (7.67×) | 692 | 1.3729 (11.21×) |
| 32 | Uniform | 4,809 | 0.2757 (2.25×) | 4,657 | 0.2835 (2.31×) | 534 | 0.3719 (3.04×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,412 | 1.5213 (12.42×) | 4,370 | 1.5334 (12.52×) | 1,218 | 1.8707 (15.27×) |
| 4 | Quadratic | 4,422 | 0.7517 (6.14×) | 4,375 | 0.7556 (6.17×) | 1,203 | 0.9523 (7.77×) |
| 4 | Two-piece | 4,380 | 0.5948 (4.86×) | 4,341 | 0.5943 (4.85×) | 1,279 | 0.6159 (5.03×) |
| 4 | Network | 4,432 | 1.0352 (8.45×) | 4,391 | 1.0454 (8.53×) | 1,177 | 1.3660 (11.15×) |
| 4 | Per-layout | 4,433 | 0.9955 (8.13×) | 4,391 | 1.0045 (8.20×) | 1,176 | 1.3083 (10.68×) |
| 32 | Uniform | 4,509 | 0.2826 (2.31×) | 4,473 | 0.2887 (2.36×) | 1,018 | 0.3338 (2.72×) |
| 32 | Quadratic | 4,507 | 0.1610 (1.31×) | 4,471 | 0.1640 (1.34×) | 1,022 | 0.1705 (1.39×) |
| 32 | Two-piece | 4,506 | 0.1571 (1.28×) | 4,463 | 0.1584 (1.29×) | 1,031 | 0.1632 (1.33×) |
| 32 | Network | 4,511 | 0.2303 (1.88×) | 4,473 | 0.2331 (1.90×) | 1,016 | 0.2631 (2.15×) |
| 32 | Per-layout | 4,511 | 0.2185 (1.78×) | 4,474 | 0.2224 (1.82×) | 1,015 | 0.2392 (1.95×) |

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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,868 | 1.5281 (12.47×) | 3,947 | 1.5965 (13.03×) | 2,185 | 1.7378 (14.19×) |
| 4 | Quadratic | 3,878 | 0.7544 (6.16×) | 3,948 | 0.7889 (6.44×) | 2,174 | 0.8636 (7.05×) |
| 4 | Two-piece | 3,849 | 0.5883 (4.80×) | 3,913 | 0.6115 (4.99×) | 2,238 | 0.6139 (5.01×) |
| 4 | Network | 3,888 | 1.0660 (8.70×) | 3,958 | 1.1111 (9.07×) | 2,154 | 1.2505 (10.21×) |
| 4 | Per-layout | 3,891 | 0.9782 (7.99×) | 3,960 | 1.0197 (8.32×) | 2,149 | 1.1306 (9.23×) |
| 32 | Uniform | 3,934 | 0.2811 (2.29×) | 4,007 | 0.2923 (2.39×) | 2,059 | 0.3128 (2.55×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,926 | 1.5103 (12.33×) | 4,923 | 1.4924 (12.18×) | 151 | 2.7606 (22.54×) |
| 4 | Quadratic | 4,939 | 0.7574 (6.18×) | 4,931 | 0.7353 (6.00×) | 130 | 1.2365 (10.09×) |
| 4 | Two-piece | 4,903 | 0.6119 (4.99×) | 4,909 | 0.6084 (4.97×) | 188 | 0.7274 (5.94×) |
| 4 | Network | 4,944 | 1.0831 (8.84×) | 4,935 | 1.0552 (8.61×) | 121 | 2.2564 (18.42×) |
| 4 | Per-layout | 4,945 | 1.0122 (8.26×) | 4,934 | 0.9824 (8.02×) | 121 | 2.0622 (16.83×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,906 | 1.4552 (11.88×) | 4,792 | 1.4517 (11.85×) | 302 | 2.7500 (22.45×) |
| 4 | Quadratic | 4,910 | 0.7231 (5.90×) | 4,787 | 0.7182 (5.86×) | 303 | 1.2983 (10.60×) |
| 4 | Two-piece | 4,875 | 0.5909 (4.82×) | 4,752 | 0.5826 (4.76×) | 373 | 0.8135 (6.64×) |
| 4 | Network | 4,916 | 1.1504 (9.39×) | 4,804 | 1.1509 (9.40×) | 280 | 2.2573 (18.43×) |
| 4 | Per-layout | 4,918 | 1.0745 (8.77×) | 4,804 | 1.0737 (8.77×) | 278 | 2.0743 (16.93×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,654 | 1.4896 (12.16×) | 4,694 | 1.5257 (12.45×) | 652 | 2.3375 (19.08×) |
| 4 | Quadratic | 4,651 | 0.7413 (6.05×) | 4,691 | 0.7492 (6.12×) | 658 | 1.0291 (8.40×) |
| 4 | Two-piece | 4,615 | 0.6002 (4.90×) | 4,649 | 0.6070 (4.95×) | 736 | 0.7396 (6.04×) |
| 4 | Network | 4,658 | 1.2283 (10.03×) | 4,695 | 1.2491 (10.20×) | 647 | 1.9929 (16.27×) |
| 4 | Per-layout | 4,660 | 1.0939 (8.93×) | 4,695 | 1.1064 (9.03×) | 645 | 1.7365 (14.18×) |
| 32 | Uniform | 4,708 | 0.2730 (2.23×) | 4,747 | 0.2772 (2.26×) | 545 | 0.3297 (2.69×) |
| 32 | Quadratic | 4,706 | 0.1584 (1.29×) | 4,747 | 0.1615 (1.32×) | 547 | 0.1670 (1.36×) |
| 32 | Two-piece | 4,703 | 0.1539 (1.26×) | 4,744 | 0.1570 (1.28×) | 553 | 0.1622 (1.32×) |
| 32 | Network | 4,708 | 0.2848 (2.33×) | 4,749 | 0.2914 (2.38×) | 543 | 0.3566 (2.91×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 4,470 | 1.5412 (12.58×) | 4,422 | 1.5413 (12.58×) | 1,108 | 2.1623 (17.65×) |
| 4 | Quadratic | 4,468 | 0.7612 (6.21×) | 4,413 | 0.7622 (6.22×) | 1,119 | 0.9756 (7.96×) |
| 4 | Two-piece | 4,439 | 0.6185 (5.05×) | 4,367 | 0.6056 (4.94×) | 1,194 | 0.7441 (6.07×) |
| 4 | Network | 4,474 | 1.3001 (10.61×) | 4,429 | 1.3050 (10.65×) | 1,097 | 1.8188 (14.85×) |
| 4 | Per-layout | 4,474 | 1.2494 (10.20×) | 4,429 | 1.2547 (10.24×) | 1,097 | 1.7440 (14.24×) |
| 32 | Uniform | 4,518 | 0.2759 (2.25×) | 4,469 | 0.2778 (2.27×) | 1,013 | 0.3060 (2.50×) |
| 32 | Quadratic | 4,517 | 0.1600 (1.31×) | 4,467 | 0.1604 (1.31×) | 1,016 | 0.1677 (1.37×) |
| 32 | Two-piece | 4,515 | 0.1559 (1.27×) | 4,461 | 0.1553 (1.27×) | 1,024 | 0.1657 (1.35×) |
| 32 | Network | 4,518 | 0.2816 (2.30×) | 4,469 | 0.2840 (2.32×) | 1,013 | 0.3269 (2.67×) |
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

| Steps | Schedule | Left n | Left variance | Right n | Right variance | Rare n | Rare variance |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | Uniform | 3,930 | 1.5458 (12.62×) | 4,028 | 1.5806 (12.90×) | 2,042 | 1.9986 (16.32×) |
| 4 | Quadratic | 3,929 | 0.7591 (6.20×) | 4,027 | 0.7780 (6.35×) | 2,044 | 0.9219 (7.53×) |
| 4 | Two-piece | 3,910 | 0.6118 (4.99×) | 4,003 | 0.6202 (5.06×) | 2,087 | 0.7005 (5.72×) |
| 4 | Network | 3,932 | 1.3227 (10.80×) | 4,029 | 1.3528 (11.04×) | 2,039 | 1.7297 (14.12×) |
| 4 | Per-layout | 3,934 | 1.2537 (10.23×) | 4,031 | 1.2834 (10.48×) | 2,035 | 1.6254 (13.27×) |
| 32 | Uniform | 3,970 | 0.2764 (2.26×) | 4,061 | 0.2771 (2.26×) | 1,969 | 0.3036 (2.48×) |
| 32 | Quadratic | 3,968 | 0.1591 (1.30×) | 4,058 | 0.1587 (1.30×) | 1,974 | 0.1722 (1.41×) |
| 32 | Two-piece | 3,964 | 0.1542 (1.26×) | 4,055 | 0.1544 (1.26×) | 1,981 | 0.1687 (1.38×) |
| 32 | Network | 3,970 | 0.2755 (2.25×) | 4,063 | 0.2788 (2.28×) | 1,967 | 0.3044 (2.49×) |
| 32 | Per-layout | 3,948 | 0.3673 (3.00×) | 4,040 | 0.3706 (3.03×) | 2,012 | 0.4587 (3.74×) |

[Back to layout table](#layouts) · [Sample arrays](../results/posterior_blobs/samples/s5.0_w0.2.npz)

## Reproduction

From the repository root, with NumPy, SciPy, PyTorch and Matplotlib installed, run

    PYTHONPATH=src python3 -m experiments.posterior_blobs_experiment

Add `--reuse-samples` to redraw the plots and recompute the tables from the saved coordinates and labels.

The [experiment script](../src/experiments/posterior_blobs_experiment.py) uses seed 940 with separate streams for noisy inputs and posterior draws per layout.
Each [NPZ archive](../results/posterior_blobs/samples/) contains the mixture parameters, `terminal` inputs, `label_uniforms`, and ten outputs.
For example, `two_piece_32` is the array of 10,000 denoised coordinate pairs, `two_piece_32_grid` gives its noise variances and `two_piece_32_labels` gives its sampled labels (0 left, 1 right, 2 rare).
The script's `posterior(points, means, weights)` function returns the three probabilities for each point in that order.
