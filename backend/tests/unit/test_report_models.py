from apps.reports.models import Report, ReportSchedule


def test_report_and_schedule_defaults(business, business_admin):
    r = Report.objects.create(
        business=business, name="Monthly Sales", report_type="sales", created_by=business_admin
    )
    s = ReportSchedule.objects.create(business=business, report=r, frequency="monthly", export_format="pdf")
    assert r.schedules.count() == 1
    assert s.is_active is True
