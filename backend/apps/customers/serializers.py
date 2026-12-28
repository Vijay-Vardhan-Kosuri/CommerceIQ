from rest_framework import serializers

from .models import Customer, CustomerAddress, MarketingCampaign


class CustomerAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerAddress
        fields = ["id", "address_type", "street", "city", "state", "postal_code", "country", "is_default"]


class CustomerSerializer(serializers.ModelSerializer):
    addresses = CustomerAddressSerializer(many=True, read_only=True)

    class Meta:
        model = Customer
        fields = [
            "id",
            "external_id",
            "email",
            "full_name",
            "phone",
            "country",
            "region",
            "city",
            "acquired_at",
            "is_active",
            "addresses",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class MarketingCampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketingCampaign
        fields = ["id", "name", "channel", "budget", "start_date", "end_date", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]
