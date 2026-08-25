import pandas as pd

from django.db import transaction

from employees.models import Employee
from alerts.models import Alert


def update_database():

    print("Reading AI prediction file...")

    df = pd.read_csv(
        "dataset/predicted_employee_risk.csv"
    )

    print("Rows found:", len(df))
    print(
        "Unique employees:",
        df["employee_id"].nunique()
    )

    # Make sure Risk Score is numeric
    df["Risk Score"] = pd.to_numeric(
        df["Risk Score"],
        errors="coerce"
    )

    # Remove rows that don't have a valid risk score
    df = df.dropna(
        subset=["Risk Score"]
    )

    # --------------------------------------------------
    # IMPORTANT:
    # The CSV has 10,000 activity records but only
    # 100 employees.
    #
    # Select ONLY the highest-risk record for each
    # employee so every employee gets ONE current alert.
    # --------------------------------------------------

    df = (
        df.sort_values(
            "Risk Score",
            ascending=False
        )
        .drop_duplicates(
            subset=["employee_id"],
            keep="first"
        )
    )

    print(
        "Records selected for alerts:",
        len(df)
    )

    alerts_to_create = []

    with transaction.atomic():

        # Remove all previous alerts
        print("Removing old alerts...")

        Alert.objects.all().delete()

        # Create/update employees and prepare alerts
        for _, row in df.iterrows():

            employee_id = str(
                row["employee_id"]
            ).strip()

            # Create or update employee
            employee, created = (
                Employee.objects.update_or_create(
                    employee_id=employee_id,
                    defaults={
                        "full_name":
                            f"Employee {employee_id}"
                    }
                )
            )

            # ------------------------------------------
            # Read AI prediction values
            # ------------------------------------------

            risk_score = float(
                row["Risk Score"]
            )

            threat_level = str(
                row["Threat Level"]
            ).strip()

            login_hour = int(
                row["login_hour"]
            )

            files_downloaded = int(
                row["files_downloaded"]
            )

            failed_attempts = int(
                row["failed_attempts"]
            )

            download_size_mb = float(
                row["download_size_mb"]
            )

            sensitive_access = bool(
                int(row["sensitive_access"])
            )

            # ------------------------------------------
            # Build AI explanation
            # ------------------------------------------

            reasons = []

            if files_downloaded >= 7:
                reasons.append(
                    f"High file downloads "
                    f"({files_downloaded})"
                )

            if failed_attempts >= 2:
                reasons.append(
                    f"Multiple failed login attempts "
                    f"({failed_attempts})"
                )

            if download_size_mb >= 100:
                reasons.append(
                    f"Large download size "
                    f"({download_size_mb:.2f} MB)"
                )

            if sensitive_access:
                reasons.append(
                    "Sensitive file access detected"
                )

            if login_hour < 7 or login_hour >= 22:
                reasons.append(
                    f"Unusual login hour "
                    f"({login_hour}:00)"
                )

            if not reasons:
                reasons.append(
                    "AI detected an unusual "
                    "activity pattern"
                )

            reason = (
                f"AI detected {threat_level} risk. "
                f"Risk score: {risk_score:.2f}. "
                + ". ".join(reasons)
                + "."
            )

            # ------------------------------------------
            # Prepare ONE alert for this employee
            # ------------------------------------------

            alerts_to_create.append(
                Alert(
                    employee=employee,
                    risk_score=risk_score,
                    severity=threat_level,

                    login_hour=login_hour,

                    files_downloaded=
                        files_downloaded,

                    failed_attempts=
                        failed_attempts,

                    download_size_mb=
                        download_size_mb,

                    sensitive_access=
                        sensitive_access,

                    reason=reason
                )
            )

        print(
            "Prepared alerts:",
            len(alerts_to_create)
        )

        # Insert alerts
        Alert.objects.bulk_create(
            alerts_to_create,
            batch_size=100
        )

    print(
        "Employees updated:",
        Employee.objects.count()
    )

    print(
        "Alerts created:",
        Alert.objects.count()
    )