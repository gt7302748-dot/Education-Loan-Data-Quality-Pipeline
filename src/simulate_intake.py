"""
Step 0 - Simulate a realistic monthly intake.

The public dataset (4,269 loan applications, Kaggle: architsharma01) is very clean,
so this script splits it into 3 monthly intake batches (Sep-Nov 2026) and injects the
kinds of quality problems real application forms produce: resubmitted duplicates,
blank fields, impossible CIBIL scores, inconsistent category labels and amounts
typed with Indian-style commas. The original dataset's own issues (padded spaces in
every header/value, negative asset values) are kept as they are.

Usage: python src/simulate_intake.py data/raw/loan_approval_dataset.csv data/intake
"""
import sys, os, random
import numpy as np
import pandas as pd

SEED = 42
src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
rng = np.random.default_rng(SEED)
random.seed(SEED)

df = pd.read_csv(src, dtype=str)          # keep raw text, padded spaces included
n = len(df)

# application dates spread over Sep-Nov 2026
days = pd.date_range('2026-09-01', '2026-11-30', freq='D')
df[' application_date'] = rng.choice(days, n).astype('datetime64[ns]').astype(str)

def pick(frac):
    return rng.choice(df.index, int(n * frac), replace=False)

def indian_commas(x):
    s = str(int(x.strip()))
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ','.join(parts + [tail])

for i in pick(0.010): df.loc[i, rng.choice([' cibil_score', ' income_annum', ' loan_amount'])] = ''
for i in pick(0.006): df.loc[i, ' cibil_score'] = str(rng.choice([0, 950, 999, 1200]))
for i in pick(0.020): df.loc[i, ' education'] = random.choice(['graduate', 'GRADUATE', 'Grad', 'not graduate', 'Not-Graduate'])
for i in pick(0.015): df.loc[i, ' self_employed'] = random.choice(['Y', 'N', 'yes', 'no'])
for i in pick(0.012): df.loc[i, ' loan_amount'] = indian_commas(df.loc[i, ' loan_amount']) if df.loc[i, ' loan_amount'].strip() else ''

dups = df.loc[pick(0.015)].copy()        # resubmitted applications (same loan_id)
df = pd.concat([df, dups]).sample(frac=1, random_state=SEED).reset_index(drop=True)

df['_m'] = df[' application_date'].str[:7]
for m, g in df.groupby('_m'):
    g.drop(columns='_m').to_csv(f'{outdir}/applications_{m}.csv', index=False)
    print(f'{outdir}/applications_{m}.csv', len(g))
