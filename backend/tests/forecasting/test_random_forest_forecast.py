from datetime import date, timedelta

from ml.forecasting.pipeline import run_forecast_pipeline


def test_random_forest_forecast_pipeline(tmp_path):
    start = date(2026, 1, 1)
    records = [
        {"date": (start + timedelta(days=i)).isoformat(), "value": 200.0 + (i % 7) * 15} for i in range(45)
    ]
    out = run_forecast_pipeline(records, algorithm="random_forest", horizon_days=30, artifact_dir=tmp_path)
    assert len(out.predictions) == 30
    assert out.artifact_path is not None
