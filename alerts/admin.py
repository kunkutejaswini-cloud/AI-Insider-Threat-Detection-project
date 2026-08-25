from django.contrib import admin
from .models import Alert

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = (
        "employee",
        "risk_score",
        "severity",
        "created_at",
        "is_resolved",
    )

    list_filter = ("severity", "is_resolved")
    search_fields = ("employee__full_name",)