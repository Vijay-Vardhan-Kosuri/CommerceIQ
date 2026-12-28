from apps.notifications.models import Notification


def test_notification_defaults(business):
    n = Notification.objects.create(
        business=business,
        alert_type="low_stock",
        severity=Notification.Severity.WARNING,
        title="Low Stock",
        message="SKU-1 is low",
    )
    assert n.is_read is False
    assert n.read_at is None
