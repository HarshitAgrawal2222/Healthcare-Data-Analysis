"""
generate_raw_data.py
---------------------
Generates a synthetic, realistic RAW hospital operations dataset (600 records)
with deliberate data-quality issues (missing values, inconsistent casing,
mixed date formats, stray whitespace) so that the cleaning/feature-engineering
step in clean_data.py has real work to do.

This is synthetic data created for portfolio/demo purposes — no real patient
data is used anywhere in this project.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N = 600

departments = ["Cardiology", "Orthopedics", "Neurology", "Pediatrics",
               "Oncology", "General Medicine", "Emergency", "Gynecology"]

diagnoses_by_dept = {
    "Cardiology": ["Hypertension", "Coronary Artery Disease", "Arrhythmia", "Heart Failure"],
    "Orthopedics": ["Fracture", "Osteoarthritis", "Ligament Tear", "Spinal Injury"],
    "Neurology": ["Migraine", "Epilepsy", "Stroke", "Parkinson's Disease"],
    "Pediatrics": ["Viral Fever", "Asthma", "Malnutrition", "Bronchitis"],
    "Oncology": ["Breast Cancer", "Lung Cancer", "Leukemia", "Lymphoma"],
    "General Medicine": ["Diabetes", "Typhoid", "Pneumonia", "Anemia"],
    "Emergency": ["Trauma", "Poisoning", "Burn Injury", "Cardiac Arrest"],
    "Gynecology": ["Pregnancy Complication", "PCOS", "Fibroids", "Infection"],
}

treatments = ["Medication", "Surgery", "Physiotherapy", "Observation",
              "Chemotherapy", "Dialysis", "ICU Care", "Minor Procedure"]

outcomes = ["Recovered", "Improved", "Referred", "Deceased", "Discharged"]
genders = ["Male", "Female", "Other"]
doctors = [f"Dr. {n}" for n in [
    "Sharma", "Verma", "Iyer", "Khan", "Reddy", "Gupta", "Nair", "Singh",
    "Mehta", "Joshi", "Das", "Kapoor"
]]

rows = []
start_date = datetime(2024, 1, 1)

for i in range(1, N + 1):
    dept = np.random.choice(departments)
    diagnosis = np.random.choice(diagnoses_by_dept[dept])
    admit_offset = np.random.randint(0, 600)
    admit_date = start_date + timedelta(days=admit_offset)
    los = max(0, int(np.random.exponential(scale=4)))  # length of stay, right-skewed
    discharge_date = admit_date + timedelta(days=los)
    age = int(np.clip(np.random.normal(45, 20), 0, 95))
    cost = round(max(500, np.random.normal(15000, 8000)) + los * 1200, 2)

    # introduce inconsistent date formats to simulate messy source systems
    if i % 5 == 0:
        admit_str = admit_date.strftime("%d-%m-%Y")
    elif i % 5 == 1:
        admit_str = admit_date.strftime("%Y/%m/%d")
    else:
        admit_str = admit_date.strftime("%Y-%m-%d")

    discharge_str = discharge_date.strftime("%Y-%m-%d") if np.random.rand() > 0.05 else None

    gender = np.random.choice(genders, p=[0.48, 0.48, 0.04])
    # inconsistent casing / stray whitespace to simulate messy entry
    if np.random.rand() < 0.2:
        gender_raw = f" {gender.upper()} "
    else:
        gender_raw = gender

    dept_raw = dept if np.random.rand() > 0.1 else dept.lower()

    row = {
        "PatientID": f"P{1000+i}",
        "Age": age if np.random.rand() > 0.03 else None,          # ~3% missing
        "Gender": gender_raw,
        "Department": dept_raw,
        "Diagnosis": diagnosis,
        "Treatment": np.random.choice(treatments),
        "AdmissionDate": admit_str,
        "DischargeDate": discharge_str,                           # some nulls (still admitted)
        "AttendingDoctor": np.random.choice(doctors),
        "TreatmentCost": cost if np.random.rand() > 0.02 else None,  # ~2% missing
        "Outcome": np.random.choice(outcomes, p=[0.45, 0.25, 0.12, 0.06, 0.12]),
        "Readmitted": np.random.choice(["Yes", "No", ""], p=[0.12, 0.83, 0.05]),
    }
    rows.append(row)

df = pd.DataFrame(rows)
df.to_csv("raw_hospital_data.csv", index=False)
print(f"Generated {len(df)} raw records -> raw_hospital_data.csv")
print(df.isna().sum())
