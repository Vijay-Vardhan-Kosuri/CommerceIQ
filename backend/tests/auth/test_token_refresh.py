def test_token_refresh_returns_new_access_token(api_client, business_admin):
    login_res = api_client.post(
        "/api/v1/auth/login/",
        {"email": business_admin.email, "password": "TestPassword123!"},
        format="json",
    )
    res = api_client.post(
        "/api/v1/auth/token/refresh/",
        {"refresh": login_res.data["refresh"]},
        format="json",
    )
    assert res.status_code == 200
    assert "access" in res.data
