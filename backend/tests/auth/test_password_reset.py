from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


def test_password_reset_request_and_confirm(api_client, business_admin):
    req = api_client.post(
        "/api/v1/auth/password-reset/request/", {"email": business_admin.email}, format="json"
    )
    assert req.status_code == 200
    assert len(mail.outbox) == 1

    uid = urlsafe_base64_encode(force_bytes(business_admin.pk))
    token = default_token_generator.make_token(business_admin)
    confirm = api_client.post(
        "/api/v1/auth/password-reset/confirm/",
        {"uid": uid, "token": token, "new_password": "BrandNewPassword99!"},
        format="json",
    )
    assert confirm.status_code == 200

    login_res = api_client.post(
        "/api/v1/auth/login/",
        {"email": business_admin.email, "password": "BrandNewPassword99!"},
        format="json",
    )
    assert login_res.status_code == 200
