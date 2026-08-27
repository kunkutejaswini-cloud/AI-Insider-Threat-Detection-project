from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from employees.models import Employee
from alerts.models import Alert

@login_required(login_url='/admin/login/')
def dashboard(request):

    # -----------------------------------------
    # Total employees
    # -----------------------------------------

    total_employees = Employee.objects.count()

    # -----------------------------------------
    # Risk levels
    # Count all current alerts regardless of
    # whether they have been resolved.
    # -----------------------------------------

    critical_alerts = Alert.objects.filter(
        severity="Critical"
    ).count()

    medium_risk = Alert.objects.filter(
        severity="Medium"
    ).count()

    low_risk = Alert.objects.filter(
        severity="Low"
    ).count()

    # -----------------------------------------
    # Recent alerts
    # -----------------------------------------

    recent_alerts = (
        Alert.objects
        .select_related("employee")
        .order_by("-created_at")[:10]
    )

    # -----------------------------------------
    # Context
    # -----------------------------------------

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