from django.core.files.uploadedfile import SimpleUploadedFile


def test_import_rejects_missing_required_columns(auth_client):
    f = SimpleUploadedFile("bad.csv", b"sku,title\nA,B\n", content_type="text/csv")
    res = auth_client.post(
        "/api/v1/imports/upload/", {"file": f, "entity_type": "products"}, format="multipart"
    )
    assert res.status_code == 400
