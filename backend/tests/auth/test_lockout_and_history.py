from apps.accounts.models import LoginHistory


def test_account_locks_after_five_failed_logins(api_client, business_admin):
    for _ in range(5):
        api_client.post(
            "/api/v1/auth/login/",
            {"email": business_admin.email, "password": "WrongPassword!"},
            format="json",
        )
    locked = api_client.post(
        "/api/v1/auth/login/",
        {"email": business_admin.email, "password": "TestPassword123!"},
        format="json",
    )
    assert locked.status_code == 423
    assert LoginHistory.objects.filter(user=business_admin, success=False).count() == 6
