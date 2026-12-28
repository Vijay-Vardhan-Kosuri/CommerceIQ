from django.core.files.uploadedfile import SimpleUploadedFile

from apps.products.models import Product


def test_csv_product_import_success(auth_client):
    csv_bytes = (
        b"sku,name,category,brand,unit_cost,unit_price,stock\nIMP-1,Desk Lamp,Home,Nordic,15.00,45.00,20\n"
    )
    f = SimpleUploadedFile("products.csv", csv_bytes, content_type="text/csv")
    res = auth_client.post(
        "/api/v1/imports/upload/", {"file": f, "entity_type": "products"}, format="multipart"
    )
    assert res.status_code == 201
    assert res.data["imported_rows"] == 1
    assert Product.objects.filter(sku="IMP-1").exists()
