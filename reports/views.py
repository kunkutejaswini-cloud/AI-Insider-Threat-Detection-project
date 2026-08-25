from django.shortcuts import render
import pandas as pd

def reports_page(request):
    data = pd.read_csv("dataset/predicted_employee_risk.csv")

    total = len(data)
    critical = len(data[data["Threat Level"] == "Critical"])
    medium = len(data[data["Threat Level"] == "Medium"])
    low = len(data[data["Threat Level"] == "Low"])

    context = {
        "total": total,
        "critical": critical,
        "medium": medium,
        "low": low,
    }

    return render(request, "reports.html", context)