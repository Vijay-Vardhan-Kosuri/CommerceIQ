def test_settings_get_and_patch(auth_client):
    get_res = auth_client.get("/api/v1/settings/")
    assert get_res.status_code == 200
    patch_res = auth_client.patch(
        "/api/v1/settings/", {"currency": "GBP", "low_stock_threshold": 25}, format="json"
    )
    assert patch_res.status_code == 200
    assert patch_res.data["currency"] == "GBP"
    assert patch_res.data["low_stock_threshold"] == 25
