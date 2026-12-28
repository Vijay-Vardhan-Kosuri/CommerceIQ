from apps.audit.services import log_audit_event


def test_log_audit_event_creates_record(business, business_admin):
    entry = log_audit_event(
        business=business,
        actor=business_admin,
        action="test.action",
        resource_type="Product",
        resource_id="42",
        metadata={"key": "val"},
    )
    assert entry.actor_email == business_admin.email
    assert entry.metadata_json["key"] == "val"
    assert "test.action" in str(entry)
