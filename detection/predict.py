import pandas as pd
import joblib

# Load trained model
model = joblib.load("detection/isolation_forest_model.pkl")

# Load dataset
df = pd.read_csv("dataset/employee_activity_logs.csv")

# Features used for prediction
X = df[
    [
        "login_hour",
        "files_downloaded",
        "failed_attempts",
        "download_size_mb",
        "sensitive_access",
    ]
]

# AI prediction
predictions = model.predict(X)

# Anomaly scores
scores = model.decision_function(X)

# Convert to Risk Score (0–100)
risk_scores = (1 - scores) * 100

# Limit scores between 0 and 100
risk_scores = risk_scores.clip(0, 100)

# Save results
df["Risk Score"] = risk_scores.round(2)

# Threat Level
def threat_level(score):
    if score >= 80:
        return "Critical"
    elif score >= 50:
        return "Medium"
    else:
        return "Low"

df["Threat Level"] = df["Risk Score"].apply(threat_level)

print(df[[
    "employee_id",
    "Risk Score",
    "Threat Level"
]].head(20))

# Save output
df.to_csv(
    "dataset/predicted_employee_risk.csv",
    index=False
)

print("\n✅ Risk prediction completed!")
print("File saved as dataset/predicted_employee_risk.csv")