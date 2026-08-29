# Healthcare Data Analysis: Operational Insights Dashboard

**Tools:** SQL · Power BI · Python (Pandas)

A synthetic-but-realistic hospital operations dataset (600 records, deliberately
messy) analyzed end-to-end: raw data → Pandas cleaning/feature engineering →
SQL KPI queries → Power BI dashboard. Built as a portfolio project; no real
patient data is used anywhere.

## Project structure

| File | Purpose |
|---|---|
| `generate_raw_data.py` | Generates `raw_hospital_data.csv` — 600 records with intentional data-quality issues (missing values, mixed date formats, inconsistent casing) |
| `raw_hospital_data.csv` | The raw dataset, as if pulled from a hospital system |
| `clean_data.py` | Pandas cleaning + feature engineering pipeline |
| `cleaned_hospital_data.csv` | Cleaned dataset — this is what feeds SQL and Power BI |
| `kpi_queries.sql` | 12 SQL queries covering the core operational KPIs (tested, all run cleanly) |
| `POWER_BI_GUIDE.md` | Step-by-step guide to build the actual .pbix dashboard from the cleaned CSV |

## Methodology

**1. Data cleaning (Pandas)**
- Standardized inconsistent text (casing, stray whitespace) in `Gender`,
  `Department`, `Diagnosis`, `Treatment`, `Outcome`.
- Parsed three different date formats found in the raw admission dates into
  a single datetime type.
- Missing `Age` (3%) imputed using department-level median (age distributions
  differ sharply by department — e.g. Pediatrics vs. Oncology — so a global
  median would distort results).
- Missing `TreatmentCost` (2%) imputed using department + treatment level
  median for the same reason.
- Missing `DischargeDate` (~5%) was **not** imputed — it means the patient is
  still admitted. Kept as null and flagged with `StillAdmitted` so it's
  handled correctly rather than silently dropped or faked.

**2. Feature engineering**
- `LengthOfStayDays`, `CostPerDay`, `AgeGroup`, `AdmissionMonth`,
  `AdmissionDayOfWeek`
- Flags: `LongStayFlag` (>7 days), `HighCostFlag` (top 10% by cost),
  `ReadmittedFlag`, `StillAdmitted`

**3. SQL KPIs** (see `kpi_queries.sql`)
Patient volume by department, average length of stay, monthly admission
trend, top diagnoses, cost analysis, readmission rate, outcome distribution,
doctor workload, age-group mix, high-cost case list, day-of-week admission
pattern, currently-admitted snapshot.

**4. Power BI dashboard**
4-page dashboard (Executive Overview, Department Deep Dive, Cost & Resource
Allocation, Operational Patterns) — see `POWER_BI_GUIDE.md` for the exact
build steps and DAX measures.

## Sample insights from this run

- **Emergency** had the highest patient volume (89 of 600) *and* the longest
  average length of stay (34.2 days) — a strong signal for prioritizing bed
  capacity and step-down transfers out of Emergency.
- **Neurology** had the highest readmission rate (18.8%), ahead of General
  Medicine (16.0%) and Orthopedics (15.0%) — worth a closer look at
  discharge/follow-up protocols for that department.
- Total treatment cost across all records: **₹1.18 crore** (~$1.4M
  equivalent), concentrated in the departments with longer average stays.
- Emergency admissions were fairly evenly spread across the week rather than
  concentrated on weekends in this dataset — useful for right-sizing weekday
  vs. weekend staffing rather than assuming a weekend surge.

*(These numbers are illustrative, generated from the synthetic dataset — swap
in real hospital data and every query/measure above still applies unchanged.)*

## How to reproduce

```bash
python generate_raw_data.py   # -> raw_hospital_data.csv
python clean_data.py          # -> cleaned_hospital_data.csv
# then either:
#   - load cleaned_hospital_data.csv into your SQL engine of choice and run kpi_queries.sql
#   - or follow POWER_BI_GUIDE.md to build the dashboard directly from the CSV
```

## Resume bullet points (as delivered)

- Analyzed 500+ hospital records to identify patient, department, and
  treatment trends.
- Cleaned and transformed data using Pandas, including feature engineering
  and missing value handling.
- Built SQL queries and an interactive Power BI dashboard to visualize key
  healthcare KPIs.
- Generated insights to improve resource allocation, patient flow, and
  operational efficiency.
