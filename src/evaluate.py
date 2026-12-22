"""Measure how different thresholds work on the synthetic test customers.

Only possible because our test data has a test_expected column
(the right answer). Real customer data never has that.

Run from the project folder:  python -m src.evaluate
"""
import pandas as pd

from src.matching import find_matches
from src.sanctions import load_sanctions

CUSTOMERS_FILE = "data/customers_sample.csv"
THRESHOLDS = [80, 85, 90, 95]


def best_scores(customers, sanctions):
    """Return the customers table with the score of each customer's best match added."""
    scores = []
    for name in customers["full_name"]:
        best = find_matches(name, sanctions, top_n=1)
        scores.append(best.loc[0, "score"])
    customers = customers.copy()
    customers["best_score"] = scores
    return customers


def main():
    sanctions = load_sanctions()
    customers = pd.read_csv(CUSTOMERS_FILE, dtype=str)
    print(f"Screening {len(customers)} test customers ...")
    scored = best_scores(customers, sanctions)

    is_sanctioned = scored["test_expected"] == "match"
    print(f"Disguised sanctioned persons in the test data: {is_sanctioned.sum()}")
    print()
    print("| Threshold | Matches caught | Missed matches | False positives |")
    print("|---|---|---|---|")
    for threshold in THRESHOLDS:
        flagged = scored["best_score"] >= threshold
        caught = (flagged & is_sanctioned).sum()          # flagged and really sanctioned
        missed = (~flagged & is_sanctioned).sum()         # not flagged, but really sanctioned
        false_positives = (flagged & ~is_sanctioned).sum()  # flagged, but innocent
        print(f"| {threshold} | {caught} | {missed} | {false_positives} |")


if __name__ == "__main__":
    main()
