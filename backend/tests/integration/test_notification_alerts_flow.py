from apps.notifications.models import Notification
from apps.notifications.tasks import check_low_stock_alerts


def test_low_stock_alert_task_creates_notification(seeded_data, business):
    created = check_low_stock_alerts()
    assert created >= 1
    assert Notification.objects.filter(business=business, alert_type="low_stock").exists()
