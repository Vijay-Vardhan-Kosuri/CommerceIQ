def test_login_success_and_failure(api_client, business_admin):
    bad = api_client.post(
        "/api/v1/auth/login/",
        {"email": business_admin.email, "password": "WrongPassword!"},
        format="json",
    )
    assert bad.status_code == 401

    good = api_client.post(
        "/api/v1/auth/login/",
        {"email": business_admin.email, "password": "TestPassword123!"},
        format="json",
    )
    assert good.status_code == 200
    assert "access" in good.data
    assert good.data["user"]["email"] == business_admin.email


def test_inactive_user_cannot_login(api_client, business_admin):
    business_admin.is_active = False
    business_admin.save()
    res = api_client.post(
        "/api/v1/auth/login/",
        {"email": business_admin.email, "password": "TestPassword123!"},
        format="json",
    )
    assert res.status_code == 401
