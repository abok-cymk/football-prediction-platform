from __future__ import annotations

import numpy as np


def brier_score(y_true: np.ndarray, y_proba: np.ndarray) -> float:
    """Compute the multiclass Brier score."""
    y_true = np.asarray(y_true)
    y_proba = np.asarray(y_proba)
    classes = y_proba.shape[1]
    y_one_hot = np.zeros((y_true.shape[0], classes), dtype=float)
    y_one_hot[np.arange(y_true.shape[0]), y_true] = 1.0
    return float(np.mean(np.sum((y_one_hot - y_proba) ** 2, axis=1)))
