from django.contrib import admin

from apps.pets.models import Pet


@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "species",
        "owner",
        "coverage_start",
        "coverage_end",
        "created_at",
    )
    list_filter = ("species", "coverage_start")
    search_fields = ("name", "owner__email")
    autocomplete_fields = ("owner",)
    readonly_fields = ("coverage_end", "created_at", "updated_at")
