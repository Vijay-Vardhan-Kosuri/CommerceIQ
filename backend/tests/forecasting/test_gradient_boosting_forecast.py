from datetime import date, timedelta

from ml.forecasting.pipeline import run_forecast_pipeline


def test_gradient_boosting_forecast_pipeline():
    start = date(2026, 1, 1)
    records = [{"date": (start + timedelta(days=i)).isoformat(), "value": 150.0 + i * 1.2} for i in range(40)]
    out = run_forecast_pipeline(records, algorithm="gradient_boosting", horizon_days=14)
    assert len(out.predictions) == 14
    assert all(p["lower_bound"] <= p["predicted_value"] <= p["upper_bound"] for p in out.predictions)
