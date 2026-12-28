from __future__ import annotations

import pandas as pd

FEATURE_COLUMNS = [
    "trend_idx",
    "day_of_week",
    "day_of_month",
    "month",
    "is_weekend",
    "lag_1",
    "lag_7",
    "roll_mean_7",
    "roll_std_7",
]


def build_time_series_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create lag, rolling, and calendar features without future leakage."""
    out = df.copy().sort_values("ds").reset_index(drop=True)
    out["trend_idx"] = range(len(out))
    out["day_of_week"] = out["ds"].dt.dayofweek
    out["day_of_month"] = out["ds"].dt.day
    out["month"] = out["ds"].dt.month
    out["is_weekend"] = (out["day_of_week"] >= 5).astype(int)
    out["lag_1"] = out["y"].shift(1).bfill()
    out["lag_7"] = out["y"].shift(7).bfill()
    out["roll_mean_7"] = out["y"].shift(1).rolling(window=7, min_periods=1).mean().bfill()
    out["roll_std_7"] = out["y"].shift(1).rolling(window=7, min_periods=1).std().fillna(0.0)
    return out
