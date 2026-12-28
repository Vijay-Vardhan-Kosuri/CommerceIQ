from ml.preprocessing.cleaner import prepare_daily_series


def test_prepare_daily_series_clips_extreme_outliers():
    records = [{"date": f"2026-01-{i:02d}", "value": 100.0} for i in range(1, 20)]
    records.append({"date": "2026-01-20", "value": 50000.0})
    df, report = prepare_daily_series(records, clip_outliers=True)
    assert report["outliers_clipped"] >= 1
    assert float(df["y"].max()) < 50000.0
