from apps.audit.services import log_audit_event


def test_audit_logs_cannot_be_modified_or_deleted_via_api(api_client, super_admin, business):
    entry = log_audit_event(business=business, actor=super_admin, action="sec.test", resource_type="System")
    api_client.force_authenticate(user=super_admin)
    assert (
        api_client.patch(f"/api/v1/audit-logs/{entry.id}/", {"action": "tampered"}, format="json").status_code
        == 405
    )
    assert api_client.delete(f"/api/v1/audit-logs/{entry.id}/").status_code == 405
