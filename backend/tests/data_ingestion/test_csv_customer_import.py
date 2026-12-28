from django.core.files.uploadedfile import SimpleUploadedFile

from apps.customers.models import Customer


def test_csv_customer_import_success(auth_client):
    csv_bytes = (
        b"email,full_name,country,region,city\nimp@cust.local,Import User,Canada,North America,Toronto\n"
    )
    f = SimpleUploadedFile("customers.csv", csv_bytes, content_type="text/csv")
    res = auth_client.post(
        "/api/v1/imports/upload/", {"file": f, "entity_type": "customers"}, format="multipart"
    )
    assert res.status_code == 201
    assert res.data["imported_rows"] == 1
    assert Customer.objects.filter(email="imp@cust.local").exists()
