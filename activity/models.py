from django.db import models
from employees.models import Employee

class ActivityLog(models.Model):

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE
    )

    login_time = models.DateTimeField()
    logout_time = models.DateTimeField(null=True, blank=True)

    ip_address = models.GenericIPAddressField()

    location = models.CharField(max_length=100)

    device = models.CharField(max_length=100)

    browser = models.CharField(max_length=100)

    login_status = models.CharField(
        max_length=20,
        choices=[
            ('Success', 'Success'),
            ('Failed', 'Failed'),
        ]
    )

    failed_attempts = models.IntegerField(default=0)

    files_accessed = models.IntegerField(default=0)

    files_downloaded = models.IntegerField(default=0)

    download_size_mb = models.FloatField(default=0)

    sensitive_file_access = models.BooleanField(default=False)

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.full_name} - {self.login_time}"