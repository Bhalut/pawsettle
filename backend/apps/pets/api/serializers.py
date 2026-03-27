from __future__ import annotations

from datetime import date

from rest_framework import serializers

from apps.pets.models import Pet


class PetSerializer(serializers.ModelSerializer):
    owner_email = serializers.EmailField(source="owner.email", read_only=True)

    class Meta:
        model = Pet
        fields = (
            "id",
            "owner_email",
            "name",
            "species",
            "birth_date",
            "coverage_start",
            "coverage_end",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "owner_email", "coverage_end", "created_at", "updated_at")

    def validate_birth_date(self, value):
        if value > date.today():
            raise serializers.ValidationError("Birth date cannot be in the future.")
        return value

    def validate_coverage_start(self, value):
        if value < date.today():
            raise serializers.ValidationError("Coverage start date cannot be in the past.")
        return value
