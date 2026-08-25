from django.core.paginator import Paginator
from django.shortcuts import render

from .models import ActivityLog


def activity_logs(request):

    logs = ActivityLog.objects.select_related(
        "employee"
    ).order_by("-login_time")

    # -----------------------------------------
    # Search employee
    # -----------------------------------------

    search = request.GET.get(
        "search",
        ""
    ).strip()

    if search:
        logs = logs.filter(
            employee__full_name__icontains=search
        ) | logs.filter(
            employee__employee_id__icontains=search
        )

    # -----------------------------------------
    # Login status filter
    # -----------------------------------------

    status = request.GET.get(
        "status",
        ""
    ).strip()

    if status in ["Success", "Failed"]:
        logs = logs.filter(
            login_status=status
        )

    # -----------------------------------------
    # Suspicious activity filter
    # -----------------------------------------

    suspicious = request.GET.get(
        "suspicious",
        ""
    ).strip()

    if suspicious == "yes":

        from django.db.models import Q

        logs = logs.filter(
            Q(failed_attempts__gte=2)
            | Q(files_downloaded__gte=7)
            | Q(download_size_mb__gte=100)
            | Q(sensitive_file_access=True)
        )

    # -----------------------------------------
    # Pagination
    # -----------------------------------------

    paginator = Paginator(
        logs,
        25
    )

    page_number = request.GET.get(
        "page"
    )

    page_obj = paginator.get_page(
        page_number
    )

    return render(
        request,
        "activity_logs.html",
        {
            "page_obj": page_obj,
            "search": search,
            "status": status,
            "suspicious": suspicious,
        }
    )