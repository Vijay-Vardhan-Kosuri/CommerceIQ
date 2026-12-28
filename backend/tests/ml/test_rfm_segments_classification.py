from ml.segmentation.rfm import RFMConfig, classify_rfm_segment


def test_rfm_segment_classification_rules():
    cfg = RFMConfig()
    assert classify_rfm_segment(5, 5, 5, 3, cfg) == "Champions"
    assert classify_rfm_segment(3, 5, 3, 20, cfg) == "Loyal Customers"
    assert classify_rfm_segment(5, 1, 2, 5, cfg) == "New Customers"
    assert classify_rfm_segment(1, 2, 2, 200, cfg) == "Lost Customers"
    assert classify_rfm_segment(2, 4, 4, 45, cfg) == "At-Risk Customers"
