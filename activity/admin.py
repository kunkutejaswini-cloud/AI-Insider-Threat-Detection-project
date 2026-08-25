from django.contrib import admin
from .models import ActivityLog

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = (
        "employee",
        "login_time",
        "ip_address",
        "location",
        "login_status",
        "files_downloaded",
        "download_size_mb",
    )

    list_filter = ("login_status", "location")
    search_fields = ("employee__full_name", "ip_address")