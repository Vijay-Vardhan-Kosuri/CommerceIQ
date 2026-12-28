from rest_framework.permissions import BasePermission


def HasPermission(permission_code: str):
    class _HasPermission(BasePermission):
        message = f"Missing required permission: {permission_code}"

        def has_permission(self, request, view) -> bool:
            user = getattr(request, "user", None)
            if not user or not user.is_authenticated or not user.is_active:
                return False
            if user.is_super_admin:
                return True
            return user.has_perm_code(permission_code)

    _HasPermission.__name__ = f"HasPermission_{permission_code.replace(':', '_')}"
    return _HasPermission


def HasAnyPermission(*permission_codes: str):
    class _HasAnyPermission(BasePermission):
        message = f"Missing one of required permissions: {', '.join(permission_codes)}"

        def has_permission(self, request, view) -> bool:
            user = getattr(request, "user", None)
            if not user or not user.is_authenticated or not user.is_active:
                return False
            if user.is_super_admin:
                return True
            return any(user.has_perm_code(code) for code in permission_codes)

    return _HasAnyPermission
