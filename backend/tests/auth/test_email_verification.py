def test_email_verification_flow(api_client, business_admin):
    business_admin.is_email_verified = False
    business_admin.save()
    res = api_client.post(
        "/api/v1/auth/verify-email/",
        {"token": str(business_admin.email_verification_token)},
        format="json",
    )
    assert res.status_code == 200
    business_admin.refresh_from_db()
    assert business_admin.is_email_verified is True
