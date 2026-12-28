def test_non_super_admin_cannot_modify_super_admin(api_client, business_admin, super_admin):
    api_client.force_authenticate(user=business_admin)
    res = api_client.patch(f"/api/v1/users/{super_admin.id}/", {"full_name": "Hacked"}, format="json")
    assert res.status_code == 403
