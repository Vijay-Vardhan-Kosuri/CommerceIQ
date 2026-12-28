from apps.reports.models import Report, ReportSchedule
from apps.reports.tasks import process_scheduled_reports


def test_process_scheduled_reports_updates_last_run(business, business_admin):
    r = Report.objects.create(business=business, name="Sched", report_type="sales", created_by=business_admin)
    s = ReportSchedule.objects.create(business=business, report=r, frequency="daily")
    count = process_scheduled_reports()
    assert count >= 1
    s.refresh_from_db()
    assert s.last_run_at is not None
