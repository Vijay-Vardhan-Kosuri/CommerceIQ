from django.core import mail


def test_user_registration_creates_business_and_sends_email(api_client, db):
    res = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": "newfounder@shop.local",
            "full_name": "New Founder",
            "password": "ComplexPassword2026!",
            "business_name": "Founder Shop",
        },
        format="json",
    )
    assert res.status_code == 201
    assert "access" in res.data
    assert "refresh" in res.data
    assert res.data["user"]["business_name"] == "Founder Shop"
    assert len(mail.outbox) == 1


def test_duplicate_email_registration_rejected(api_client, business_admin):
    res = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": business_admin.email,
            "full_name": "Dup",
            "password": "ComplexPassword2026!",
        },
        format="json",
    )
    assert res.status_code == 400
