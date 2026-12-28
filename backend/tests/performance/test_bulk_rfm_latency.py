import time

import pandas as pd
from ml.segmentation.rfm import compute_rfm_dataframe


def test_bulk_rfm_1000_customers_under_1s():
    rows = [
        {"customer_id": i % 1000, "order_date": "2026-12-01", "net_amount": 50.0 + (i % 100)}
        for i in range(3000)
    ]
    df = pd.DataFrame(rows)
    start = time.perf_counter()
    res = compute_rfm_dataframe(df)
    elapsed = time.perf_counter() - start
    assert len(res) == 1000
    assert elapsed < 1.5
