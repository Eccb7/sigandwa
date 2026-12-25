"""Small statistical helpers built on numpy."""

from math import comb
from typing import Sequence

import numpy as np


def fisher_one_sided(a: int, b: int, c: int, d: int) -> float:
    """
    Chance of a first cell at least as large as a, in the table [[a, b], [c, d]],
    if rows and columns were unrelated and the totals fixed.
    """
    row, column, total = a + b, a + c, a + b + c + d
    ways = sum(
        comb(column, k) * comb(total - column, row - k)
        for k in range(a, min(row, column) + 1)
        if row - k <= total - column
    )
    return ways / comb(total, row)


def permutation_difference(
    first: Sequence[float], second: Sequence[float], draws: int = 20000, seed: int = 1
) -> float:
    """
    Two-sided p-value for a difference in means: how often a random split of the same
    numbers gives a difference at least as large.
    """
    pooled = np.concatenate([first, second]).astype(float)
    n = len(first)
    observed = abs(np.mean(first) - np.mean(second))
    rng = np.random.default_rng(seed)
    shuffled = rng.permuted(np.tile(pooled, (draws, 1)), axis=1)
    differences = np.abs(shuffled[:, :n].mean(axis=1) - shuffled[:, n:].mean(axis=1))
    return float((np.sum(differences >= observed - 1e-12) + 1) / (draws + 1))


def auc(outcome: np.ndarray, score: np.ndarray) -> float:
    """
    Chance that a random positive case is scored above a random negative one.
    0.5 is guessing and 1.0 is perfect.
    """
    positives = int(outcome.sum())
    negatives = len(outcome) - positives
    if positives == 0 or negatives == 0:
        return float("nan")
    _, inverse, counts = np.unique(score, return_inverse=True, return_counts=True)
    ranks = (np.cumsum(counts) - (counts - 1) / 2)[inverse]
    return float((ranks[outcome == 1].sum() - positives * (positives + 1) / 2) / (positives * negatives))


def fit_logistic(x: np.ndarray, y: np.ndarray, penalty: float = 1.0, steps: int = 50) -> np.ndarray:
    """Ridge logistic regression by Newton's method. The intercept is not penalised."""
    design = np.column_stack([np.ones(len(x)), x])
    weights = np.zeros(design.shape[1])
    ridge = penalty * np.eye(design.shape[1])
    ridge[0, 0] = 0
    for _ in range(steps):
        p = predict_logistic(x, weights)
        gradient = design.T @ (y - p) - ridge @ weights
        hessian = (design * (p * (1 - p))[:, None]).T @ design + ridge
        step = np.linalg.solve(hessian, gradient)
        weights = weights + step
        if np.abs(step).max() < 1e-8:
            break
    return weights


def predict_logistic(x: np.ndarray, weights: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-np.clip(weights[0] + x @ weights[1:], -35, 35)))
