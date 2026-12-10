-- 03_transform.sql : load validated, standardised rows into the clean table

INSERT INTO applications
SELECT
    CAST(TRIM(s.loan_id) AS INTEGER),
    SUBSTR(TRIM(s.application_date), 1, 7),
    CAST(TRIM(s.no_of_dependents) AS INTEGER),
    CASE WHEN LOWER(REPLACE(TRIM(s.education), '-', ' ')) IN ('graduate', 'grad') THEN 'Graduate'
         ELSE 'Not Graduate' END,
    CASE WHEN LOWER(TRIM(s.self_employed)) IN ('yes', 'y') THEN 'Yes' ELSE 'No' END,
    CAST(TRIM(s.income_annum) AS INTEGER),
    CAST(REPLACE(TRIM(s.loan_amount), ',', '') AS INTEGER),
    CAST(TRIM(s.loan_term) AS INTEGER),
    CAST(TRIM(s.cibil_score) AS INTEGER),
    CASE WHEN CAST(TRIM(s.residential_assets_value) AS INTEGER) < 0 THEN NULL
         ELSE CAST(TRIM(s.residential_assets_value) AS INTEGER) END,
    CAST(TRIM(s.commercial_assets_value) AS INTEGER),
    CAST(TRIM(s.luxury_assets_value) AS INTEGER),
    CAST(TRIM(s.bank_asset_value) AS INTEGER),
    TRIM(s.loan_status)
FROM stg_applications s
WHERE s.row_id NOT IN (SELECT row_id FROM dq_issues WHERE severity = 'REJECT');
