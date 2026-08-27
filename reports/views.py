from django.shortcuts import render
import pandas as pd
import json
from django.db.models import Count
from accounts.models import SystemAuditLog

def reports_page(request):
    # 1. Your existing synthetic AI threat logic
    try:
        data = pd.read_csv("dataset/predicted_employee_risk.csv")
        total = len(data)
        critical = len(data[data["Threat Level"] == "Critical"])
        medium = len(data[data["Threat Level"] == "Medium"])
        low = len(data[data["Threat Level"] == "Low"])
    except FileNotFoundError:
        total, critical, medium, low = 0, 0, 0, 0

    # 2. NEW LOGIC: Aggregate the System Audit Logs for the chart
    audit_stats = SystemAuditLog.objects.values('status').annotate(count=Count('id'))
    
    # Format the data for Chart.js
    chart_labels = []
    chart_data = []
    for stat in audit_stats:
        chart_labels.append(stat['status'])
        chart_data.append(stat['count'])

    context = {
        # AI Threat Data
        "total": total,
        "critical": critical,
        "medium": medium,
        "low": low,
        
        # Chart.js Data (Converted to JSON for JavaScript)
        "chart_labels": json.dumps(chart_labels),
        "chart_data": json.dumps(chart_data),
    }

    return render(request, "reports.html", context)