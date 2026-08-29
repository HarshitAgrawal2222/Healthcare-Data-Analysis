"""
clean_data.py
-------------
Cleans and transforms the raw hospital operations dataset:
  1. Standardizes inconsistent text fields (casing, whitespace)
  2. Parses mixed-format date columns into a single datetime type
  3. Handles missing values (median/mode imputation with documented rationale)
  4. Engineers new features used by the SQL KPIs and Power BI dashboard

Output: cleaned_hospital_data.csv (this is the file loaded into Power BI / SQL)
"""

import numpy as np
import pandas as pd

RAW_PATH = "raw_hospital_data.csv"
OUT_PATH = "cleaned_hospital_data.csv"

df = pd.read_csv(RAW_PATH)
print(f"Loaded {len(df)} raw rows")

# ---------------------------------------------------------------
# 1. Standardize text fields
# ---------------------------------------------------------------
df["Gender"] = df["Gender"].str.strip().str.title()
df["Department"] = df["Department"].str.strip().str.title()
df["Diagnosis"] = df["Diagnosis"].str.strip()
df["Treatment"] = df["Treatment"].str.strip()
df["Outcome"] = df["Outcome"].str.strip()

# Readmitted: blank strings -> "No" (most common / safest default for a Yes/No flag)
df["Readmitted"] = df["Readmitted"].replace("", np.nan).fillna("No")
df["ReadmittedFlag"] = (df["Readmitted"] == "Yes").astype(int)

# ---------------------------------------------------------------
# 2. Parse mixed-format dates
# ---------------------------------------------------------------
def parse_mixed_date(val):
    if pd.isna(val):
        return pd.NaT
    for fmt in ("%d-%m-%Y", "%Y/%m/%d", "%Y-%m-%d"):
        try:
            return pd.to_datetime(val, format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.to_datetime(val, errors="coerce")  # last-resort fallback

df["AdmissionDate"] = df["AdmissionDate"].apply(parse_mixed_date)
df["DischargeDate"] = df["DischargeDate"].apply(parse_mixed_date)

# ---------------------------------------------------------------
# 3. Handle missing values (documented, defensible choices)
# ---------------------------------------------------------------
# Age: ~3% missing -> impute with department-level median (more accurate
# than a global median since age distribution varies a lot by department,
# e.g. Pediatrics vs Oncology)
df["Age"] = df.groupby("Department")["Age"].transform(
    lambda s: s.fillna(s.median())
)
df["Age"] = df["Age"].round().astype(int)

# TreatmentCost: ~2% missing -> impute with department + treatment level median
df["TreatmentCost"] = df.groupby(["Department", "Treatment"])["TreatmentCost"].transform(
    lambda s: s.fillna(s.median())
)
df["TreatmentCost"] = df["TreatmentCost"].fillna(df["TreatmentCost"].median())  # safety net
df["TreatmentCost"] = df["TreatmentCost"].round(2)

# DischargeDate: missing = patient still admitted as of data snapshot.
# Keep as NaT (do NOT impute a fake discharge date), but flag it explicitly
# so it's handled correctly downstream instead of silently becoming a null.
df["StillAdmitted"] = df["DischargeDate"].isna().astype(int)

# ---------------------------------------------------------------
# 4. Feature engineering
# ---------------------------------------------------------------
snapshot_date = pd.Timestamp("2025-09-01")  # "today" for the dataset's purposes

df["LengthOfStayDays"] = (
    df["DischargeDate"].fillna(snapshot_date) - df["AdmissionDate"]
).dt.days.clip(lower=0)

df["CostPerDay"] = (df["TreatmentCost"] / df["LengthOfStayDays"].replace(0, 1)).round(2)

def age_group(age):
    if age <= 12:
        return "0-12 (Child)"
    elif age <= 19:
        return "13-19 (Teen)"
    elif age <= 39:
        return "20-39 (Adult)"
    elif age <= 59:
        return "40-59 (Middle-aged)"
    else:
        return "60+ (Senior)"

df["AgeGroup"] = df["Age"].apply(age_group)

df["AdmissionMonth"] = df["AdmissionDate"].dt.to_period("M").astype(str)
df["AdmissionDayOfWeek"] = df["AdmissionDate"].dt.day_name()

df["LongStayFlag"] = (df["LengthOfStayDays"] > 7).astype(int)  # KPI: extended stays
df["HighCostFlag"] = (df["TreatmentCost"] > df["TreatmentCost"].quantile(0.90)).astype(int)

# Reorder columns for readability
cols = [
    "PatientID", "Age", "AgeGroup", "Gender", "Department", "Diagnosis",
    "Treatment", "AttendingDoctor", "AdmissionDate", "DischargeDate",
    "StillAdmitted", "AdmissionMonth", "AdmissionDayOfWeek",
    "LengthOfStayDays", "LongStayFlag", "TreatmentCost", "CostPerDay",
    "HighCostFlag", "Outcome", "Readmitted", "ReadmittedFlag",
]
df = df[cols]

df.to_csv(OUT_PATH, index=False)
print(f"Saved {len(df)} cleaned rows -> {OUT_PATH}")
print("\nMissing values after cleaning:")
print(df.isna().sum()[df.isna().sum() > 0])  # should only show DischargeDate (expected NaT)
print("\nSample:")
print(df.head(3).to_string())
