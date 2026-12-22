"""Screen a customer list against the EU sanctions list and save the run.

Run from the project folder:  python -m src.screen
"""
from datetime import datetime

import pandas as pd

from src.database import save_run
from src.matching import find_matches
from src.risk import CLEAR, POSSIBLE_MATCH, risk_level
from src.sanctions import SANCTIONS_FILE, load_sanctions

CUSTOMERS_FILE = "data/customers_sample.csv"


def screen_customers(customers, sanctions, threshold=POSSIBLE_MATCH, top_n=3):
    """Return one row per result.

    A customer with hits gets one row per sanctioned person scoring >= threshold
    (up to top_n), because the best-scoring name is not always the right person.
    A customer without hits gets one "clear" row with their closest name,
    so the record shows they were checked.
    """
    rows = []
    for customer in customers.itertuples():
        matches = find_matches(customer.full_name, sanctions, top_n=top_n)
        hits = matches[matches["score"] >= threshold]
        if hits.empty:
            hits = matches.head(1)  # no hit: keep the closest name, it will be "clear"

        for match in hits.itertuples():
            rows.append({
                "customer_id": customer.customer_id,
                "customer_name": customer.full_name,
                "customer_birth_date": customer.date_of_birth,
                "matched_name": match.listed_name,
                "sanctioned_id": match.id,
                "listed_birth_date": match.birth_date,
                "program_ids": match.program_ids,
                "score": match.score,
                "matched_on": match.matched_on,
                "risk_level": risk_level(match.score, possible=threshold),
            })
    return pd.DataFrame(rows)


def main():
    threshold = POSSIBLE_MATCH
    customers = pd.read_csv(CUSTOMERS_FILE, dtype=str).fillna("")
    sanctions = load_sanctions()
    # The file's "last modified" time = when we downloaded this version of the list.
    list_date = datetime.fromtimestamp(SANCTIONS_FILE.stat().st_mtime).isoformat(timespec="seconds")

    print(f"Screening {len(customers)} customers (threshold {threshold}) ...")
    results = screen_customers(customers, sanctions, threshold)
    run_id = save_run(results, CUSTOMERS_FILE, threshold, list_date, len(customers))

    hits = results[results["risk_level"] != CLEAR]
    print(f"Saved as run {run_id} in the database.")
    print(f"Customers with at least one hit: {hits['customer_id'].nunique()} (total hits: {len(hits)})")
    print(f"Customers clear: {len(customers) - hits['customer_id'].nunique()}")


if __name__ == "__main__":
    main()
