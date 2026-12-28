from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.businesses.models import Business
from apps.rbac.models import Role, UserRole

from .models import LoginHistory, User


class UserSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    business_name = serializers.CharField(source="business.name", read_only=True, default="")

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "business",
            "business_name",
            "phone",
            "job_title",
            "timezone",
            "is_active",
            "is_email_verified",
            "last_login",
            "last_login_ip",
            "roles",
            "permissions",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "is_email_verified",
            "last_login",
            "last_login_ip",
            "created_at",
            "updated_at",
        ]

    def get_roles(self, obj: User) -> list[dict]:
        return [
            {
                "id": ur.role.id,
                "name": ur.role.name,
                "slug": ur.role.slug,
                "hierarchy_level": ur.role.hierarchy_level,
            }
            for ur in obj.user_roles.select_related("role").all()
        ]

    def get_permissions(self, obj: User) -> list[str]:
        return sorted(obj.get_permission_codes())


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField(max_length=255)
    password = serializers.CharField(write_only=True, min_length=8)
    business_name = serializers.CharField(
        max_length=255, required=False, default="Default Analytics Workspace"
    )

    def validate_email(self, value: str) -> str:
        email = value.lower().strip()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return email

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def create(self, validated_data: dict) -> User:
        business_name = validated_data.pop("business_name", "Default Analytics Workspace")
        business, _ = Business.objects.get_or_create(name=business_name)
        user = User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            full_name=validated_data["full_name"],
            business=business,
            is_active=True,
        )
        from apps.rbac.constants import seed_rbac_defaults

        roles = seed_rbac_defaults()
        default_role = roles.get("business-admin") or Role.objects.filter(slug="viewer").first()
        if default_role:
            UserRole.objects.get_or_create(user=user, role=default_role, business=business)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["full_name", "phone", "job_title", "timezone"]


class UserCreateUpdateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=8)
    role_slugs = serializers.ListField(child=serializers.SlugField(), write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "password",
            "phone",
            "job_title",
            "timezone",
            "is_active",
            "role_slugs",
        ]

    def validate_password(self, value: str) -> str:
        if value:
            validate_password(value)
        return value


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = [
            "id",
            "email_attempted",
            "success",
            "ip_address",
            "user_agent",
            "failure_reason",
            "created_at",
        ]


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8)

    def validate_new_password(self, value: str) -> str:
        validate_password(value)
        return value


class EmailVerificationSerializer(serializers.Serializer):
    token = serializers.UUIDField()
