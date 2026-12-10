-- 04_analysis.sql : business questions. Each query is separated by a "-- name:" tag so the
-- Python report runner can execute them individually.

-- name: monthly_kpis
SELECT application_month,
       COUNT(*)                                                     AS applications,
       SUM(loan_status = 'Approved')                                AS approved,
       ROUND(100.0 * SUM(loan_status = 'Approved') / COUNT(*), 1)   AS approval_rate_pct,
       ROUND(AVG(loan_amount) / 1e5, 1)                             AS avg_loan_lakh,
       ROUND(SUM(CASE WHEN loan_status = 'Approved' THEN loan_amount END) / 1e7, 1) AS approved_value_cr
FROM applications
GROUP BY application_month
ORDER BY application_month;

-- name: approval_by_cibil_band
WITH banded AS (
    SELECT *,
           CASE WHEN cibil_score < 550 THEN '1. Poor (300-549)'
                WHEN cibil_score < 650 THEN '2. Fair (550-649)'
                WHEN cibil_score < 750 THEN '3. Good (650-749)'
                ELSE                        '4. Excellent (750-900)' END AS cibil_band
    FROM applications
)
SELECT cibil_band,
       COUNT(*)                                                   AS applications,
       ROUND(100.0 * SUM(loan_status = 'Approved') / COUNT(*), 1) AS approval_rate_pct
FROM banded
GROUP BY cibil_band
ORDER BY cibil_band;

-- name: approval_by_profile
SELECT education, self_employed,
       COUNT(*)                                                   AS applications,
       ROUND(100.0 * SUM(loan_status = 'Approved') / COUNT(*), 1) AS approval_rate_pct
FROM applications
GROUP BY education, self_employed
ORDER BY approval_rate_pct DESC;

-- name: approval_by_loan_to_income
WITH lti AS (
    SELECT *, NTILE(4) OVER (ORDER BY 1.0 * loan_amount / income_annum) AS lti_quartile,
           1.0 * loan_amount / income_annum AS ratio
    FROM applications
)
SELECT lti_quartile,
       ROUND(MIN(ratio), 2) AS min_ratio,
       ROUND(MAX(ratio), 2) AS max_ratio,
       COUNT(*)             AS applications,
       ROUND(100.0 * SUM(loan_status = 'Approved') / COUNT(*), 1) AS approval_rate_pct
FROM lti
GROUP BY lti_quartile
ORDER BY lti_quartile;

-- name: approval_by_term
SELECT CASE WHEN loan_term <= 4 THEN '1. Short (2-4 yrs)'
            WHEN loan_term <= 10 THEN '2. Medium (6-10 yrs)'
            ELSE '3. Long (12-20 yrs)' END                       AS term_band,
       COUNT(*)                                                   AS applications,
       ROUND(100.0 * SUM(loan_status = 'Approved') / COUNT(*), 1) AS approval_rate_pct
FROM applications
GROUP BY term_band
ORDER BY term_band;

-- name: cibil_cutoff_scan
-- Finds the CIBIL score where approval odds jump the most (window function LAG over 25-point buckets)
WITH b AS (
    SELECT (cibil_score / 25) * 25 AS bucket,
           100.0 * SUM(loan_status = 'Approved') / COUNT(*) AS rate,
           COUNT(*) AS n
    FROM applications GROUP BY bucket
)
SELECT bucket, n, ROUND(rate, 1) AS approval_rate_pct,
       ROUND(rate - LAG(rate) OVER (ORDER BY bucket), 1) AS jump_vs_prev
FROM b
ORDER BY jump_vs_prev DESC
LIMIT 3;

-- name: dq_summary
SELECT rule, severity, COUNT(*) AS rows_affected
FROM dq_issues
GROUP BY rule, severity
ORDER BY severity, rows_affected DESC;
