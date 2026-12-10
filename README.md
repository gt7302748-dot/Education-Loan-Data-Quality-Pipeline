# Education Loan Application Analysis & Data-Quality Pipeline

An end-to-end pipeline that takes monthly loan-application files, validates them with SQL rules, loads a clean typed table, and produces a monthly insights report for leadership.

**Tools:** Python (pandas, Matplotlib), SQL (SQLite - window functions, CTEs, CHECK constraints)

## Pipeline
```
data/intake/*.csv  ->  stg_applications (raw TEXT)  ->  02_validation.sql  ->  dq_issues log
                                                     ->  03_transform.sql   ->  applications (clean, typed)
                                                     ->  04_analysis.sql    ->  output/*.csv, charts, monthly_report.md
```

| File | What it does |
|---|---|
| `src/simulate_intake.py` | Splits the source data into 3 monthly intake files (Sep-Nov 2026) and injects realistic form errors (see below) |
| `sql/01_schema.sql` | Staging table, clean table with CHECK constraints, data-quality issue log |
| `sql/02_validation.sql` | 7 validation rules (missing fields, CIBIL range, duplicates, number formats, category labels, negative assets, whitespace) |
| `sql/03_transform.sql` | Trims, standardises labels, casts types, nulls invalid values, excludes rejected rows |
| `sql/04_analysis.sql` | Monthly KPIs, approval by CIBIL band / profile / loan term / loan-to-income quartile (NTILE), CIBIL cut-off scan (LAG) |
| `src/pipeline.py` | Runs everything and writes `output/` (clean CSV, query results, charts, `monthly_report.md`) |

## Results (latest run)
- **4,333** raw rows received -> **352** rows with quality issues -> **130** rejected, **231** auto-fixed/flagged -> **4,203** clean rows
- Approval rate is **10.4%** for CIBIL < 550 vs **99%+** for 550 and above; the cut-off sits right at 550
- 42% of applications come from sub-550 applicants; education and self-employment change approval by < 1.5 pts
- Full report: [`output/monthly_report.md`](output/monthly_report.md)

## Run it
```bash
pip install pandas matplotlib tabulate
python src/simulate_intake.py data/raw/loan_approval_dataset.csv data/intake
python src/pipeline.py
```

## Data
Source: *Loan Approval Prediction Dataset* (Archit Sharma, Kaggle) - 4,269 Indian loan applications with CIBIL score, income, assets and approval status. The source is very clean, so `simulate_intake.py` adds the problems real application forms have (seeded, reproducible): resubmitted duplicates (~1.5%), blank critical fields (~1%), impossible CIBIL scores (~0.6%), inconsistent labels ("Grad", "Y", "yes"), and amounts typed with commas ("1,20,00,000"). The negative asset values and space-padded fields are from the original data.
