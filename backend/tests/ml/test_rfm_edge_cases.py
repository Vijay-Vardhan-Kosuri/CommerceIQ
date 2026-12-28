import pandas as pd
from ml.segmentation.rfm import compute_rfm_dataframe


def test_rfm_handles_empty_and_single_customer():
    empty = compute_rfm_dataframe(pd.DataFrame(columns=["customer_id", "order_date", "net_amount"]))
    assert empty.empty

    single = compute_rfm_dataframe(
        pd.DataFrame([{"customer_id": 9, "order_date": "2026-12-01", "net_amount": 100}])
    )
    assert len(single) == 1
    assert single.iloc[0]["rfm_score"] == "333"
