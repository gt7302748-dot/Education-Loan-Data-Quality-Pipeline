-- 01_schema.sql : staging, clean and data-quality tables (SQLite; standard SQL, ports to MySQL with minor type changes)

DROP TABLE IF EXISTS stg_applications;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS dq_issues;

-- Staging: everything lands as raw TEXT exactly as received
CREATE TABLE stg_applications (
    row_id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    source_file              TEXT,
    loan_id                  TEXT,
    no_of_dependents         TEXT,
    education                TEXT,
    self_employed            TEXT,
    income_annum             TEXT,
    loan_amount              TEXT,
    loan_term                TEXT,
    cibil_score              TEXT,
    residential_assets_value TEXT,
    commercial_assets_value  TEXT,
    luxury_assets_value      TEXT,
    bank_asset_value         TEXT,
    loan_status              TEXT,
    application_date         TEXT
);

-- Clean, typed, validated table used for analysis
CREATE TABLE applications (
    loan_id                  INTEGER PRIMARY KEY,
    application_month        TEXT    NOT NULL,
    no_of_dependents         INTEGER NOT NULL,
    education                TEXT    NOT NULL CHECK (education IN ('Graduate','Not Graduate')),
    self_employed            TEXT    NOT NULL CHECK (self_employed IN ('Yes','No')),
    income_annum             INTEGER NOT NULL CHECK (income_annum > 0),
    loan_amount              INTEGER NOT NULL CHECK (loan_amount > 0),
    loan_term                INTEGER NOT NULL,
    cibil_score              INTEGER NOT NULL CHECK (cibil_score BETWEEN 300 AND 900),
    residential_assets_value INTEGER,            -- NULL when the source value was invalid (negative)
    commercial_assets_value  INTEGER,
    luxury_assets_value      INTEGER,
    bank_asset_value         INTEGER,
    loan_status              TEXT    NOT NULL CHECK (loan_status IN ('Approved','Rejected'))
);

-- One row per data-quality issue found
CREATE TABLE dq_issues (
    issue_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    row_id     INTEGER,
    loan_id    TEXT,
    rule       TEXT,
    severity   TEXT,      -- 'REJECT' (row excluded) or 'FIXED' (auto-corrected) or 'FLAG' (kept, value nulled)
    raw_value  TEXT
);
