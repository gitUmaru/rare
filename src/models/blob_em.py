"""Fit weights and variances of three circular Gaussians with fixed centers."""

from dataclasses import dataclass

import numpy as np


@dataclass
class BlobFit:
    means: np.ndarray
    variances: np.ndarray
    weights: np.ndarray
    log_likelihood: float
    iterations: int


def _squared_distances(points, means):
    return (points[:, 0] - means[:, 0, None]) ** 2 + (points[:, 1] - means[:, 1, None]) ** 2


def _expectation(d2, variances, weights):
    """Return responsibilities (components by points) and mean log density."""
    # In two dimensions the density normalizer is 1 / (2*pi*variance).
    log_mass = np.log(weights / (2 * np.pi * variances))[:, None] - d2 / (2 * variances[:, None])
    peak = log_mass.max(axis=0)
    mass = np.exp(log_mass - peak)
    total = mass.sum(axis=0)
    return mass / total, (peak + np.log(total)).mean()


def posterior(points, means, variances, weights):
    """One row of fitted component probabilities per point."""
    return _expectation(_squared_distances(points, means), variances, weights)[0].T


def fit_blobs(points, fixed_means, initial_variances, initial_weights, *, tol=1e-7, max_iter=10000):
    """Hold the supplied means fixed throughout EM. Fit one weight and variance per blob."""
    points = np.asarray(points, dtype=float)
    means = np.asarray(fixed_means, dtype=float)
    variances = np.asarray(initial_variances, dtype=float)
    weights = np.asarray(initial_weights, dtype=float)
    if points.ndim != 2 or points.shape[1] != 2 or not np.isfinite(points).all() or len(points) < 3:
        raise ValueError("Expected a finite array of 2D coordinates")
    if means.shape != (3, 2) or variances.shape != (3,) or weights.shape != (3,):
        raise ValueError("Expected three 2D means, three variances and three weights")
    if (not np.isfinite(means).all() or not np.isfinite(variances).all() or (variances <= 0).any()
            or (weights <= 0).any() or not np.isclose(weights.sum(), 1)):
        raise ValueError("Invalid initial mixture parameters")

    d2 = _squared_distances(points, means)
    floor = points.var(axis=0).mean() * 1e-8
    if floor == 0:
        raise ValueError("Cannot fit a mixture to identical points")
    resp, previous = _expectation(d2, variances, weights)
    for iteration in range(1, max_iter + 1):
        count = resp.sum(axis=1)
        if np.any(count <= 0):
            raise ValueError("Empty EM component")
        weights = count / len(points)
        # Residuals stay relative to the ground-truth centers in both steps.
        variances = (resp * d2).sum(axis=1) / (2 * count)
        variances = np.maximum(variances, floor)
        resp, score = _expectation(d2, variances, weights)
        if abs(score - previous) < tol:
            return BlobFit(means, variances, weights, score, iteration)
        previous = score
    raise RuntimeError(f"EM did not converge in {max_iter} iterations")
