from datetime import date, timedelta

from ml.forecasting.pipeline import run_forecast_pipeline


def test_exponential_smoothing_forecast_pipeline():
    start = date(2026, 1, 1)
    records = [
        {"date": (start + timedelta(days=i)).isoformat(), "value": 100.0 + (i % 7) * 20} for i in range(35)
    ]
    out = run_forecast_pipeline(records, algorithm="exponential_smoothing", horizon_days=7)
    assert len(out.predictions) == 7
    assert out.metrics["rmse"] >= 0
