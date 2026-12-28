from rest_framework import serializers

from .models import QueryExecutionLog, SavedQuery


class SavedQuerySerializer(serializers.ModelSerializer):
    owner_email = serializers.CharField(source="owner.email", read_only=True)

    class Meta:
        model = SavedQuery
        fields = [
            "id",
            "name",
            "description",
            "sql_text",
            "is_shared",
            "owner_email",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner_email", "created_at", "updated_at"]


class QueryExecutionLogSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source="user.email", read_only=True, default="")

    class Meta:
        model = QueryExecutionLog
        fields = [
            "id",
            "user_email",
            "sql_text",
            "status",
            "row_count",
            "execution_time_ms",
            "error_message",
            "created_at",
        ]
