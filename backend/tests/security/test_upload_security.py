from django.core.files.uploadedfile import SimpleUploadedFile


def test_executable_or_unsupported_upload_rejected(auth_client):
    f = SimpleUploadedFile("payload.exe", b"MZ...", content_type="application/octet-stream")
    res = auth_client.post(
        "/api/v1/imports/upload/", {"file": f, "entity_type": "products"}, format="multipart"
    )
    assert res.status_code == 400
