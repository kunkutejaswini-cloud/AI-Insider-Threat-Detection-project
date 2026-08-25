import pandas as pd
import matplotlib.pyplot as plt
import os

from django.conf import settings
from django.shortcuts import render


def prediction_page(request):
    data = pd.read_csv("dataset/predicted_employee_risk.csv")

    data = data.rename(columns={
        "Risk Score": "risk_score",
        "Threat Level": "threat_level"
    })

    # Count threat levels
    threat_counts = data["threat_level"].value_counts()

    # Save chart
    plt.figure(figsize=(6,4))
    threat_counts.plot(kind="bar")
    plt.title("Employee Threat Levels")
    plt.xlabel("Threat Level")
    plt.ylabel("Employees")

    chart_path = os.path.join(
        settings.BASE_DIR,
        "static",
        "images",
        "threat_chart.png"
    )

    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()

    records = data.to_dict("records")

    return render(
        request,
        "prediction.html",
        {
            "records": records,
            "chart": "images/threat_chart.png",
        },
    )