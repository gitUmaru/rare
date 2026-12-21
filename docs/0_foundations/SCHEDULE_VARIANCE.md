# How much does EM variance change across layouts?

We sampled **100 four-step schedules**. Each schedule stayed fixed across all 30 combinations of separation and initial rare weight. Each fit used 10,000 denoised points with the three means fixed at their ground-truth locations.

[All schedules](#all-schedules) · [Layout heatmaps](#layout-heatmaps) · [Summary CSV](../../results/schedule_variance/summary.csv) · [All 3,000 fits](../../results/schedule_variance/fits.csv) · [Method](#method)

## Results

The rare blob's EM variance varied more across layouts than either common blob's variance for **100 of 100 schedules**. **[S068](#s068)** had the smallest average of the three across-layout variances (0.009275).

| Blob | Lowest | Schedule | Median | Highest | Schedule |
|:---|---:|:---|---:|---:|:---|
| Left | 0.000561 | [S021](#s021) | 0.004445 | 0.143087 | [S040](#s040) |
| Right | 0.000652 | [S056](#s056) | 0.004381 | 0.136575 | [S040](#s040) |
| Rare | 0.025896 | [S068](#s068) | 0.560130 | 4.419677 | [S064](#s064) |

For [S068](#s068), the rare blob's fitted variance ranged from 0.483 to 1.211. The maximum occurred at separation 1.0 and initial rare weight 0.005.

For [S064](#s064), the rare blob's fitted variance ranged from 0.477 to 10.646. The maximum occurred at separation 5.0 and initial rare weight 0.005.

Low variation means consistent spread across layouts. For example, the mean rare variance for S068 was 0.7154, compared with the clean target of 0.1225.

## Method

- For each schedule, draw three independent noise standard deviations uniformly on $(0,4)$ with NumPy seed 940. Sort them in descending order between 4 and 0. Square these five levels to obtain the variance grid from 16 to 0.
- Cross the six separations 0.4, 1, 2, 3, 4, 5 with the five initial rare weights 0.005, 0.02, 0.05, 0.1, 0.2. Reuse the [posterior experiment's noisy starts](../../results/posterior_blobs/samples/) for every schedule within each layout.
- Run four [explicit Euler steps](../../src/starter/starter.py) with the exact score. Fit [EM](../../src/models/blob_em.py) separately to each output, keeping means fixed at $(-s,0)$, $(s,0)$ and $(0,s)$. Initialize weights at $((1-w)/2,(1-w)/2,w)$ and per-axis variances at 0.1225. Update only the weights and one variance per blob. Use the EM estimates directly, before sampling labels.

For schedule $g$ and blob $b$, let $v_{g,b,i}$ denote its fitted variance in layout $i$. The main table reports the **sample variance of those 30 fitted variances**, giving each layout equal weight.

$$
V_{g,b}=\frac{1}{29}\sum_{i=1}^{30}(v_{g,b,i}-\bar v_{g,b})^2,
\qquad \bar v_{g,b}=\frac{1}{30}\sum_{i=1}^{30} v_{g,b,i}.
$$

The heatmap cells have squared coordinate units. The table entries have fourth-power units. Each layout uses one batch, so the measured variation includes finite-sample noise as well as layout effects. Small fitted weights can leave few effective observations for estimating the rare variance.

The summary CSV includes the full grids, per-blob means, sample variances and population variances (denominator 30). It also gives the pooled sample variance across all 90 estimates, which includes differences between blobs. The fits CSV records the initial rare weight in `rare_weight` and the fitted weight in `rare_em_weight`.

## All schedules

The schedules are ordered by the average of the left, right and rare columns, from least to most variable. Select a schedule to see the 30 fitted variances for each blob. The three interior noise levels are shown in descending order, with endpoints 4 and 0 omitted.

| ID | σ₁ | σ₂ | σ₃ | Left | Right | Rare | Average |
|:---|---:|---:|---:|---:|---:|---:|---:|
| [S068](#s068) | 1.7425 | 1.3996 | 0.6156 | 0.001042 | 0.000887 | 0.025896 | 0.009275 |
| [S008](#s008) | 2.7921 | 1.1800 | 0.6858 | 0.001363 | 0.001294 | 0.037019 | 0.013225 |
| [S083](#s083) | 1.4533 | 1.2179 | 0.2626 | 0.002596 | 0.002068 | 0.039054 | 0.014573 |
| [S074](#s074) | 1.7283 | 0.7422 | 0.1346 | 0.002094 | 0.001848 | 0.046873 | 0.016939 |
| [S087](#s087) | 1.3634 | 1.2208 | 0.3049 | 0.003295 | 0.002731 | 0.048172 | 0.018066 |
| [S010](#s010) | 1.5644 | 1.5618 | 0.7221 | 0.002381 | 0.002068 | 0.060125 | 0.021525 |
| [S082](#s082) | 1.2900 | 1.1112 | 0.2104 | 0.003767 | 0.002998 | 0.059133 | 0.021966 |
| [S056](#s056) | 1.9056 | 1.5837 | 0.8605 | 0.000686 | 0.000652 | 0.066740 | 0.022693 |
| [S066](#s066) | 2.7446 | 0.8652 | 0.6730 | 0.002883 | 0.002619 | 0.068787 | 0.024763 |
| [S052](#s052) | 1.3334 | 0.7020 | 0.0013 | 0.003325 | 0.002757 | 0.070856 | 0.025646 |
| [S025](#s025) | 1.7093 | 1.4123 | 0.4678 | 0.001475 | 0.001284 | 0.075839 | 0.026200 |
| [S076](#s076) | 2.4505 | 1.3151 | 0.6259 | 0.000920 | 0.000938 | 0.081219 | 0.027692 |
| [S054](#s054) | 3.7330 | 1.0669 | 0.3993 | 0.004874 | 0.004357 | 0.075731 | 0.028321 |
| [S051](#s051) | 2.8559 | 0.9572 | 0.4267 | 0.002656 | 0.002527 | 0.083822 | 0.029668 |
| [S069](#s069) | 1.1852 | 0.6316 | 0.5634 | 0.004539 | 0.003898 | 0.080663 | 0.029700 |
| [S048](#s048) | 2.2697 | 1.3691 | 0.9136 | 0.000645 | 0.000702 | 0.088260 | 0.029869 |
| [S027](#s027) | 3.3150 | 0.8377 | 0.3177 | 0.005404 | 0.004977 | 0.090376 | 0.033586 |
| [S012](#s012) | 3.6624 | 1.1952 | 1.0832 | 0.004250 | 0.003749 | 0.094723 | 0.034241 |
| [S032](#s032) | 2.5342 | 1.0863 | 0.9672 | 0.001748 | 0.001757 | 0.100292 | 0.034599 |
| [S079](#s079) | 0.9974 | 0.4011 | 0.2555 | 0.007302 | 0.006463 | 0.096498 | 0.036754 |
| [S067](#s067) | 1.0131 | 0.3530 | 0.2598 | 0.007516 | 0.006618 | 0.097754 | 0.037296 |
| [S057](#s057) | 2.3029 | 1.5899 | 0.4594 | 0.001421 | 0.001471 | 0.120954 | 0.041282 |
| [S002](#s002) | 3.7479 | 1.8333 | 0.6696 | 0.002232 | 0.002246 | 0.127114 | 0.043864 |
| [S086](#s086) | 2.0757 | 1.5022 | 0.2539 | 0.001766 | 0.001797 | 0.148066 | 0.050543 |
| [S016](#s016) | 3.0170 | 0.5769 | 0.3887 | 0.007573 | 0.006977 | 0.138770 | 0.051107 |
| [S095](#s095) | 3.8516 | 1.9456 | 0.6866 | 0.002446 | 0.002452 | 0.154185 | 0.053027 |
| [S021](#s021) | 2.1666 | 1.5346 | 0.9488 | 0.000561 | 0.000675 | 0.176748 | 0.059328 |
| [S003](#s003) | 3.2907 | 1.3781 | 0.2488 | 0.003513 | 0.003521 | 0.193378 | 0.066804 |
| [S060](#s060) | 2.8424 | 1.5768 | 0.3763 | 0.002324 | 0.002495 | 0.197388 | 0.067402 |
| [S019](#s019) | 3.3468 | 1.5862 | 0.3237 | 0.003364 | 0.003431 | 0.199139 | 0.068645 |
| [S072](#s072) | 3.4713 | 1.7359 | 0.3604 | 0.003613 | 0.003682 | 0.201507 | 0.069601 |
| [S085](#s085) | 3.9722 | 0.7577 | 0.1913 | 0.012909 | 0.011151 | 0.190276 | 0.071445 |
| [S029](#s029) | 1.9545 | 1.3390 | 0.2061 | 0.001433 | 0.001450 | 0.267074 | 0.089985 |
| [S007](#s007) | 2.0978 | 1.7611 | 0.9682 | 0.000730 | 0.000881 | 0.276359 | 0.092657 |
| [S017](#s017) | 3.5697 | 2.1003 | 0.6806 | 0.002592 | 0.002794 | 0.287813 | 0.097733 |
| [S023](#s023) | 3.9002 | 2.3973 | 0.4555 | 0.005876 | 0.005700 | 0.284502 | 0.098693 |
| [S044](#s044) | 3.4154 | 2.0274 | 0.4520 | 0.003695 | 0.003930 | 0.293039 | 0.100221 |
| [S071](#s071) | 2.5994 | 2.3653 | 0.4932 | 0.004351 | 0.004404 | 0.310540 | 0.106432 |
| [S038](#s038) | 3.3262 | 2.7794 | 0.4718 | 0.007067 | 0.006822 | 0.309897 | 0.107929 |
| [S036](#s036) | 3.8790 | 3.1646 | 0.8980 | 0.005789 | 0.005612 | 0.313905 | 0.108435 |
| [S058](#s058) | 3.1372 | 1.0748 | 0.1562 | 0.004066 | 0.003951 | 0.347268 | 0.118428 |
| [S093](#s093) | 3.8879 | 2.6488 | 0.4051 | 0.007874 | 0.007525 | 0.344852 | 0.120084 |
| [S030](#s030) | 3.9089 | 0.3807 | 0.1857 | 0.016259 | 0.013205 | 0.333964 | 0.121143 |
| [S020](#s020) | 3.7725 | 2.2663 | 0.3875 | 0.005776 | 0.005740 | 0.363134 | 0.124883 |
| [S005](#s005) | 0.3786 | 0.3510 | 0.3048 | 0.017185 | 0.013778 | 0.349673 | 0.126879 |
| [S026](#s026) | 3.0490 | 2.5657 | 0.6206 | 0.004187 | 0.004359 | 0.372995 | 0.127181 |
| [S009](#s009) | 3.4199 | 1.8908 | 0.7931 | 0.001667 | 0.001882 | 0.380534 | 0.128028 |
| [S077](#s077) | 1.8088 | 1.4313 | 0.0577 | 0.002795 | 0.003058 | 0.510612 | 0.172155 |
| [S047](#s047) | 3.8029 | 2.5664 | 0.8597 | 0.003460 | 0.003662 | 0.560336 | 0.189152 |
| [S097](#s097) | 3.9679 | 3.0708 | 0.2830 | 0.015679 | 0.015112 | 0.543943 | 0.191578 |
| [S088](#s088) | 2.8685 | 2.7104 | 0.2997 | 0.010109 | 0.009959 | 0.559924 | 0.193331 |
| [S098](#s098) | 2.4552 | 1.7210 | 1.0256 | 0.000825 | 0.001188 | 0.608258 | 0.203424 |
| [S073](#s073) | 2.5112 | 1.4997 | 1.1743 | 0.001166 | 0.001563 | 0.614367 | 0.205699 |
| [S024](#s024) | 3.4776 | 2.1533 | 0.8354 | 0.002116 | 0.002441 | 0.620770 | 0.208442 |
| [S018](#s018) | 3.6268 | 2.0870 | 0.9112 | 0.001939 | 0.002218 | 0.637553 | 0.213904 |
| [S043](#s043) | 2.2572 | 1.4342 | 0.2645 | 0.001691 | 0.001800 | 0.644461 | 0.215984 |
| [S100](#s100) | 3.1631 | 2.5395 | 0.8509 | 0.002933 | 0.003273 | 0.660072 | 0.222093 |
| [S011](#s011) | 3.6132 | 1.9521 | 1.0069 | 0.001668 | 0.001953 | 0.692967 | 0.232196 |
| [S033](#s033) | 3.9090 | 2.8526 | 0.2556 | 0.015943 | 0.015870 | 0.676602 | 0.236138 |
| [S090](#s090) | 2.7642 | 1.9492 | 0.9497 | 0.001228 | 0.001649 | 0.826403 | 0.276427 |
| [S096](#s096) | 2.1213 | 1.8468 | 1.3675 | 0.001637 | 0.002160 | 0.905164 | 0.302987 |
| [S084](#s084) | 3.6716 | 3.3437 | 3.2440 | 0.093744 | 0.093773 | 0.801510 | 0.329676 |
| [S046](#s046) | 3.6042 | 2.7821 | 0.2102 | 0.020497 | 0.021083 | 0.964187 | 0.335256 |
| [S091](#s091) | 3.7321 | 3.5507 | 2.9703 | 0.072540 | 0.074256 | 0.885777 | 0.344191 |
| [S004](#s004) | 3.4109 | 2.5352 | 0.9724 | 0.002904 | 0.003328 | 1.038773 | 0.348335 |
| [S099](#s099) | 3.3477 | 2.3150 | 0.9655 | 0.002309 | 0.002751 | 1.074202 | 0.359754 |
| [S015](#s015) | 3.9048 | 1.7618 | 1.6404 | 0.007765 | 0.008418 | 1.070522 | 0.362235 |
| [S040](#s040) | 3.9803 | 3.8915 | 3.8664 | 0.143087 | 0.136575 | 0.967665 | 0.415776 |
| [S014](#s014) | 3.1691 | 1.8103 | 1.2459 | 0.001965 | 0.002577 | 1.326212 | 0.443585 |
| [S094](#s094) | 3.9942 | 3.8702 | 2.3285 | 0.036671 | 0.038746 | 1.388294 | 0.487904 |
| [S075](#s075) | 3.4581 | 3.0985 | 2.6794 | 0.047567 | 0.049964 | 1.383202 | 0.493578 |
| [S028](#s028) | 2.5984 | 2.4399 | 0.0901 | 0.030190 | 0.031874 | 1.455982 | 0.506015 |
| [S006](#s006) | 3.8882 | 3.7565 | 1.6072 | 0.010906 | 0.011727 | 1.585751 | 0.536128 |
| [S039](#s039) | 3.5001 | 3.1033 | 2.5521 | 0.039787 | 0.042149 | 2.015912 | 0.699283 |
| [S078](#s078) | 3.4739 | 2.4654 | 0.0754 | 0.034407 | 0.036395 | 2.036210 | 0.702337 |
| [S049](#s049) | 3.5723 | 2.4203 | 0.0791 | 0.032654 | 0.034582 | 2.054597 | 0.707278 |
| [S050](#s050) | 3.3363 | 2.9035 | 2.5241 | 0.036751 | 0.039074 | 2.192641 | 0.756156 |
| [S034](#s034) | 3.3771 | 2.4305 | 0.0166 | 0.036885 | 0.039140 | 2.215342 | 0.763789 |
| [S031](#s031) | 2.5344 | 2.2354 | 0.1249 | 0.016052 | 0.017355 | 2.300054 | 0.777820 |
| [S053](#s053) | 2.6691 | 2.2026 | 1.3584 | 0.002868 | 0.003709 | 2.332428 | 0.779668 |
| [S092](#s092) | 3.7815 | 2.4829 | 1.3282 | 0.003935 | 0.004662 | 2.342428 | 0.783675 |
| [S022](#s022) | 3.2962 | 3.1002 | 1.4220 | 0.006510 | 0.007234 | 2.358014 | 0.790586 |
| [S037](#s037) | 2.9879 | 2.0406 | 1.3704 | 0.002941 | 0.003809 | 2.384941 | 0.797230 |
| [S041](#s041) | 2.4159 | 2.1467 | 0.0944 | 0.016124 | 0.017537 | 2.435630 | 0.823097 |
| [S013](#s013) | 3.9964 | 2.4118 | 1.5571 | 0.005516 | 0.006399 | 2.650844 | 0.887587 |
| [S042](#s042) | 3.7816 | 2.1456 | 2.0407 | 0.018767 | 0.020452 | 2.682714 | 0.907311 |
| [S081](#s081) | 3.0834 | 2.5220 | 2.3805 | 0.028988 | 0.031128 | 2.910096 | 0.990070 |
| [S089](#s089) | 3.1591 | 2.3724 | 2.3479 | 0.030223 | 0.032382 | 2.987987 | 1.016864 |
| [S080](#s080) | 3.7592 | 3.5075 | 2.2612 | 0.029583 | 0.031714 | 3.022358 | 1.027885 |
| [S062](#s062) | 3.7112 | 3.1398 | 1.6023 | 0.009070 | 0.010064 | 3.195314 | 1.071483 |
| [S063](#s063) | 3.5739 | 3.2692 | 2.3296 | 0.030174 | 0.032352 | 3.400152 | 1.154226 |
| [S061](#s061) | 3.1347 | 1.8780 | 1.8029 | 0.011021 | 0.012253 | 3.452743 | 1.158672 |
| [S045](#s045) | 3.5372 | 3.4887 | 2.0717 | 0.022031 | 0.023881 | 3.503565 | 1.183159 |
| [S065](#s065) | 3.2125 | 2.8393 | 1.5726 | 0.007345 | 0.008397 | 3.591325 | 1.202356 |
| [S059](#s059) | 3.9966 | 3.2206 | 1.7939 | 0.013041 | 0.014327 | 3.599831 | 1.209067 |
| [S035](#s035) | 3.4853 | 2.2085 | 2.0618 | 0.017899 | 0.019579 | 3.675508 | 1.237662 |
| [S070](#s070) | 2.9980 | 2.3657 | 1.9067 | 0.011096 | 0.012451 | 4.155254 | 1.392934 |
| [S001](#s001) | 2.9347 | 2.7609 | 1.9417 | 0.013630 | 0.015087 | 4.256679 | 1.428465 |
| [S055](#s055) | 3.3828 | 2.5855 | 1.8001 | 0.010226 | 0.011525 | 4.373058 | 1.464936 |
| [S064](#s064) | 3.1980 | 2.4652 | 2.0115 | 0.014335 | 0.015847 | 4.419677 | 1.483286 |

## Layout heatmaps

Every cell is the fitted EM variance for one layout. The mean and variance of the 30 cells appear above each panel. Each panel uses its own color range to reveal small changes. Compare numbers across panels.

<a name="s068"></a>

### S068

[Back to all schedules](#all-schedules)

![S068 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S068.png)

<a name="s008"></a>

### S008

[Back to all schedules](#all-schedules)

![S008 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S008.png)

<a name="s083"></a>

### S083

[Back to all schedules](#all-schedules)

![S083 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S083.png)

<a name="s074"></a>

### S074

[Back to all schedules](#all-schedules)

![S074 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S074.png)

<a name="s087"></a>

### S087

[Back to all schedules](#all-schedules)

![S087 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S087.png)

<a name="s010"></a>

### S010

[Back to all schedules](#all-schedules)

![S010 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S010.png)

<a name="s082"></a>

### S082

[Back to all schedules](#all-schedules)

![S082 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S082.png)

<a name="s056"></a>

### S056

[Back to all schedules](#all-schedules)

![S056 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S056.png)

<a name="s066"></a>

### S066

[Back to all schedules](#all-schedules)

![S066 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S066.png)

<a name="s052"></a>

### S052

[Back to all schedules](#all-schedules)

![S052 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S052.png)

<a name="s025"></a>

### S025

[Back to all schedules](#all-schedules)

![S025 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S025.png)

<a name="s076"></a>

### S076

[Back to all schedules](#all-schedules)

![S076 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S076.png)

<a name="s054"></a>

### S054

[Back to all schedules](#all-schedules)

![S054 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S054.png)

<a name="s051"></a>

### S051

[Back to all schedules](#all-schedules)

![S051 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S051.png)

<a name="s069"></a>

### S069

[Back to all schedules](#all-schedules)

![S069 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S069.png)

<a name="s048"></a>

### S048

[Back to all schedules](#all-schedules)

![S048 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S048.png)

<a name="s027"></a>

### S027

[Back to all schedules](#all-schedules)

![S027 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S027.png)

<a name="s012"></a>

### S012

[Back to all schedules](#all-schedules)

![S012 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S012.png)

<a name="s032"></a>

### S032

[Back to all schedules](#all-schedules)

![S032 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S032.png)

<a name="s079"></a>

### S079

[Back to all schedules](#all-schedules)

![S079 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S079.png)

<a name="s067"></a>

### S067

[Back to all schedules](#all-schedules)

![S067 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S067.png)

<a name="s057"></a>

### S057

[Back to all schedules](#all-schedules)

![S057 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S057.png)

<a name="s002"></a>

### S002

[Back to all schedules](#all-schedules)

![S002 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S002.png)

<a name="s086"></a>

### S086

[Back to all schedules](#all-schedules)

![S086 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S086.png)

<a name="s016"></a>

### S016

[Back to all schedules](#all-schedules)

![S016 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S016.png)

<a name="s095"></a>

### S095

[Back to all schedules](#all-schedules)

![S095 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S095.png)

<a name="s021"></a>

### S021

[Back to all schedules](#all-schedules)

![S021 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S021.png)

<a name="s003"></a>

### S003

[Back to all schedules](#all-schedules)

![S003 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S003.png)

<a name="s060"></a>

### S060

[Back to all schedules](#all-schedules)

![S060 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S060.png)

<a name="s019"></a>

### S019

[Back to all schedules](#all-schedules)

![S019 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S019.png)

<a name="s072"></a>

### S072

[Back to all schedules](#all-schedules)

![S072 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S072.png)

<a name="s085"></a>

### S085

[Back to all schedules](#all-schedules)

![S085 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S085.png)

<a name="s029"></a>

### S029

[Back to all schedules](#all-schedules)

![S029 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S029.png)

<a name="s007"></a>

### S007

[Back to all schedules](#all-schedules)

![S007 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S007.png)

<a name="s017"></a>

### S017

[Back to all schedules](#all-schedules)

![S017 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S017.png)

<a name="s023"></a>

### S023

[Back to all schedules](#all-schedules)

![S023 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S023.png)

<a name="s044"></a>

### S044

[Back to all schedules](#all-schedules)

![S044 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S044.png)

<a name="s071"></a>

### S071

[Back to all schedules](#all-schedules)

![S071 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S071.png)

<a name="s038"></a>

### S038

[Back to all schedules](#all-schedules)

![S038 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S038.png)

<a name="s036"></a>

### S036

[Back to all schedules](#all-schedules)

![S036 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S036.png)

<a name="s058"></a>

### S058

[Back to all schedules](#all-schedules)

![S058 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S058.png)

<a name="s093"></a>

### S093

[Back to all schedules](#all-schedules)

![S093 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S093.png)

<a name="s030"></a>

### S030

[Back to all schedules](#all-schedules)

![S030 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S030.png)

<a name="s020"></a>

### S020

[Back to all schedules](#all-schedules)

![S020 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S020.png)

<a name="s005"></a>

### S005

[Back to all schedules](#all-schedules)

![S005 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S005.png)

<a name="s026"></a>

### S026

[Back to all schedules](#all-schedules)

![S026 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S026.png)

<a name="s009"></a>

### S009

[Back to all schedules](#all-schedules)

![S009 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S009.png)

<a name="s077"></a>

### S077

[Back to all schedules](#all-schedules)

![S077 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S077.png)

<a name="s047"></a>

### S047

[Back to all schedules](#all-schedules)

![S047 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S047.png)

<a name="s097"></a>

### S097

[Back to all schedules](#all-schedules)

![S097 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S097.png)

<a name="s088"></a>

### S088

[Back to all schedules](#all-schedules)

![S088 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S088.png)

<a name="s098"></a>

### S098

[Back to all schedules](#all-schedules)

![S098 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S098.png)

<a name="s073"></a>

### S073

[Back to all schedules](#all-schedules)

![S073 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S073.png)

<a name="s024"></a>

### S024

[Back to all schedules](#all-schedules)

![S024 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S024.png)

<a name="s018"></a>

### S018

[Back to all schedules](#all-schedules)

![S018 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S018.png)

<a name="s043"></a>

### S043

[Back to all schedules](#all-schedules)

![S043 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S043.png)

<a name="s100"></a>

### S100

[Back to all schedules](#all-schedules)

![S100 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S100.png)

<a name="s011"></a>

### S011

[Back to all schedules](#all-schedules)

![S011 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S011.png)

<a name="s033"></a>

### S033

[Back to all schedules](#all-schedules)

![S033 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S033.png)

<a name="s090"></a>

### S090

[Back to all schedules](#all-schedules)

![S090 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S090.png)

<a name="s096"></a>

### S096

[Back to all schedules](#all-schedules)

![S096 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S096.png)

<a name="s084"></a>

### S084

[Back to all schedules](#all-schedules)

![S084 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S084.png)

<a name="s046"></a>

### S046

[Back to all schedules](#all-schedules)

![S046 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S046.png)

<a name="s091"></a>

### S091

[Back to all schedules](#all-schedules)

![S091 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S091.png)

<a name="s004"></a>

### S004

[Back to all schedules](#all-schedules)

![S004 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S004.png)

<a name="s099"></a>

### S099

[Back to all schedules](#all-schedules)

![S099 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S099.png)

<a name="s015"></a>

### S015

[Back to all schedules](#all-schedules)

![S015 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S015.png)

<a name="s040"></a>

### S040

[Back to all schedules](#all-schedules)

![S040 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S040.png)

<a name="s014"></a>

### S014

[Back to all schedules](#all-schedules)

![S014 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S014.png)

<a name="s094"></a>

### S094

[Back to all schedules](#all-schedules)

![S094 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S094.png)

<a name="s075"></a>

### S075

[Back to all schedules](#all-schedules)

![S075 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S075.png)

<a name="s028"></a>

### S028

[Back to all schedules](#all-schedules)

![S028 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S028.png)

<a name="s006"></a>

### S006

[Back to all schedules](#all-schedules)

![S006 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S006.png)

<a name="s039"></a>

### S039

[Back to all schedules](#all-schedules)

![S039 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S039.png)

<a name="s078"></a>

### S078

[Back to all schedules](#all-schedules)

![S078 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S078.png)

<a name="s049"></a>

### S049

[Back to all schedules](#all-schedules)

![S049 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S049.png)

<a name="s050"></a>

### S050

[Back to all schedules](#all-schedules)

![S050 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S050.png)

<a name="s034"></a>

### S034

[Back to all schedules](#all-schedules)

![S034 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S034.png)

<a name="s031"></a>

### S031

[Back to all schedules](#all-schedules)

![S031 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S031.png)

<a name="s053"></a>

### S053

[Back to all schedules](#all-schedules)

![S053 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S053.png)

<a name="s092"></a>

### S092

[Back to all schedules](#all-schedules)

![S092 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S092.png)

<a name="s022"></a>

### S022

[Back to all schedules](#all-schedules)

![S022 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S022.png)

<a name="s037"></a>

### S037

[Back to all schedules](#all-schedules)

![S037 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S037.png)

<a name="s041"></a>

### S041

[Back to all schedules](#all-schedules)

![S041 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S041.png)

<a name="s013"></a>

### S013

[Back to all schedules](#all-schedules)

![S013 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S013.png)

<a name="s042"></a>

### S042

[Back to all schedules](#all-schedules)

![S042 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S042.png)

<a name="s081"></a>

### S081

[Back to all schedules](#all-schedules)

![S081 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S081.png)

<a name="s089"></a>

### S089

[Back to all schedules](#all-schedules)

![S089 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S089.png)

<a name="s080"></a>

### S080

[Back to all schedules](#all-schedules)

![S080 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S080.png)

<a name="s062"></a>

### S062

[Back to all schedules](#all-schedules)

![S062 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S062.png)

<a name="s063"></a>

### S063

[Back to all schedules](#all-schedules)

![S063 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S063.png)

<a name="s061"></a>

### S061

[Back to all schedules](#all-schedules)

![S061 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S061.png)

<a name="s045"></a>

### S045

[Back to all schedules](#all-schedules)

![S045 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S045.png)

<a name="s065"></a>

### S065

[Back to all schedules](#all-schedules)

![S065 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S065.png)

<a name="s059"></a>

### S059

[Back to all schedules](#all-schedules)

![S059 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S059.png)

<a name="s035"></a>

### S035

[Back to all schedules](#all-schedules)

![S035 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S035.png)

<a name="s070"></a>

### S070

[Back to all schedules](#all-schedules)

![S070 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S070.png)

<a name="s001"></a>

### S001

[Back to all schedules](#all-schedules)

![S001 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S001.png)

<a name="s055"></a>

### S055

[Back to all schedules](#all-schedules)

![S055 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S055.png)

<a name="s064"></a>

### S064

[Back to all schedules](#all-schedules)

![S064 fitted variances by separation and weight for the three blobs](../../figures/schedule_variance/S064.png)

## Reproduction

From the repository root, run the [experiment](../../src/experiments/schedule_variance_experiment.py) with

    PYTHONPATH=src python3 -m experiments.schedule_variance_experiment

Pass `--reuse` to rebuild the summary, figures and report from the saved fits.
