import pandas as pd
import joblib


# --------------------------------------------------
# Load trained Isolation Forest model
# --------------------------------------------------

model = joblib.load(
    "detection/isolation_forest_model.pkl"
)


# --------------------------------------------------
# Load employee activity dataset
# --------------------------------------------------

df = pd.read_csv(
    "dataset/employee_activity_logs.csv"
)


# --------------------------------------------------
# Features used by the AI model
# --------------------------------------------------

features = [
    "login_hour",
    "files_downloaded",
    "failed_attempts",
    "download_size_mb",
    "sensitive_access",
]

X = df[features]


# --------------------------------------------------
# AI prediction
# --------------------------------------------------

predictions = model.predict(X)


# --------------------------------------------------
# Isolation Forest anomaly scores
#
# Lower decision_function score =
# more suspicious/anomalous.
# --------------------------------------------------

scores = model.decision_function(X)


# --------------------------------------------------
# Convert anomaly score to 0-100 Risk Score
#
# We normalize the scores within the dataset
# instead of assuming decision_function is 0-1.
# --------------------------------------------------

min_score = scores.min()
max_score = scores.max()

if max_score == min_score:

    risk_scores = pd.Series(
        50.0,
        index=df.index
    )

else:

    risk_scores = (
        (max_score - scores)
        / (max_score - min_score)
    ) * 100


# --------------------------------------------------
# Limit risk score between 0 and 100
# --------------------------------------------------

risk_scores = risk_scores.clip(
    0,
    100
)


df["Risk Score"] = (
    risk_scores.round(2)
)


# --------------------------------------------------
# Threat level
# --------------------------------------------------

def threat_level(score):

    if score >= 80:
        return "Critical"

    elif score >= 50:
        return "Medium"

    else:
        return "Low"


df["Threat Level"] = (
    df["Risk Score"]
    .apply(threat_level)
)


# --------------------------------------------------
# Display prediction results
# --------------------------------------------------

print("\nSample predictions:")

print(
    df[
        [
            "employee_id",
            "Risk Score",
            "Threat Level"
        ]
    ].head(20)
)


# --------------------------------------------------
# Display overall distribution
# --------------------------------------------------

print("\nThreat Level Distribution:")

print(
    df["Threat Level"].value_counts()
)


# --------------------------------------------------
# Display risk statistics
# --------------------------------------------------

print("\nRisk Score Statistics:")

print(
    df["Risk Score"].describe()
)


# --------------------------------------------------
# Save prediction file
# --------------------------------------------------

df.to_csv(
    "dataset/predicted_employee_risk.csv",
    index=False
)


print(
    "\nRisk prediction completed!"
)

print(
    "File saved as "
    "dataset/predicted_employee_risk.csv"
)