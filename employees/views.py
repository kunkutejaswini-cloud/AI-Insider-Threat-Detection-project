from django.shortcuts import render, get_object_or_404, redirect

from .models import Employee


def employee_list(request):
    employees = Employee.objects.all().order_by("-risk_score")

    return render(
        request,
        "employee_list.html",
        {
            "employees": employees
        }
    )


def employee_detail(request, employee_id):
    employee = get_object_or_404(
        Employee,
        employee_id=employee_id
    )

    return render(
        request,
        "employee_detail.html",
        {
            "employee": employee
        }
    )


def employee_add(request):

    if request.method == "POST":

        employee_id = request.POST.get(
            "employee_id",
            ""
        ).strip()

        full_name = request.POST.get(
            "full_name",
            ""
        ).strip()

        department = request.POST.get(
            "department",
            ""
        ).strip()

        role = request.POST.get(
            "role",
            ""
        ).strip()

        status = request.POST.get(
            "status",
            "Active"
        ).strip()

        # Check required fields
        if (
            not employee_id
            or not full_name
            or not department
            or not role
        ):
            return render(
                request,
                "employees/employee_add.html",
                {
                    "error": "Please fill in all required fields.",
                    "employee_id": employee_id,
                    "full_name": full_name,
                    "department": department,
                    "role": role,
                    "status": status,
                }
            )

        # Prevent duplicate employee IDs
        if Employee.objects.filter(
            employee_id=employee_id
        ).exists():

            return render(
                request,
                "employees/employee_add.html",
                {
                    "error": "Employee ID already exists.",
                    "employee_id": employee_id,
                    "full_name": full_name,
                    "department": department,
                    "role": role,
                    "status": status,
                }
            )

        # Create employee
        Employee.objects.create(
            employee_id=employee_id,
            full_name=full_name,
            department=department,
            role=role,
            status=status,
            risk_score=0
        )

        return redirect("employee_list")

    return render(
        request,
        "employee_add.html"
    )