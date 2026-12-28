from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class RFMConfig:
    reference_date: pd.Timestamp | None = None
    recency_bins: int = 5
    frequency_bins: int = 5
    monetary_bins: int = 5
    at_risk_recency_days: int = 60
    hibernating_recency_days: int = 120
    lost_recency_days: int = 180


def _score_series(series: pd.Series, bins: int = 5, reverse: bool = False) -> pd.Series:
    if len(series) == 0:
        return pd.Series(dtype=int)
    if series.nunique() <= 1:
        return pd.Series([3] * len(series), index=series.index, dtype=int)

    ranked = series.rank(method="first", pct=True)
    if reverse:
        ranked = 1.0 - ranked + (1.0 / max(len(series), 1))
    scores = np.ceil(ranked * bins).clip(1, bins).astype(int)
    return pd.Series(scores, index=series.index, dtype=int)


def classify_rfm_segment(r_score: int, f_score: int, m_score: int, recency_days: int, cfg: RFMConfig) -> str:
    if recency_days >= cfg.lost_recency_days and f_score <= 2:
        return "Lost Customers"
    if recency_days >= cfg.hibernating_recency_days and f_score <= 3:
        return "Hibernating Customers"
    if r_score >= 4 and f_score >= 4 and m_score >= 4:
        return "Champions"
    if r_score >= 3 and f_score >= 4:
        return "Loyal Customers"
    if r_score >= 4 and f_score in (2, 3):
        return "Potential Loyalists"
    if r_score >= 4 and f_score == 1:
        return "New Customers"
    if r_score <= 2 and (f_score >= 3 or m_score >= 3):
        return "At-Risk Customers"
    if r_score <= 2:
        return "Hibernating Customers"
    return "Potential Loyalists"


def compute_rfm_dataframe(orders_df: pd.DataFrame, config: RFMConfig | None = None) -> pd.DataFrame:
    """Compute RFM scores and segment labels from an orders DataFrame.

    Expected columns: customer_id, order_date, net_amount.
    """
    if orders_df.empty:
        return pd.DataFrame(
            columns=[
                "customer_id",
                "recency_days",
                "frequency_count",
                "monetary_value",
                "r_score",
                "f_score",
                "m_score",
                "rfm_score",
                "segment_name",
            ]
        )

    cfg = config or RFMConfig()
    df = orders_df.copy()
    df["order_date"] = pd.to_datetime(df["order_date"], utc=True)
    df["net_amount"] = pd.to_numeric(df["net_amount"], errors="coerce").fillna(0.0)

    ref_date = cfg.reference_date
    if ref_date is None:
        ref_date = df["order_date"].max() + pd.Timedelta(days=1)

    grouped = (
        df.groupby("customer_id", as_index=False)
        .agg(
            last_order=("order_date", "max"),
            frequency_count=("order_date", "count"),
            monetary_value=("net_amount", "sum"),
        )
    )
    grouped["recency_days"] = (ref_date - grouped["last_order"]).dt.days.clip(lower=0)
    grouped["r_score"] = _score_series(grouped["recency_days"], bins=cfg.recency_bins, reverse=True)
    grouped["f_score"] = _score_series(grouped["frequency_count"], bins=cfg.frequency_bins, reverse=False)
    grouped["m_score"] = _score_series(grouped["monetary_value"], bins=cfg.monetary_bins, reverse=False)
    grouped["rfm_score"] = (
        grouped["r_score"].astype(str) + grouped["f_score"].astype(str) + grouped["m_score"].astype(str)
    )
    grouped["segment_name"] = grouped.apply(
        lambda row: classify_rfm_segment(
            int(row["r_score"]),
            int(row["f_score"]),
            int(row["m_score"]),
            int(row["recency_days"]),
            cfg,
        ),
        axis=1,
    )
    return grouped[
        [
            "customer_id",
            "recency_days",
            "frequency_count",
            "monetary_value",
            "r_score",
            "f_score",
            "m_score",
            "rfm_score",
            "segment_name",
        ]
    ]
