import pytest


@pytest.mark.parametrize(
    "url",
    [
        "/api/v1/dashboard/summary/",
        "/api/v1/sales/overview/",
        "/api/v1/products/",
        "/api/v1/customers/",
        "/api/v1/inventory/analytics/",
        "/api/v1/reports/",
        "/api/v1/audit-logs/",
        "/api/v1/users/",
    ],
)
def test_unauthenticated_requests_rejected(api_client, url):
    assert api_client.get(url).status_code == 401
