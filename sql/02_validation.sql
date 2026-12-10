-- 02_validation.sql : rule-based data-quality checks on staging. Every issue is logged to dq_issues.

-- R1: critical numeric fields missing  -> REJECT
INSERT INTO dq_issues (row_id, loan_id, rule, severity, raw_value)
SELECT row_id, loan_id, 'R1 missing ' || f, 'REJECT', NULL
FROM (
    SELECT row_id, loan_id, 'cibil_score'  AS f FROM stg_applications WHERE TRIM(COALESCE(cibil_score,''))  = ''
    UNION ALL
    SELECT row_id, loan_id, 'income_annum'      FROM stg_applications WHERE TRIM(COALESCE(income_annum,'')) = ''
    UNION ALL
    SELECT row_id, loan_id, 'loan_amount'       FROM stg_applications WHERE TRIM(COALESCE(loan_amount,''))  = ''
);

-- R2: CIBIL score outside the valid 300-900 range -> REJECT
INSERT INTO dq_issues (row_id, loan_id, rule, severity, raw_value)
SELECT row_id, loan_id, 'R2 cibil_score out of range', 'REJECT', cibil_score
FROM stg_applications
WHERE TRIM(cibil_score) <> ''
  AND CAST(TRIM(cibil_score) AS INTEGER) NOT BETWEEN 300 AND 900;

-- R3: duplicate submissions of the same loan_id -> keep the first, REJECT the rest
INSERT INTO dq_issues (row_id, loan_id, rule, severity, raw_value)
SELECT row_id, loan_id, 'R3 duplicate loan_id', 'REJECT', NULL
FROM (
    SELECT row_id, loan_id,
           ROW_NUMBER() OVER (PARTITION BY TRIM(loan_id) ORDER BY row_id) AS rn
    FROM stg_applications
)
WHERE rn > 1;

-- R4: amount typed with commas (e.g. 1,20,00,000) -> FIXED (commas stripped)
INSERT INTO dq_issues (row_id, loan_id, rule, severity, raw_value)
SELECT row_id, loan_id, 'R4 non-numeric amount format', 'FIXED', loan_amount
FROM stg_applications
WHERE loan_amount LIKE '%,%';

-- R5: non-standard category labels -> FIXED (mapped to standard values)
INSERT INTO dq_issues (row_id, loan_id, rule, severity, raw_value)
SELECT row_id, loan_id, 'R5 non-standard education label', 'FIXED', education
FROM stg_applications
WHERE TRIM(education) NOT IN ('Graduate', 'Not Graduate');

INSERT INTO dq_issues (row_id, loan_id, rule, severity, raw_value)
SELECT row_id, loan_id, 'R5 non-standard self_employed label', 'FIXED', self_employed
FROM stg_applications
WHERE TRIM(self_employed) NOT IN ('Yes', 'No');

-- R6: negative asset value (impossible) -> FLAG (row kept, value set to NULL)
INSERT INTO dq_issues (row_id, loan_id, rule, severity, raw_value)
SELECT row_id, loan_id, 'R6 negative residential_assets_value', 'FLAG', residential_assets_value
FROM stg_applications
WHERE CAST(TRIM(residential_assets_value) AS INTEGER) < 0;

-- R7: padded whitespace in categorical fields -> FIXED (trimmed)
INSERT INTO dq_issues (row_id, loan_id, rule, severity, raw_value)
SELECT row_id, loan_id, 'R7 leading/trailing whitespace', 'FIXED', loan_status
FROM stg_applications
WHERE loan_status <> TRIM(loan_status) OR education <> TRIM(education) OR self_employed <> TRIM(self_employed);
