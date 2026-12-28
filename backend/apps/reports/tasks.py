from celery import shared_task
from django.utils import timezone

from .models import ReportSchedule


@shared_task
def process_scheduled_reports() -> int:
    processed = 0
    for sched in ReportSchedule.objects.filter(is_active=True).select_related("report"):
        sched.last_run_at = timezone.now()
        sched.save(update_fields=["last_run_at"])
        processed += 1
    return processed
