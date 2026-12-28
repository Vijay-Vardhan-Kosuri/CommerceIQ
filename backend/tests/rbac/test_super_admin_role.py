def test_super_admin_has_full_access(api_client, super_admin, seeded_data):
    api_client.force_authenticate(user=super_admin)
    assert api_client.get("/api/v1/roles/").status_code == 200
    assert api_client.get("/api/v1/permissions/").status_code == 200
    assert api_client.get("/api/v1/audit-logs/").status_code == 200
    assert api_client.get("/api/v1/settings/").status_code == 200
    assert api_client.get("/api/v1/users/").status_code == 200
