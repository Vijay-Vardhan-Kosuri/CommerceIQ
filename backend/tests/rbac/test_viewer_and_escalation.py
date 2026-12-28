def test_viewer_readonly_and_escalation_blocked(api_client, viewer_user, business_admin, seeded_data):
    api_client.force_authenticate(user=viewer_user)
    assert api_client.get("/api/v1/dashboard/summary/").status_code == 200
    assert (
        api_client.post(
            "/api/v1/products/", {"sku": "X", "name": "X", "unit_cost": 1, "unit_price": 2}, format="json"
        ).status_code
        == 403
    )
    assert api_client.post("/api/v1/segments/run/", {}, format="json").status_code == 403

    api_client.force_authenticate(user=business_admin)
    res = api_client.post(
        "/api/v1/users/",
        {
            "email": "escalate@test.local",
            "full_name": "Escalate",
            "password": "ComplexPassword123!",
            "role_slugs": ["super-admin"],
        },
        format="json",
    )
    assert res.status_code == 403
