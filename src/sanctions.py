"""Load the EU sanctions list into a table of names, ready for matching.

Run from the project folder to see a summary:  python -m src.sanctions
"""
from pathlib import Path

import pandas as pd

from src.names import normalize_name

SANCTIONS_FILE = Path("data") / "targets.simple.csv"


def load_sanctions(path=SANCTIONS_FILE):
    """Return one row per name variant (main name or alias) of each sanctioned person."""
    # dtype=str: read every column as text (so dates and IDs are not changed).
    # fillna(""): empty cells become "" instead of NaN ("not a number").
    df = pd.read_csv(path, dtype=str).fillna("")

    # Our customers are people, so we keep only persons (not companies or ships).
    df = df[df["schema"] == "Person"]

    # Put the main name and the aliases together in one list per person:
    # "Alexei OLEKSIN" + "Aleksej OLEKSIN;Aliaksey ALEKSIN" -> ["Alexei OLEKSIN", "Aleksej OLEKSIN", "Aliaksey ALEKSIN"]
    df["listed_name"] = (df["name"] + ";" + df["aliases"]).str.split(";")

    # explode: one row per list item, so each person gets one row per spelling.
    names = df.explode("listed_name")
    names["listed_name"] = names["listed_name"].str.strip()
    names["normalized"] = names["listed_name"].map(normalize_name)

    # Our customer names are written in Latin letters, so we keep only the
    # spellings that are fully Latin after normalizing (drops Cyrillic, Arabic, ...).
    names = names[names["normalized"].str.fullmatch(r"[a-z0-9 ]+")]

    # The same person can have two spellings that become identical after normalizing.
    names = names.drop_duplicates(subset=["id", "normalized"])

    columns = ["id", "name", "listed_name", "normalized", "birth_date", "countries", "program_ids"]
    return names[columns].reset_index(drop=True)


def main():
    names = load_sanctions()
    print(f"Sanctioned persons:   {names['id'].nunique()}")
    print(f"Name variants to check: {len(names)}")
    print()
    print("Example: all spellings of one person")
    example = names[names["name"] == "Alexei Ivanovich OLEKSIN"]
    print(example[["listed_name", "normalized", "program_ids"]].to_string(index=False))


if __name__ == "__main__":
    main()
