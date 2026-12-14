from django.contrib import admin
from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "email",
        "category",
        "created_at",
    )

    search_fields = (
        "name",
        "email",
        "message",
    )

    list_filter = (
        "category",
        "created_at",
    )

    readonly_fields = ("created_at",)

    ordering = ("-created_at",)