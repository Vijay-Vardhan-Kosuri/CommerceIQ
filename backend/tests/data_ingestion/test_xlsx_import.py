import io

import openpyxl
from django.core.files.uploadedfile import SimpleUploadedFile


def test_xlsx_product_import(auth_client):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["sku", "name", "unit_cost", "unit_price"])
    ws.append(["XLSX-1", "Excel Product", 12.0, 39.0])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    f = SimpleUploadedFile(
        "products.xlsx",
        buf.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    res = auth_client.post(
        "/api/v1/imports/upload/", {"file": f, "entity_type": "products"}, format="multipart"
    )
    assert res.status_code == 201
    assert res.data["imported_rows"] == 1
