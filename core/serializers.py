from rest_framework import serializers

from .models import BeneficiaryRecord, Country


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ["code", "name", "slug"]


class BeneficiaryRecordSerializer(serializers.ModelSerializer):
    country = serializers.SlugRelatedField(slug_field="slug", read_only=True)

    class Meta:
        model = BeneficiaryRecord
        fields = [
            "id", "country", "reference", "district",
            "program", "status", "registered_at",
        ]
