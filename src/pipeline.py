"""
Loan application data pipeline:  intake CSVs -> SQLite staging -> SQL validation -> clean table
-> SQL analysis -> CSV exports + charts + monthly Markdown report.

Usage: python src/pipeline.py            (run from the project root)
"""
import glob, os, re, sqlite3
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'loan_pipeline.db')
OUT = os.path.join(ROOT, 'output')
CH = os.path.join(OUT, 'charts')
os.makedirs(CH, exist_ok=True)


def run_sql_file(con, name):
    with open(os.path.join(ROOT, 'sql', name)) as f:
        con.executescript(f.read())


def named_queries(path):
    text = open(path).read()
    parts = re.split(r'^-- name:\s*(\w+)\s*$', text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


# ---------- 1. schema + ingest
if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
run_sql_file(con, '01_schema.sql')

files = sorted(glob.glob(os.path.join(ROOT, 'data', 'intake', '*.csv')))
for f in files:
    df = pd.read_csv(f, dtype=str, keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]      # headers arrive padded with spaces
    df.insert(0, 'source_file', os.path.basename(f))
    df.to_sql('stg_applications', con, if_exists='append', index=False)
staged = con.execute('SELECT COUNT(*) FROM stg_applications').fetchone()[0]

# ---------- 2. validate + 3. transform
run_sql_file(con, '02_validation.sql')
run_sql_file(con, '03_transform.sql')
con.commit()
clean = con.execute('SELECT COUNT(*) FROM applications').fetchone()[0]
rejected = con.execute("SELECT COUNT(DISTINCT row_id) FROM dq_issues WHERE severity='REJECT'").fetchone()[0]
fixed = con.execute("SELECT COUNT(DISTINCT row_id) FROM dq_issues WHERE severity IN ('FIXED','FLAG') AND rule NOT LIKE 'R7%'").fetchone()[0]
issue_rows = con.execute("SELECT COUNT(DISTINCT row_id) FROM dq_issues WHERE rule NOT LIKE 'R7%'").fetchone()[0]

# ---------- 4. analysis
Q = {k: pd.read_sql(v, con) for k, v in named_queries(os.path.join(ROOT, 'sql', '04_analysis.sql')).items()}
pd.read_sql('SELECT * FROM applications', con).to_csv(os.path.join(OUT, 'clean_applications.csv'), index=False)
for k, v in Q.items():
    v.to_csv(os.path.join(OUT, f'{k}.csv'), index=False)

# ---------- 5. charts
BLUE, RED, GREY = '#2E75B6', '#C00000', '#7F7F7F'
def save(fig, name):
    fig.tight_layout(); fig.savefig(os.path.join(CH, name), dpi=130); plt.close(fig)

c = Q['approval_by_cibil_band']
fig, ax = plt.subplots(figsize=(7, 3.6))
bars = ax.bar(c.cibil_band.str[3:], c.approval_rate_pct, color=[RED, '#ED7D31', BLUE, '#1F3864'])
ax.bar_label(bars, fmt='%.1f%%'); ax.set_ylabel('Approval rate (%)'); ax.set_ylim(0, 110)
ax.set_title('Approval rate by CIBIL band'); ax.spines[['top', 'right']].set_visible(False)
save(fig, 'approval_by_cibil.png')

m = Q['monthly_kpis']
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.bar(m.application_month, m.applications, color=GREY, label='Applications')
ax.bar(m.application_month, m.approved, color=BLUE, label='Approved')
for i, r in m.iterrows():
    ax.text(i, r.applications + 15, f'{r.approval_rate_pct}%', ha='center')
ax.set_title('Monthly applications & approval rate'); ax.legend(frameon=False, loc='lower right')
ax.spines[['top', 'right']].set_visible(False)
save(fig, 'monthly_trend.png')

d = Q['dq_summary']
d = d[~d.rule.str.startswith('R7')]
fig, ax = plt.subplots(figsize=(7, 3.6))
colors = d.severity.map({'REJECT': RED, 'FIXED': BLUE, 'FLAG': '#ED7D31'})
ax.barh(d.rule.str[3:], d.rows_affected, color=colors); ax.invert_yaxis()
for i, v in enumerate(d.rows_affected): ax.text(v + 0.5, i, str(v), va='center')
ax.set_title('Data-quality issues caught (red = rejected, blue = auto-fixed, orange = flagged)', fontsize=9)
ax.spines[['top', 'right']].set_visible(False)
save(fig, 'dq_issues.png')

# ---------- 6. monthly report
cb = Q['approval_by_cibil_band'].set_index('cibil_band').approval_rate_pct
lti = Q['approval_by_loan_to_income']; term = Q['approval_by_term']; prof = Q['approval_by_profile']
cut = Q['cibil_cutoff_scan'].iloc[0]
last = m.iloc[-1]; prev = m.iloc[-2]
overall = round(100 * (pd.read_sql("SELECT AVG(loan_status='Approved') a FROM applications", con).a[0]), 1)

report = f"""# Loan Applications - Monthly Data & Insights Report
**Period covered:** {m.application_month.iloc[0]} to {m.application_month.iloc[-1]}  |  **Latest month:** {last.application_month}

## 1. Data quality summary
| Metric | Value |
|---|---|
| Raw rows received ({len(files)} monthly files) | {staged:,} |
| Rows with at least one quality issue (excl. whitespace) | {issue_rows:,} ({100*issue_rows/staged:.1f}%) |
| Rows rejected (missing / invalid / duplicate) | {rejected:,} |
| Rows auto-fixed or flagged and kept | {fixed:,} |
| Clean rows loaded for analysis | {clean:,} |

![Data-quality issues](charts/dq_issues.png)

## 2. Monthly KPIs
{m.to_markdown(index=False)}

{last.application_month}: {int(last.applications):,} applications, approval rate {last.approval_rate_pct}% ({last.approval_rate_pct - prev.approval_rate_pct:+.1f} pts vs {prev.application_month}).

![Monthly trend](charts/monthly_trend.png)

## 3. What drives approval
![Approval by CIBIL](charts/approval_by_cibil.png)

{Q['approval_by_cibil_band'].to_markdown(index=False)}

**Loan-to-income quartiles**
{lti.to_markdown(index=False)}

**Loan term**
{term.to_markdown(index=False)}

**Applicant profile**
{prof.to_markdown(index=False)}

## 4. Key findings
1. **CIBIL score is the deciding factor.** Applicants below 550 are approved only {cb.iloc[0]}% of the time vs {cb.iloc[-1]}% for 750+. The sharpest jump is at the **{int(cut.bucket)}** bucket (+{cut.jump_vs_prev} pts over the bucket below).
2. **Education and employment type barely matter** - approval rates across the four profile groups sit between {prof.approval_rate_pct.min()}% and {prof.approval_rate_pct.max()}% (overall {overall}%).
3. **Short tenures are approved more often:** {term.approval_rate_pct.iloc[0]}% for 2-4 year loans vs {term.approval_rate_pct.iloc[-1]}% for 12-20 years.
4. **A higher loan-to-income ratio did not lower approvals** - approval rose from {lti.approval_rate_pct.iloc[0]}% (lowest quartile) to {lti.approval_rate_pct.iloc[-1]}% (highest), so the ratio is not being used as a risk screen and is worth reviewing with lenders.
5. **{100*Q['approval_by_cibil_band'].applications.iloc[0]/clean:.0f}% of all applications come from sub-550 CIBIL applicants** - the group least likely to be approved.

## 5. Recommendations
- Show students their CIBIL band up-front and route sub-550 applicants to co-applicant / collateral-backed products before they apply.
- Pre-qualify on CIBIL first: it is a cheap, early signal that would cut wasted lender processing on applications likely to be rejected.
- Add form-level validation (numeric-only amounts, fixed dropdowns for education / employment, CIBIL 300-900) to stop {fixed + rejected:,} problem rows at source.
"""
with open(os.path.join(OUT, 'monthly_report.md'), 'w') as f:
    f.write(report)

print(f'staged={staged} issue_rows={issue_rows} rejected={rejected} fixed={fixed} clean={clean}')
print(Q['dq_summary'].to_string(index=False))
print(m.to_string(index=False)); print(Q['approval_by_cibil_band'].to_string(index=False))
print(lti.to_string(index=False)); print(term.to_string(index=False)); print(prof.to_string(index=False)); print(Q['cibil_cutoff_scan'].to_string(index=False))
