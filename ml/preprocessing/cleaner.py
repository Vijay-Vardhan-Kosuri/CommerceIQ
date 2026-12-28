from __future__ import annotations

import numpy as np
import pandas as pd


def prepare_daily_series(
    records: list[dict],
    date_col: str = "date",
    value_col: str = "value",
    clip_outliers: bool = True,
) -> tuple[pd.DataFrame, dict]:
    """Clean historical time-series records, fill missing calendar days, and handle outliers."""
    if not records:
        return pd.DataFrame(columns=["ds", "y"]), {"raw_points": 0, "filled_days": 0, "outliers_clipped": 0}

    df = pd.DataFrame(records)
    df["ds"] = pd.to_datetime(df[date_col]).dt.tz_localize(None).dt.normalize()
    df["y"] = pd.to_numeric(df[value_col], errors="coerce").fillna(0.0)
    df = df.groupby("ds", as_index=False)["y"].sum().sort_values("ds")

    full_idx = pd.date_range(start=df["ds"].min(), end=df["ds"].max(), freq="D")
    filled = df.set_index("ds").reindex(full_idx, fill_value=0.0).rename_axis("ds").reset_index()

    outliers_clipped = 0
    if clip_outliers and len(filled) >= 10:
        q1 = filled["y"].quantile(0.25)
        q3 = filled["y"].quantile(0.75)
        iqr = q3 - q1
        upper = q3 + 3.0 * iqr if iqr > 0 else filled["y"].mean() + 3.0 * filled["y"].std()
        lower = max(0.0, q1 - 1.5 * iqr) if iqr > 0 else 0.0
        mask = (filled["y"] > upper) | (filled["y"] < lower)
        outliers_clipped = int(mask.sum())
        filled["y"] = np.clip(filled["y"], lower, max(upper, lower))

    report = {
        "raw_points": len(records),
        "filled_days": len(filled),
        "outliers_clipped": outliers_clipped,
    }
    return filled, report
