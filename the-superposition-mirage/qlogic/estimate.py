"""Amplitude estimation without phase estimation (maximum likelihood).

Following Suzuki et al. (2020): run the amplification circuit with k = 0, 1,
2, 4, ... iterations, count how often the outcome is "good" at each k, and fit
the single parameter theta of p_k = sin^2((2k + 1) theta). The estimated
amplitude is a = sin^2(theta).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from scipy.optimize import minimize_scalar


def schedule(length: int) -> list[int]:
    """Exponential schedule of iteration counts: 0, 1, 2, 4, ..."""
    return [0] + [2**j for j in range(length - 1)]


def oracle_calls(iterations: Sequence[int], shots: int) -> int:
    """Total cost in applications of the prior preparation: shots * (2k + 1) per circuit."""
    return int(sum(shots * (2 * k + 1) for k in iterations))


def simulate_hits(a: float, iterations: Sequence[int], shots: int, rng: np.random.Generator) -> np.ndarray:
    """Sample the number of good outcomes at each k from the exact success probabilities."""
    theta = np.arcsin(np.sqrt(a))
    p = np.sin((2 * np.asarray(iterations) + 1) * theta) ** 2
    return rng.binomial(shots, p)


def estimate_amplitude(iterations: Sequence[int], hits: Sequence[int], shots: int, grid: int = 20001) -> float:
    """Maximum-likelihood estimate of a from the hit counts."""
    ks = np.asarray(iterations)[:, None]
    hits = np.asarray(hits)[:, None]

    def negative_log_likelihood(theta):
        p = np.clip(np.sin((2 * ks + 1) * theta) ** 2, 1e-12, 1 - 1e-12)
        return -np.sum(hits * np.log(p) + (shots - hits) * np.log(1 - p), axis=0)

    # The likelihood oscillates quickly for large k: scan a grid, then refine.
    thetas = np.linspace(0, np.pi / 2, grid)
    best = thetas[np.argmin(negative_log_likelihood(thetas[None, :]))]
    step = thetas[1] - thetas[0]
    result = minimize_scalar(
        lambda t: float(negative_log_likelihood(np.array([[t]]))[0]),
        bounds=(max(0.0, best - step), min(np.pi / 2, best + step)),
        method="bounded",
        options={"xatol": 1e-12},
    )
    return float(np.sin(result.x) ** 2)
