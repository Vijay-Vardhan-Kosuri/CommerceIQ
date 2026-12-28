import time
from datetime import date, timedelta

from ml.forecasting.pipeline import run_forecast_pipeline


def test_forecast_pipeline_completes_within_latency_budget():
    start_dt = date(2026, 1, 1)
    records = [{"date": (start_dt + timedelta(days=i)).isoformat(), "value": 100.0 + i} for i in range(90)]
    t0 = time.perf_counter()
    out = run_forecast_pipeline(records, algorithm="linear_regression", horizon_days=30)
    elapsed = time.perf_counter() - t0
    assert len(out.predictions) == 30
    assert elapsed < 2.0
