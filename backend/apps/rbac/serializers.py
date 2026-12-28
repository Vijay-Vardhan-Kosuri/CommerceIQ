from rest_framework import serializers

from .models import Permission, Role, RolePermission


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_codes = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False,
    )

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "hierarchy_level",
            "is_system_role",
            "business",
            "permissions",
            "permission_codes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_system_role", "business", "created_at", "updated_at"]

    def update(self, instance: Role, validated_data: dict) -> Role:
        codes = validated_data.pop("permission_codes", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if codes is not None:
            perms = list(Permission.objects.filter(code__in=codes))
            RolePermission.objects.filter(role=instance).delete()
            for perm in perms:
                RolePermission.objects.create(role=instance, permission=perm)
        return instance

    def create(self, validated_data: dict) -> Role:
        codes = validated_data.pop("permission_codes", [])
        role = Role.objects.create(**validated_data)
        if codes:
            perms = list(Permission.objects.filter(code__in=codes))
            for perm in perms:
                RolePermission.objects.create(role=role, permission=perm)
        return role
