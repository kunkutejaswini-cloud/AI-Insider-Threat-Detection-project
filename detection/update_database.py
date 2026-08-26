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

    # --------------------------------------------------
    # Clean data
    # --------------------------------------------------

    df["employee_id"] = (
        df["employee_id"]
        .astype(str)
        .str.strip()
    )

    df["Risk Score"] = pd.to_numeric(
        df["Risk Score"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["Risk Score"]
    )

    # --------------------------------------------------
    # IMPORTANT
    #
    # Select the record with the HIGHEST numerical
    # Risk Score for each employee.
    # --------------------------------------------------

    df = (
        df.sort_values(
            ["employee_id", "Risk Score"],
            ascending=[True, False]
        )
        .drop_duplicates(
            subset=["employee_id"],
            keep="first"
        )
        .copy()
    )

    print(
        "Unique employees selected:",
        df["employee_id"].nunique()
    )

    print("\nSelected employee risk distribution:")

    print(
        df["Threat Level"].value_counts()
    )

    print("\nSelected risk statistics:")

    print(
        df["Risk Score"].describe()
    )

    # --------------------------------------------------
    # Prepare alerts
    # --------------------------------------------------

    alerts_to_create = []

    with transaction.atomic():

        print("\nRemoving old alerts...")

        Alert.objects.all().delete()

        # ----------------------------------------------
        # Create/update employees and alerts
        # ----------------------------------------------

        for _, row in df.iterrows():

            employee_id = str(
                row["employee_id"]
            ).strip()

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
            # Values from AI prediction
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

            # Handle sensitive_access safely
            sensitive_value = row[
                "sensitive_access"
            ]

            if isinstance(
                sensitive_value,
                str
            ):

                sensitive_access = (
                    sensitive_value.strip().lower()
                    in [
                        "1",
                        "true",
                        "yes"
                    ]
                )

            else:

                sensitive_access = bool(
                    sensitive_value
                )

            # ------------------------------------------
            # Build explanation
            # ------------------------------------------

            reasons = []

            if files_downloaded >= 10:

                reasons.append(
                    f"High file downloads "
                    f"({files_downloaded})"
                )

            elif files_downloaded >= 7:

                reasons.append(
                    f"Elevated file downloads "
                    f"({files_downloaded})"
                )

            if failed_attempts >= 5:

                reasons.append(
                    f"Multiple failed login attempts "
                    f"({failed_attempts})"
                )

            elif failed_attempts >= 2:

                reasons.append(
                    f"Repeated failed login attempts "
                    f"({failed_attempts})"
                )

            if download_size_mb >= 500:

                reasons.append(
                    f"Very large download "
                    f"({download_size_mb:.2f} MB)"
                )

            elif download_size_mb >= 100:

                reasons.append(
                    f"Large download "
                    f"({download_size_mb:.2f} MB)"
                )

            if sensitive_access:

                reasons.append(
                    "Sensitive file access detected"
                )

            if login_hour < 6 or login_hour >= 22:

                reasons.append(
                    f"Unusual login hour "
                    f"({login_hour}:00)"
                )

            if not reasons:

                reasons.append(
                    "No significant suspicious "
                    "activity detected."
                )

            reason = (
                f"AI detected {threat_level} risk. "
                f"Risk score: {risk_score:.2f}. "
                + ". ".join(reasons)
            )

            # ------------------------------------------
            # Create alert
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
            "\nPrepared alerts:",
            len(alerts_to_create)
        )

        # ----------------------------------------------
        # Insert all alerts
        # ----------------------------------------------

        Alert.objects.bulk_create(
            alerts_to_create,
            batch_size=100
        )

    # --------------------------------------------------
    # Final information
    # --------------------------------------------------

    print(
        "\nEmployees in database:",
        Employee.objects.count()
    )

    print(
        "Alerts created:",
        Alert.objects.count()
    )

    print("\nFinal Risk Distribution:")

    print(
        Alert.objects.values(
            "severity"
        ).order_by(
            "severity"
        )
    )

    print(
        "\nDatabase update completed successfully!"
    )