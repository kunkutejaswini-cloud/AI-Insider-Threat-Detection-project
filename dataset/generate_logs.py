import pandas as pd
import numpy as np
from faker import Faker
import random

fake = Faker()

records = []

employees = [f"EMP{str(i).zfill(3)}" for i in range(1, 101)]

for _ in range(10000):

    employee = random.choice(employees)

    login_hour = random.randint(8, 18)

    files_downloaded = random.randint(0, 10)

    failed_attempts = random.randint(0, 2)

    download_size = round(random.uniform(0, 200), 2)

    sensitive_access = random.choice([0, 0, 0, 1])

    anomaly = 0

    # Simulate suspicious behaviour
    if random.random() < 0.05:
        login_hour = random.randint(0, 5)
        files_downloaded = random.randint(50, 200)
        failed_attempts = random.randint(5, 10)
        download_size = round(random.uniform(500, 3000), 2)
        sensitive_access = 1
        anomaly = 1

    records.append({
        "employee_id": employee,
        "login_hour": login_hour,
        "files_downloaded": files_downloaded,
        "failed_attempts": failed_attempts,
        "download_size_mb": download_size,
        "sensitive_access": sensitive_access,
        "anomaly": anomaly
    })

df = pd.DataFrame(records)

df.to_csv("dataset/employee_activity_logs.csv", index=False)

print("Dataset generated successfully!")
print(df.head())