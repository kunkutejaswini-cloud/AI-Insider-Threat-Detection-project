from django.contrib import admin
from .models import Employee

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id",
        "full_name",
        "email",
        "department",
        "role",
        "risk_score",
        "status",
    )

    list_filter = ("department", "role", "status")
    search_fields = ("employee_id", "full_name", "email")