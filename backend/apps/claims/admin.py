from django.contrib import admin

from apps.claims.models import Claim


@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "pet",
        "owner",
        "status",
        "amount",
        "invoice_date",
        "reviewed_by",
        "created_at",
    )
    list_select_related = ("owner", "pet", "reviewed_by")
    list_filter = ("status", "invoice_date", "created_at")
    search_fields = ("pet__name", "owner__email", "invoice_sha256")
    autocomplete_fields = ("owner", "pet", "reviewed_by")
    readonly_fields = (
        "invoice_sha256",
        "invoice_original_name",
        "invoice_mime_type",
        "invoice_size_bytes",
        "created_at",
        "updated_at",
        "processing_started_at",
        "processing_completed_at",
        "reviewed_at",
    )
