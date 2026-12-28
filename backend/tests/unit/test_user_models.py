from datetime import timedelta

from django.utils import timezone

from apps.accounts.models import User


def test_user_lockout_and_permissions(business, rbac_roles):
    user = User.objects.create_user(
        email="u1@test.local", password="StrongPassword123!", full_name="User One", business=business
    )
    assert not user.is_locked
    user.locked_until = timezone.now() + timedelta(minutes=10)
    assert user.is_locked
    assert user.max_hierarchy_level == 0
    assert str(user) == "u1@test.local"
