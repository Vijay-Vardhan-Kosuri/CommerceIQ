def test_profile_get_and_update(auth_client, business_admin):
    get_res = auth_client.get("/api/v1/auth/me/")
    assert get_res.status_code == 200
    assert get_res.data["email"] == business_admin.email

    patch_res = auth_client.patch(
        "/api/v1/auth/me/",
        {"full_name": "Updated Admin Name", "job_title": "VP Analytics"},
        format="json",
    )
    assert patch_res.status_code == 200
    assert patch_res.data["full_name"] == "Updated Admin Name"
    assert patch_res.data["job_title"] == "VP Analytics"
