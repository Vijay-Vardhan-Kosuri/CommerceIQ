def test_business_admin_can_manage_business_but_not_system_roles(api_client, business_admin, rbac_roles):
    api_client.force_authenticate(user=business_admin)
    assert api_client.get("/api/v1/dashboard/summary/").status_code == 200
    assert api_client.get("/api/v1/users/").status_code == 200
    super_role = rbac_roles["super-admin"]
    res = api_client.patch(f"/api/v1/roles/{super_role.id}/", {"name": "Hacked"}, format="json")
    assert res.status_code == 403
