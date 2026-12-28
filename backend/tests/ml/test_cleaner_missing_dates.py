from ml.preprocessing.cleaner import prepare_daily_series


def test_prepare_daily_series_fills_missing_dates():
    records = [
        {"date": "2026-01-01", "value": 100},
        {"date": "2026-01-05", "value": 200},
    ]
    df, report = prepare_daily_series(records, clip_outliers=False)
    assert len(df) == 5
    assert report["filled_days"] == 5
    assert float(df["y"].sum()) == 300.0
