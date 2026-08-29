# Power BI Dashboard — Build Guide

Power BI (.pbix) is a desktop app file and can't be generated headlessly here,
so this is a precise, step-by-step guide to build the actual dashboard in
~30-45 minutes using `cleaned_hospital_data.csv` as the source. Follow it once
and you have a real .pbix to attach to the project/resume.

## 1. Load the data
1. Open Power BI Desktop → **Get Data → Text/CSV** → select `cleaned_hospital_data.csv`.
2. In Power Query Editor, confirm types: `AdmissionDate`/`DischargeDate` = Date,
   `TreatmentCost`/`CostPerDay` = Decimal Number, flags (`StillAdmitted`,
   `LongStayFlag`, `HighCostFlag`, `ReadmittedFlag`) = Whole Number.
3. **Close & Apply**.

## 2. Add DAX measures
Create a new Measure table (Modeling → New Table, name it `_Measures`) and add:

```
Total Patients = DISTINCTCOUNT(cleaned_hospital_data[PatientID])

Avg Length of Stay = AVERAGE(cleaned_hospital_data[LengthOfStayDays])

Total Treatment Cost = SUM(cleaned_hospital_data[TreatmentCost])

Avg Cost per Patient = DIVIDE([Total Treatment Cost], [Total Patients])

Readmission Rate = DIVIDE(
    SUM(cleaned_hospital_data[ReadmittedFlag]),
    [Total Patients]
)

Long Stay Rate = DIVIDE(
    SUM(cleaned_hospital_data[LongStayFlag]),
    [Total Patients]
)

Currently Admitted = SUM(cleaned_hospital_data[StillAdmitted])
```

## 3. Build the pages

**Page 1 — Executive Overview**
- 4 KPI cards across the top: `Total Patients`, `Avg Length of Stay`,
  `Total Treatment Cost`, `Readmission Rate`.
- Bar chart: Patients by Department.
- Line chart: Admissions by `AdmissionMonth` (trend over time).
- Donut chart: Outcome distribution.

**Page 2 — Department Deep Dive**
- Slicer: `Department`.
- Clustered bar: Avg LOS by Department.
- Clustered bar: Avg Treatment Cost by Department.
- Table: Department × AgeGroup patient counts (matrix visual).
- Card: Readmission Rate (updates with slicer).

**Page 3 — Cost & Resource Allocation**
- Scatter plot: `LengthOfStayDays` (x) vs `TreatmentCost` (y), colored by
  Department — flags high-cost/long-stay outliers at a glance.
- Table: `HighCostFlag = 1` records (top 10% cost cases) with Department,
  Diagnosis, Cost.
- Bar chart: Doctor workload (`AttendingDoctor` × patient count).

**Page 4 — Operational Patterns**
- Bar chart: Admissions by `AdmissionDayOfWeek` (staffing/shift planning).
- Card: `Currently Admitted` (open cases).
- Filter this page to `Department = Emergency` as a bookmark/toggle to show
  the weekend-surge pattern the KPI queries surfaced.

## 4. Polish
- Apply a consistent theme (View → Themes) — a muted blue/teal healthcare
  palette reads well.
- Add a title text box and a 1-line takeaway under each chart.
- Publish or export to PDF for the portfolio if you don't want to share the
  live .pbix.

## 5. What to screenshot for your resume/portfolio
The Executive Overview page (Page 1) is the one worth screenshotting —
it's the single view that shows you can go from raw KPIs to an
at-a-glance operational summary.
