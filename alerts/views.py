from django.shortcuts import render, get_object_or_404, redirect

from .models import Alert


def alert_list(request):

    alerts = Alert.objects.select_related(
        "employee"
    ).order_by("-created_at")

    return render(
        request,
        "alerts.html",
        {
            "alerts": alerts
        }
    )


def alert_detail(request, alert_id):

    alert = get_object_or_404(
        Alert.objects.select_related("employee"),
        id=alert_id
    )

    return render(
        request,
        "alerts.html",
        {
            "alert": alert
        }
    )


def resolve_alert(request, alert_id):

    alert = get_object_or_404(
        Alert,
        id=alert_id
    )

    if request.method == "POST":

        alert.is_resolved = True
        alert.save(update_fields=["is_resolved"])

    return redirect(
        "alert_detail",
        alert_id=alert.id
    )