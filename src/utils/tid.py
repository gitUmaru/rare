"""Tail Index Difference (TID), the collapse-error metric of Zhang et al. (2025).

Reference: "On the Collapse Errors Induced by the Deterministic Sampler for Diffusion
Models" (arXiv:2508.16154). TID measures how much more locally over-concentrated a
generated set is than the reference set, by comparing the tail heaviness of the
nearest-neighbour-count distribution.

Definition (from the paper, section 5.1):
  * n_i(D, eps) = number of points of D within distance eps of x_i (l2 norm).
  * The tail of the neighbour-count distribution is modelled by x^{-alpha}; the Tail
    Index alpha is estimated in Hill's style from the ordered counts. A heavier tail
    (points with many neighbours) = more concentration = smaller alpha.
  * TID(eps) = alpha(reference) - alpha(generated). A larger TID means the generated
    set is more concentrated than the reference: more severe collapse.

Honesty note: the Hill-estimator formula as printed in the arXiv HTML is garbled (the
order-statistic indexing does not render), so we implement the standard Hill tail-index
estimator on the neighbour-count distribution, which matches the metric's stated meaning
(heavier tail -> smaller alpha -> larger TID when the generated set concentrates). The
qualitative cross-check (does TID rise where our rare-rate error is large?) does not
depend on the exact constant.
"""
import numpy as np


def neighbour_counts(X, eps):
    """n_i = number of OTHER points within l2 distance eps of each point."""
    X = np.asarray(X, dtype=np.float64)
    n = len(X)
    counts = np.empty(n, dtype=np.float64)
    # chunked pairwise distances to stay in memory for n up to ~20k
    chunk = 2000
    for i in range(0, n, chunk):
        block = X[i:i + chunk]
        d = np.sqrt(((block[:, None, :] - X[None, :, :]) ** 2).sum(-1))
        counts[i:i + chunk] = (d <= eps).sum(1) - 1.0   # exclude self
    return counts


def hill_tail_index(counts, tail_frac=0.1):
    """Hill estimator of the tail index alpha of the neighbour-count distribution.

    Uses the top `tail_frac` of the ordered counts. Only points with at least one
    neighbour contribute (zeros carry no tail information). A heavier tail (many points
    with large counts) gives a smaller alpha.
    """
    c = np.sort(np.asarray(counts, dtype=np.float64))[::-1]
    c = c[c > 0]
    if len(c) < 10:
        return np.nan
    k = max(5, int(tail_frac * len(c)))
    k = min(k, len(c) - 1)
    top = c[:k + 1]
    xmin = top[-1]
    # classic Hill: alpha = 1 / mean(log(x_i / x_min)) over the top-k order statistics
    logs = np.log(top[:k] / xmin)
    denom = logs.mean()
    return float(1.0 / denom) if denom > 0 else np.nan


def tid(reference, generated, eps, tail_frac=0.1):
    """TID(eps) = alpha(reference) - alpha(generated); larger = generated more collapsed."""
    a_ref = hill_tail_index(neighbour_counts(reference, eps), tail_frac)
    a_gen = hill_tail_index(neighbour_counts(generated, eps), tail_frac)
    return a_ref - a_gen, a_ref, a_gen


def auto_eps(reference, quantile=0.05):
    """Pick eps as a small quantile of pairwise distances on a subsample of reference."""
    R = np.asarray(reference, dtype=np.float64)
    sub = R[np.random.default_rng(0).choice(len(R), size=min(1500, len(R)), replace=False)]
    d = np.sqrt(((sub[:, None, :] - sub[None, :, :]) ** 2).sum(-1))
    iu = np.triu_indices(len(sub), k=1)
    return float(np.quantile(d[iu], quantile))
