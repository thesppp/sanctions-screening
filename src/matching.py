"""Compare a customer name with every name on the sanctions list.

Run from the project folder to see a demo:  python -m src.matching
"""
from rapidfuzz import fuzz

from src.names import normalize_name
from src.sanctions import load_sanctions

FULL_NAME = "full name"
FIRST_LAST_ONLY = "first + last name only"


def first_and_last(name):
    """Keep only the first and the last word: "alexei ivanovich oleksin" -> "alexei oleksin"."""
    words = name.split()
    if len(words) > 2:
        return f"{words[0]} {words[-1]}"
    return name


def score_name(customer, listed):
    """Score two normalized names from 0 to 100.

    Returns (score, matched_on). matched_on tells the analyst whether the score
    comes from the full names or only from the first + last name (middle names
    ignored), because the second kind of match is weaker evidence.
    """
    # token_sort_ratio sorts the words first, so word order doesn't matter.
    full_score = fuzz.token_sort_ratio(customer, listed)

    # Second try without middle names, for customers who leave out a patronymic.
    short_score = fuzz.token_sort_ratio(first_and_last(customer), first_and_last(listed))

    if short_score > full_score:
        return round(short_score, 1), FIRST_LAST_ONLY
    return round(full_score, 1), FULL_NAME


def find_matches(customer_name, sanctions, top_n=3):
    """Return the top_n sanctioned persons closest to customer_name, best first.

    sanctions is the table from load_sanctions() (one row per spelling).
    Each person appears at most once, with their best-scoring spelling.
    """
    customer = normalize_name(customer_name)

    # Score the customer against all spellings (about 13,000).
    scores = [score_name(customer, listed) for listed in sanctions["normalized"]]

    results = sanctions.copy()
    results["score"] = [score for score, _ in scores]
    results["matched_on"] = [matched_on for _, matched_on in scores]

    # Best score first, then keep only the best spelling of each person.
    results = results.sort_values("score", ascending=False)
    results = results.drop_duplicates(subset="id")
    return results.head(top_n).reset_index(drop=True)


def main():
    sanctions = load_sanctions()
    examples = [
        "Alexei Oleksin",            # middle name missing
        "OLEKSIN Aleksej",           # surname first, other spelling
        "Alexei Petrovich Oleksin",  # different middle name!
        "Jonas Petraitis",           # ordinary Lithuanian name
    ]
    for customer in examples:
        print(f"Customer: {customer}")
        matches = find_matches(customer, sanctions)
        print(matches[["listed_name", "score", "matched_on", "program_ids"]].to_string(index=False))
        print()


if __name__ == "__main__":
    main()
