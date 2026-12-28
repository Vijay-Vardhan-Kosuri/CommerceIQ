from django.core.files.uploadedfile import SimpleUploadedFile

from apps.products.models import Product


def test_import_rollback_deletes_created_records(auth_client):
    csv_bytes = b"sku,name,unit_cost,unit_price\nRB-1,Rollback Item,10.00,25.00\n"
    f = SimpleUploadedFile("rb.csv", csv_bytes, content_type="text/csv")
    res = auth_client.post(
        "/api/v1/imports/upload/", {"file": f, "entity_type": "products"}, format="multipart"
    )
    assert res.status_code == 201
    job_id = res.data["id"]
    assert Product.objects.filter(sku="RB-1").exists()

    rb = auth_client.post(f"/api/v1/imports/{job_id}/rollback/")
    assert rb.status_code == 200
    assert rb.data["status"] == "rolled_back"
    assert not Product.objects.filter(sku="RB-1").exists()
