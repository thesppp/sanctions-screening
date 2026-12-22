"""Save screening runs and their results in a SQLite database (the audit trail)."""
import sqlite3
from datetime import datetime
from pathlib import Path

DB_FILE = Path("data") / "screening.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS screening_runs (
    run_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    run_at              TEXT NOT NULL,     -- when the run happened
    customers_file      TEXT NOT NULL,     -- which customer list was screened
    threshold           REAL NOT NULL,     -- minimum score for an alert
    sanctions_list_date TEXT NOT NULL,     -- when the sanctions list was downloaded
    customers_screened  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS screening_results (
    result_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id              INTEGER NOT NULL REFERENCES screening_runs(run_id),
    customer_id         TEXT NOT NULL,
    customer_name       TEXT NOT NULL,
    customer_birth_date TEXT,
    matched_name        TEXT,              -- closest spelling on the sanctions list
    sanctioned_id       TEXT,              -- OpenSanctions ID of that person
    listed_birth_date   TEXT,
    program_ids         TEXT,              -- EU sanctions program, e.g. EU-UKR
    score               REAL,
    matched_on          TEXT,              -- "full name" or "first + last name only"
    risk_level          TEXT NOT NULL      -- strong match / possible match / clear
);
"""


def save_run(results, customers_file, threshold, sanctions_list_date, customers_screened, db_path=DB_FILE):
    """Save one screening run and all its results. Returns the new run_id."""
    with sqlite3.connect(db_path) as con:  # "with" saves (commits) everything at the end
        con.executescript(SCHEMA)  # create the tables if they don't exist yet

        # The ? marks are placeholders: sqlite3 fills them in safely with the values.
        cursor = con.execute(
            "INSERT INTO screening_runs "
            "(run_at, customers_file, threshold, sanctions_list_date, customers_screened) "
            "VALUES (?, ?, ?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), str(customers_file),
             threshold, sanctions_list_date, customers_screened),
        )
        run_id = cursor.lastrowid  # the run_id SQLite just gave to this run

        con.executemany(
            "INSERT INTO screening_results "
            "(run_id, customer_id, customer_name, customer_birth_date, matched_name, sanctioned_id, "
            " listed_birth_date, program_ids, score, matched_on, risk_level) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (run_id, r.customer_id, r.customer_name, r.customer_birth_date, r.matched_name,
                 r.sanctioned_id, r.listed_birth_date, r.program_ids, r.score, r.matched_on, r.risk_level)
                for r in results.itertuples()
            ],
        )
    con.close()
    return run_id
