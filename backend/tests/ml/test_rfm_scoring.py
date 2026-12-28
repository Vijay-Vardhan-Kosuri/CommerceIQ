import pandas as pd
from ml.segmentation.rfm import compute_rfm_dataframe


def test_rfm_scoring_produces_1_to_5_scores():
    df = pd.DataFrame(
        [
            {"customer_id": 1, "order_date": "2026-12-20", "net_amount": 500},
            {"customer_id": 1, "order_date": "2026-12-25", "net_amount": 400},
            {"customer_id": 2, "order_date": "2026-06-01", "net_amount": 50},
            {"customer_id": 3, "order_date": "2026-12-24", "net_amount": 200},
        ]
    )
    res = compute_rfm_dataframe(df)
    assert len(res) == 3
    assert res["r_score"].between(1, 5).all()
    assert res["f_score"].between(1, 5).all()
    assert res["m_score"].between(1, 5).all()
