from django.db import models
from employees.models import Employee


class Alert(models.Model):

    SEVERITY_CHOICES = [
        ("Low", "Low"),
        ("Medium", "Medium"),
        ("Critical", "Critical"),
    ]

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE
    )

    risk_score = models.FloatField()

    severity = models.CharField(
        max_length=20,
        choices=SEVERITY_CHOICES
    )

    # AI activity features
    login_hour = models.IntegerField(default=0)

    files_downloaded = models.IntegerField(default=0)

    failed_attempts = models.IntegerField(default=0)

    download_size_mb = models.FloatField(default=0)

    sensitive_access = models.BooleanField(default=False)

    # AI explanation
    reason = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    is_resolved = models.BooleanField(
        default=False
    )

    def __str__(self):
        return f"{self.employee.full_name} - {self.severity}"