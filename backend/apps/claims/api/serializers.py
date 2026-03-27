from __future__ import annotations

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.claims.models import Claim
from apps.pets.models import Pet


class ReviewedBySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    email = serializers.EmailField()


class ClaimSerializer(serializers.ModelSerializer):
    pet_id = serializers.IntegerField(source="pet.id", read_only=True)
    pet_name = serializers.CharField(source="pet.name", read_only=True)
    owner_email = serializers.EmailField(source="owner.email", read_only=True)
    invoice_url = serializers.FileField(source="invoice", read_only=True)
    reviewed_by = serializers.SerializerMethodField()

    class Meta:
        model = Claim
        fields = (
            "id",
            "pet_id",
            "pet_name",
            "owner_email",
            "invoice_url",
            "invoice_date",
            "date_of_event",
            "amount",
            "status",
            "review_notes",
            "reviewed_at",
            "reviewed_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    @extend_schema_field(ReviewedBySerializer(allow_null=True))
    def get_reviewed_by(self, obj):
        if not obj.reviewed_by:
            return None
        return {
            "id": obj.reviewed_by_id,
            "email": obj.reviewed_by.email,
        }


class ClaimCreateSerializer(serializers.Serializer):
    pet = serializers.PrimaryKeyRelatedField(queryset=Pet.objects.all())
    invoice = serializers.FileField()
    invoice_date = serializers.DateField()
    date_of_event = serializers.DateField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)


class ApproveClaimSerializer(serializers.Serializer):
    review_notes = serializers.CharField(required=False, allow_blank=True, default="")


class RejectClaimSerializer(serializers.Serializer):
    review_notes = serializers.CharField(required=True, allow_blank=False)
