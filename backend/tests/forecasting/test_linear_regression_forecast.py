from datetime import date, timedelta

from ml.forecasting.pipeline import run_forecast_pipeline


def _sample_records(n: int = 40):
    start = date(2026, 1, 1)
    return [{"date": (start + timedelta(days=i)).isoformat(), "value": 100.0 + i * 2.5} for i in range(n)]


def test_linear_regression_forecast_pipeline():
    out = run_forecast_pipeline(_sample_records(), algorithm="linear_regression", horizon_days=7)
    assert len(out.predictions) == 7
    assert out.metrics["mae"] >= 0
