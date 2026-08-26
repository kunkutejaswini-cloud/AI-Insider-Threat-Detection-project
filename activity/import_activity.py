import pandas as pd
from datetime import datetime, timedelta

from employees.models import Employee
from activity.models import ActivityLog
from activity.process_activity import process_all_activity


def import_activity():

    # -----------------------------------------
    # Read activity dataset
    # -----------------------------------------

    df = pd.read_csv(
        "dataset/employee_activity_logs.csv"
    )

    # -----------------------------------------
    # Remove existing activity logs
    # -----------------------------------------

    ActivityLog.objects.all().delete()

    created = 0

    # -----------------------------------------
    # Import activity records
    # -----------------------------------------

    for index, row in df.iterrows():

        employee = Employee.objects.filter(
            employee_id=row["employee_id"]
        ).first()

        # Skip unknown employees
        if not employee:
            continue

        # -----------------------------------------
        # Login hour
        # -----------------------------------------

        login_hour = int(
            row["login_hour"]
        )

        # -----------------------------------------
        # Create login datetime
        # -----------------------------------------

        login_time = (
            datetime(
                2026,
                8,
                1
            )
            + timedelta(
                days=index % 30,
                hours=login_hour
            )
        )

        # -----------------------------------------
        # Login status
        # -----------------------------------------

        failed_attempts = int(
            row["failed_attempts"]
        )

        login_status = (
            "Failed"
            if failed_attempts > 0
            else "Success"
        )

        # -----------------------------------------
        # Create ActivityLog
        # -----------------------------------------

        ActivityLog.objects.create(

            employee=employee,

            login_time=login_time,

            logout_time=(
                login_time
                + timedelta(hours=8)
            ),

            ip_address="192.168.1.100",

            location="Office",

            device="Windows PC",

            browser="Chrome",

            login_status=login_status,

            failed_attempts=failed_attempts,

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

    # -----------------------------------------
    # Import completed
    # -----------------------------------------

    print(
        "Activity logs created:",
        created
    )

    # -----------------------------------------
    # Automatic AI risk detection
    # -----------------------------------------

    print(
        "Starting automatic AI risk detection..."
    )

    processed = process_all_activity()

    print(
        "Automatic AI risk detection completed."
    )

    print(
        "Employees risk-analyzed:",
        processed
    )

    return created