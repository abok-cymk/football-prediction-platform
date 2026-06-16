import numpy as np

from core.model.metrics import brier_score


def test_brier_score_multiclass():
    y_true = np.array([0, 1, 2])
    y_proba = np.array(
        [
            [0.8, 0.1, 0.1],
            [0.2, 0.6, 0.2],
            [0.1, 0.2, 0.7],
        ]
    )

    score = brier_score(y_true, y_proba)
    assert score >= 0.0
    assert score < 0.5
