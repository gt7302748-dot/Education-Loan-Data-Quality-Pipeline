# Loan Applications - Monthly Data & Insights Report
**Period covered:** 2026-09 to 2026-11  |  **Latest month:** 2026-11

## 1. Data quality summary
| Metric | Value |
|---|---|
| Raw rows received (3 monthly files) | 4,333 |
| Rows with at least one quality issue (excl. whitespace) | 352 (8.1%) |
| Rows rejected (missing / invalid / duplicate) | 130 |
| Rows auto-fixed or flagged and kept | 231 |
| Clean rows loaded for analysis | 4,203 |

![Data-quality issues](charts/dq_issues.png)

## 2. Monthly KPIs
| application_month   |   applications |   approved |   approval_rate_pct |   avg_loan_lakh |   approved_value_cr |
|:--------------------|---------------:|-----------:|--------------------:|----------------:|--------------------:|
| 2026-09             |           1399 |        858 |                61.3 |           153   |              1312.3 |
| 2026-10             |           1432 |        894 |                62.4 |           152.1 |              1360   |
| 2026-11             |           1372 |        862 |                62.8 |           148.1 |              1308   |

2026-11: 1,372 applications, approval rate 62.8% (+0.4 pts vs 2026-10).

![Monthly trend](charts/monthly_trend.png)

## 3. What drives approval
![Approval by CIBIL](charts/approval_by_cibil.png)

| cibil_band             |   applications |   approval_rate_pct |
|:-----------------------|---------------:|--------------------:|
| 1. Poor (300-549)      |           1758 |                10.4 |
| 2. Fair (550-649)      |            673 |                99.7 |
| 3. Good (650-749)      |            733 |                99.3 |
| 4. Excellent (750-900) |           1039 |                99.4 |

**Loan-to-income quartiles**
|   lti_quartile |   min_ratio |   max_ratio |   applications |   approval_rate_pct |
|---------------:|------------:|------------:|---------------:|--------------------:|
|              1 |        1.5  |        2.46 |           1051 |                56.5 |
|              2 |        2.46 |        3    |           1051 |                58.7 |
|              3 |        3    |        3.5  |           1051 |                65.5 |
|              4 |        3.5  |        4    |           1050 |                68.1 |

**Loan term**
| term_band            |   applications |   approval_rate_pct |
|:---------------------|---------------:|--------------------:|
| 1. Short (2-4 yrs)   |            841 |                79.8 |
| 2. Medium (6-10 yrs) |           1288 |                55.5 |
| 3. Long (12-20 yrs)  |           2074 |                59.2 |

**Applicant profile**
| education    | self_employed   |   applications |   approval_rate_pct |
|:-------------|:----------------|---------------:|--------------------:|
| Graduate     | No              |           1085 |                62.6 |
| Not Graduate | Yes             |           1087 |                62.4 |
| Graduate     | Yes             |           1036 |                62.2 |
| Not Graduate | No              |            995 |                61.6 |

## 4. Key findings
1. **CIBIL score is the deciding factor.** Applicants below 550 are approved only 10.4% of the time vs 99.4% for 750+. The sharpest jump is at the **550** bucket (+90.6 pts over the bucket below).
2. **Education and employment type barely matter** - approval rates across the four profile groups sit between 61.6% and 62.6% (overall 62.2%).
3. **Short tenures are approved more often:** 79.8% for 2-4 year loans vs 59.2% for 12-20 years.
4. **A higher loan-to-income ratio did not lower approvals** - approval rose from 56.5% (lowest quartile) to 68.1% (highest), so the ratio is not being used as a risk screen and is worth reviewing with lenders.
5. **42% of all applications come from sub-550 CIBIL applicants** - the group least likely to be approved.

## 5. Recommendations
- Show students their CIBIL band up-front and route sub-550 applicants to co-applicant / collateral-backed products before they apply.
- Pre-qualify on CIBIL first: it is a cheap, early signal that would cut wasted lender processing on applications likely to be rejected.
- Add form-level validation (numeric-only amounts, fixed dropdowns for education / employment, CIBIL 300-900) to stop 361 problem rows at source.
