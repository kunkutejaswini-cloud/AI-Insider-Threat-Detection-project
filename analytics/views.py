from django.shortcuts import render
from django.db.models import Avg, Max, Count, Q

from employees.models import Employee
from alerts.models import Alert
from activity.models import ActivityLog


def analytics_dashboard(request):

    # -----------------------------
    # Risk statistics
    # -----------------------------

    risk_stats = Alert.objects.aggregate(
        average_risk=Avg("risk_score"),
        highest_risk=Max("risk_score"),
    )

    average_risk = risk_stats["average_risk"] or 0
    highest_risk = risk_stats["highest_risk"] or 0

    # -----------------------------
    # Activity statistics
    # -----------------------------

    total_activity = ActivityLog.objects.count()

    failed_logins = ActivityLog.objects.filter(
        login_status="Failed"
    ).count()

    sensitive_access = ActivityLog.objects.filter(
        sensitive_file_access=True
    ).count()

    suspicious_activity = ActivityLog.objects.filter(
        Q(failed_attempts__gte=2)
        | Q(files_downloaded__gte=7)
        | Q(download_size_mb__gte=100)
        | Q(sensitive_file_access=True)
    ).count()

    # -----------------------------
    # Open critical alerts
    # -----------------------------

    open_critical_alerts = Alert.objects.filter(
        severity="Critical",
        is_resolved=False
    ).count()

    # -----------------------------
    # Highest-risk employees
    # -----------------------------

    highest_risk_employees = (
        Employee.objects
        .filter(alert__isnull=False)
        .annotate(
            employee_risk=Max("alert__risk_score"),
            alert_count=Count("alert")
        )
        .order_by("-employee_risk")[:10]
    )

    # -----------------------------
    # Template context
    # -----------------------------

    context = {
        "average_risk": round(average_risk, 2),
        "highest_risk": round(highest_risk, 2),
        "failed_logins": failed_logins,
        "sensitive_access": sensitive_access,
        "total_activity": total_activity,
        "suspicious_activity": suspicious_activity,
        "open_critical_alerts": open_critical_alerts,
        "highest_risk_employees": highest_risk_employees,
    }

    return render(
        request,
        "analytics.html",
        context
    )