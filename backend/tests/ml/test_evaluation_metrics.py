import numpy as np
from ml.evaluation.metrics import compute_regression_metrics


def test_regression_metrics_accuracy_and_zero_handling():
    m = compute_regression_metrics(np.array([100.0, 200.0]), np.array([110.0, 190.0]))
    assert m["mae"] == 10.0
    assert m["rmse"] == 10.0
    assert m["mape"] == 7.5

    m_zero = compute_regression_metrics(np.array([0.0, 0.0]), np.array([1.0, 2.0]))
    assert m_zero["mape"] is None
