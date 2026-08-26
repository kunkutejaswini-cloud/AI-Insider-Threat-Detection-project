from alerts.models import Alert
from .models import ActivityLog


def calculate_risk_score(
    login_hour,
    files_downloaded,
    failed_attempts,
    download_size_mb,
    sensitive_access
):
    score = 0
    reasons = []

    # -----------------------------
    # Unusual login time
    # -----------------------------

    if login_hour < 6 or login_hour >= 22:
        score += 20
        reasons.append(
            f"Unusual login hour ({login_hour}:00)"
        )

    # -----------------------------
    # File downloads
    # -----------------------------

    if files_downloaded >= 10:
        score += 25
        reasons.append(
            f"High file downloads ({files_downloaded})"
        )

    elif files_downloaded >= 7:
        score += 15
        reasons.append(
            f"Elevated file downloads ({files_downloaded})"
        )

    # -----------------------------
    # Failed login attempts
    # -----------------------------

    if failed_attempts >= 5:
        score += 25
        reasons.append(
            f"Multiple failed login attempts ({failed_attempts})"
        )

    elif failed_attempts >= 2:
        score += 15
        reasons.append(
            f"Repeated failed login attempts ({failed_attempts})"
        )

    # -----------------------------
    # Download size
    # -----------------------------

    if download_size_mb >= 500:
        score += 20
        reasons.append(
            f"Very large download ({download_size_mb:.2f} MB)"
        )

    elif download_size_mb >= 100:
        score += 10
        reasons.append(
            f"Large download ({download_size_mb:.2f} MB)"
        )

    # -----------------------------
    # Sensitive file access
    # -----------------------------

    if sensitive_access:
        score += 25
        reasons.append(
            "Sensitive file access detected"
        )

    # Maximum score
    score = min(score, 100)

    # -----------------------------
    # Severity
    # -----------------------------

    if score >= 70:
        severity = "Critical"

    elif score >= 40:
        severity = "Medium"

    else:
        severity = "Low"

    # -----------------------------
    # Explanation
    # -----------------------------

    if reasons:
        reason = ". ".join(reasons) + "."

    else:
        reason = (
            "No significant suspicious activity detected."
        )

    return score, severity, reason


def process_all_activity():

    print("Starting AI risk analysis...")

    # Get all activities in one query
    activities = list(
        ActivityLog.objects
        .select_related("employee")
        .order_by("login_time")
    )

    print(
        f"Activity records found: {len(activities)}"
    )

    # -----------------------------------------
    # Keep only the latest activity
    # for each employee
    # -----------------------------------------

    latest_activity = {}

    for activity in activities:

        employee_id = activity.employee_id

        latest_activity[employee_id] = activity

    print(
        f"Employees to analyze: {len(latest_activity)}"
    )

    # -----------------------------------------
    # Process only latest activity per employee
    # -----------------------------------------

    processed = 0

    for employee_id, activity in latest_activity.items():

        login_hour = activity.login_time.hour

        # Calculate risk
        risk_score, severity, reason = calculate_risk_score(

            login_hour=login_hour,

            files_downloaded=activity.files_downloaded,

            failed_attempts=activity.failed_attempts,

            download_size_mb=activity.download_size_mb,

            sensitive_access=activity.sensitive_file_access
        )

        full_reason = (
            f"AI detected {severity} risk. "
            f"Risk score: {risk_score:.2f}. "
            f"{reason}"
        )

        # -----------------------------------------
        # Find existing alert for employee
        # -----------------------------------------

        alert = (
            Alert.objects
            .filter(employee_id=employee_id)
            .order_by("-created_at")
            .first()
        )

        if alert:

            alert.risk_score = risk_score
            alert.severity = severity
            alert.login_hour = login_hour

            alert.files_downloaded = (
                activity.files_downloaded
            )

            alert.failed_attempts = (
                activity.failed_attempts
            )

            alert.download_size_mb = (
                activity.download_size_mb
            )

            alert.sensitive_access = (
                activity.sensitive_file_access
            )

            alert.reason = full_reason

            alert.save(
                update_fields=[
                    "risk_score",
                    "severity",
                    "login_hour",
                    "files_downloaded",
                    "failed_attempts",
                    "download_size_mb",
                    "sensitive_access",
                    "reason",
                ]
            )

        else:

            Alert.objects.create(

                employee_id=employee_id,

                risk_score=risk_score,

                severity=severity,

                login_hour=login_hour,

                files_downloaded=(
                    activity.files_downloaded
                ),

                failed_attempts=(
                    activity.failed_attempts
                ),

                download_size_mb=(
                    activity.download_size_mb
                ),

                sensitive_access=(
                    activity.sensitive_file_access
                ),

                reason=full_reason
            )

        processed += 1

    print(
        "AI risk analysis completed."
    )

    print(
        f"Employees processed: {processed}"
    )

    return processed