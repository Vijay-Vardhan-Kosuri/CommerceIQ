def test_logout_blacklists_refresh_token(api_client, business_admin):
    login_res = api_client.post(
        "/api/v1/auth/login/",
        {"email": business_admin.email, "password": "TestPassword123!"},
        format="json",
    )
    access = login_res.data["access"]
    refresh = login_res.data["refresh"]

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    logout_res = api_client.post("/api/v1/auth/logout/", {"refresh": refresh}, format="json")
    assert logout_res.status_code == 200

    refresh_res = api_client.post("/api/v1/auth/token/refresh/", {"refresh": refresh}, format="json")
    assert refresh_res.status_code == 401
