import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
import os

print("Loading dataset...")

df = pd.read_csv("dataset/employee_activity_logs.csv")

print(df.head())
print("Total Records:", len(df))

X = df[
    [
        "login_hour",
        "files_downloaded",
        "failed_attempts",
        "download_size_mb",
        "sensitive_access",
    ]
]

print("Training AI model...")

model = IsolationForest(
    n_estimators=100,
    contamination=0.05,
    random_state=42
)

model.fit(X)

print("Saving model...")

joblib.dump(model, "detection/isolation_forest_model.pkl")

print("Model saved:", os.path.exists("detection/isolation_forest_model.pkl"))

print("✅ AI Model Trained Successfully!")