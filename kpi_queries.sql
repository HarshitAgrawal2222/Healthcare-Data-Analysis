-- ============================================================
-- Healthcare Operational Insights Dashboard — KPI Queries
-- Table: hospital_records (from cleaned_hospital_data.csv)
-- Written in standard ANSI SQL; tested against SQLite for this
-- project. Compatible with minor tweaks in MySQL / SQL Server /
-- Postgres (noted where syntax differs).
-- ============================================================

-- 1. PATIENT VOLUME BY DEPARTMENT
-- Which departments handle the most patients?
SELECT
    Department,
    COUNT(*) AS PatientCount,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM hospital_records), 1) AS PctOfTotal
FROM hospital_records
GROUP BY Department
ORDER BY PatientCount DESC;


-- 2. AVERAGE LENGTH OF STAY (LOS) BY DEPARTMENT
-- Which departments have the longest patient stays (bed occupancy pressure)?
SELECT
    Department,
    ROUND(AVG(LengthOfStayDays), 1) AS AvgLOS_Days,
    MAX(LengthOfStayDays) AS MaxLOS_Days,
    SUM(LongStayFlag) AS LongStayCases
FROM hospital_records
GROUP BY Department
ORDER BY AvgLOS_Days DESC;


-- 3. MONTHLY ADMISSION TREND
-- Are admissions rising, falling, or seasonal?
SELECT
    AdmissionMonth,
    COUNT(*) AS Admissions
FROM hospital_records
GROUP BY AdmissionMonth
ORDER BY AdmissionMonth;


-- 4. TOP DIAGNOSES OVERALL
SELECT
    Diagnosis,
    COUNT(*) AS Cases
FROM hospital_records
GROUP BY Diagnosis
ORDER BY Cases DESC
LIMIT 10;                          -- MySQL/Postgres/SQLite: LIMIT 10
                                    -- SQL Server: use TOP 10 in SELECT instead


-- 5. TREATMENT COST ANALYSIS BY DEPARTMENT
-- Where is spend concentrated, and how variable is it?
SELECT
    Department,
    ROUND(AVG(TreatmentCost), 2) AS AvgCost,
    ROUND(SUM(TreatmentCost), 2) AS TotalCost,
    ROUND(MIN(TreatmentCost), 2) AS MinCost,
    ROUND(MAX(TreatmentCost), 2) AS MaxCost
FROM hospital_records
GROUP BY Department
ORDER BY TotalCost DESC;


-- 6. READMISSION RATE BY DEPARTMENT
-- A key quality/efficiency KPI for hospital operations
SELECT
    Department,
    COUNT(*) AS TotalPatients,
    SUM(ReadmittedFlag) AS Readmissions,
    ROUND(100.0 * SUM(ReadmittedFlag) / COUNT(*), 1) AS ReadmissionRatePct
FROM hospital_records
GROUP BY Department
ORDER BY ReadmissionRatePct DESC;


-- 7. OUTCOME DISTRIBUTION BY DEPARTMENT
-- Recovery/mortality mix per department
SELECT
    Department,
    Outcome,
    COUNT(*) AS Cases
FROM hospital_records
GROUP BY Department, Outcome
ORDER BY Department, Cases DESC;


-- 8. DOCTOR WORKLOAD
-- Patient load and average cost per attending doctor
SELECT
    AttendingDoctor,
    COUNT(*) AS PatientsHandled,
    ROUND(AVG(LengthOfStayDays), 1) AS AvgLOS,
    ROUND(AVG(TreatmentCost), 2) AS AvgCost
FROM hospital_records
GROUP BY AttendingDoctor
ORDER BY PatientsHandled DESC;


-- 9. AGE GROUP DISTRIBUTION BY DEPARTMENT
-- Useful for resource/staffing planning (e.g. pediatric vs geriatric care)
SELECT
    Department,
    AgeGroup,
    COUNT(*) AS Cases
FROM hospital_records
GROUP BY Department, AgeGroup
ORDER BY Department,
    CASE AgeGroup
        WHEN '0-12 (Child)' THEN 1
        WHEN '13-19 (Teen)' THEN 2
        WHEN '20-39 (Adult)' THEN 3
        WHEN '40-59 (Middle-aged)' THEN 4
        WHEN '60+ (Senior)' THEN 5
    END;


-- 10. HIGH-COST CASES (TOP 10% BY COST)
-- Flags cases worth reviewing for cost-control / resource allocation
SELECT
    PatientID, Department, Diagnosis, Treatment, TreatmentCost, LengthOfStayDays
FROM hospital_records
WHERE HighCostFlag = 1
ORDER BY TreatmentCost DESC;


-- 11. DAY-OF-WEEK ADMISSION PATTERN
-- Helps with staffing/shift planning (e.g. weekend surge in Emergency)
SELECT
    AdmissionDayOfWeek,
    COUNT(*) AS Admissions,
    SUM(CASE WHEN Department = 'Emergency' THEN 1 ELSE 0 END) AS EmergencyAdmissions
FROM hospital_records
GROUP BY AdmissionDayOfWeek
ORDER BY Admissions DESC;


-- 12. CURRENTLY ADMITTED PATIENTS (OPEN CASES)
-- Operational snapshot: who's still in-hospital as of the data pull
SELECT
    PatientID, Department, AttendingDoctor, AdmissionDate, LengthOfStayDays
FROM hospital_records
WHERE StillAdmitted = 1
ORDER BY LengthOfStayDays DESC;
