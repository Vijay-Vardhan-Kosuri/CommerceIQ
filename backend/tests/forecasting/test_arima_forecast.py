from datetime import date, timedelta

from ml.forecasting.pipeline import run_forecast_pipeline


def test_arima_forecast_pipeline():
    start = date(2026, 1, 1)
    records = [
        {"date": (start + timedelta(days=i)).isoformat(), "value": 120.0 + (i % 5) * 10} for i in range(35)
    ]
    out = run_forecast_pipeline(records, algorithm="arima", horizon_days=7)
    assert len(out.predictions) == 7
    assert out.algorithm == "arima"
