from apps.notifications.models import Notification


def test_notifications_mark_read_and_all_read(auth_client, business):
    n1 = Notification.objects.create(business=business, alert_type="low_stock", title="N1", message="M1")
    n2 = Notification.objects.create(business=business, alert_type="low_stock", title="N2", message="M2")

    r1 = auth_client.post(f"/api/v1/notifications/{n1.id}/mark_read/")
    assert r1.status_code == 200
    assert r1.data["is_read"] is True

    r2 = auth_client.post("/api/v1/notifications/mark_all_read/")
    assert r2.status_code == 200
    assert r2.data["marked_read"] == 1
    n2.refresh_from_db()
    assert n2.is_read is True
