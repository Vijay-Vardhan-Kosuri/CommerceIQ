from rest_framework.exceptions import ValidationError

from apps.businesses.exceptions import custom_exception_handler


def test_custom_exception_handler_formats_drf_errors():
    exc = ValidationError({"email": ["Invalid email"]})
    response = custom_exception_handler(exc, {"view": None})
    assert response.status_code == 400
    assert "error" in response.data
    assert response.data["error"]["status_code"] == 400
