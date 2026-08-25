from django.shortcuts import render
from employees.models import Employee
from alerts.models import Alert


def dashboard(request):

    total_employees = Employee.objects.count()

    critical_alerts = Alert.objects.filter(
        severity="Critical",
        is_resolved=False
    ).count()

    medium_risk = Alert.objects.filter(
        severity="Medium",
        is_resolved=False
    ).count()

    low_risk = Alert.objects.filter(
        severity="Low",
        is_resolved=False
    ).count()

    recent_alerts = Alert.objects.select_related(
        "employee"
    ).order_by("-created_at")[:10]

    context = {
        "total_employees": total_employees,
        "critical_alerts": critical_alerts,
        "medium_risk": medium_risk,
        "low_risk": low_risk,
        "recent_alerts": recent_alerts,
    }

    return render(
        request,
        "dashboard.html",
        context
    )