import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("ecommerce_analytics")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "evaluate-low-stock-alerts-hourly": {
        "task": "apps.notifications.tasks.check_low_stock_alerts",
        "schedule": crontab(minute=0),
    },
    "run-scheduled-reports-every-15-min": {
        "task": "apps.reports.tasks.process_scheduled_reports",
        "schedule": crontab(minute="*/15"),
    },
}
