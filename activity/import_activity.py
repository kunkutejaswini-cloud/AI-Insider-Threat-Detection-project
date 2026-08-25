import pandas as pd
from datetime import datetime, timedelta

from employees.models import Employee
from activity.models import ActivityLog


def import_activity():

    df = pd.read_csv(
        "dataset/employee_activity_logs.csv"
    )

    # Remove existing activity logs
    ActivityLog.objects.all().delete()

    created = 0

    for index, row in df.iterrows():

        employee = Employee.objects.filter(
            employee_id=row["employee_id"]
        ).first()

        if not employee:
            continue

        # Convert login hour into a datetime
        login_hour = int(row["login_hour"])

        login_time = datetime(
            2026,
            8,
            1
        ) + timedelta(
            days=index % 30,
            hours=login_hour
        )

        ActivityLog.objects.create(

            employee=employee,

            login_time=login_time,

            logout_time=login_time + timedelta(hours=8),

            ip_address="192.168.1.100",

            location="Office",

            device="Windows PC",

            browser="Chrome",

            login_status="Failed"
            if int(row["failed_attempts"]) > 0
            else "Success",

            failed_attempts=int(
                row["failed_attempts"]
            ),

            files_accessed=int(
                row["files_downloaded"]
            ),

            files_downloaded=int(
                row["files_downloaded"]
            ),

            download_size_mb=float(
                row["download_size_mb"]
            ),

            sensitive_file_access=bool(
                row["sensitive_access"]
            )
        )

        created += 1

    print("Activity logs created:", created)