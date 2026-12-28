import pandas as pd
from ml.feature_engineering.timeseries_features import FEATURE_COLUMNS, build_time_series_features


def test_feature_engineering_produces_all_columns():
    df = pd.DataFrame(
        {"ds": pd.date_range("2026-01-01", periods=15, freq="D"), "y": [float(i * 10) for i in range(15)]}
    )
    out = build_time_series_features(df)
    for col in FEATURE_COLUMNS:
        assert col in out.columns
    assert not out[FEATURE_COLUMNS].isna().any().any()
