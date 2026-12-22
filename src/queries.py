"""Useful SQL queries on the screening database.

Run from the project folder:  python -m src.queries
"""
import sqlite3

import pandas as pd

from src.database import DB_FILE

# 1. All possible matches from the latest run, highest score first.
#    The inner SELECT finds the newest run_id; the outer one takes its results.
POSSIBLE_MATCHES_LATEST_RUN = """
SELECT customer_name, matched_name, score, matched_on, customer_birth_date, listed_birth_date
FROM screening_results
WHERE run_id = (SELECT MAX(run_id) FROM screening_runs)
  AND risk_level = 'possible match'
ORDER BY score DESC;
"""

# 2. How many results and how many different customers per risk level, latest run.
#    GROUP BY makes one output row per risk level; COUNT counts inside each group.
#    One customer can have several hits, so COUNT(*) and COUNT(DISTINCT customer_id) can differ.
COUNT_BY_RISK_LEVEL = """
SELECT risk_level,
       COUNT(*)                    AS results,
       COUNT(DISTINCT customer_id) AS customers
FROM screening_results
WHERE run_id = (SELECT MAX(run_id) FROM screening_runs)
GROUP BY risk_level
ORDER BY results DESC;
"""

# 3. History of all runs: when, with which threshold, how many customers were flagged.
#    LEFT JOIN connects each run with its results (and keeps runs with no hits at all).
RUN_HISTORY = """
SELECT runs.run_id,
       runs.run_at,
       runs.threshold,
       runs.customers_screened,
       COUNT(DISTINCT results.customer_id) AS customers_flagged
FROM screening_runs AS runs
LEFT JOIN screening_results AS results
       ON results.run_id = runs.run_id
      AND results.risk_level != 'clear'
GROUP BY runs.run_id
ORDER BY runs.run_id DESC;
"""

QUERIES = {
    "Possible matches in the latest run": POSSIBLE_MATCHES_LATEST_RUN,
    "Count by risk level in the latest run": COUNT_BY_RISK_LEVEL,
    "History of all runs": RUN_HISTORY,
}


def main():
    con = sqlite3.connect(DB_FILE)
    for title, sql in QUERIES.items():
        print(f"=== {title} ===")
        print(pd.read_sql_query(sql, con).to_string(index=False))
        print()
    con.close()


if __name__ == "__main__":
    main()
