from django.core.files.uploadedfile import SimpleUploadedFile


def test_import_skips_duplicate_skus(auth_client, seeded_data):
    csv_bytes = b"sku,name,unit_cost,unit_price\nTST-001,Dup,50.00,120.00\nNEW-9,Fresh,10.00,30.00\n"
    f = SimpleUploadedFile("dups.csv", csv_bytes, content_type="text/csv")
    res = auth_client.post(
        "/api/v1/imports/upload/", {"file": f, "entity_type": "products"}, format="multipart"
    )
    assert res.status_code == 201
    assert res.data["duplicate_rows"] == 1
    assert res.data["imported_rows"] == 1
