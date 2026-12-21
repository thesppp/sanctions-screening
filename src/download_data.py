"""Download the EU Financial Sanctions list from OpenSanctions.

Dataset page: https://www.opensanctions.org/datasets/eu_fsf/
Free for non-commercial use.

Run from the project folder:  python -m src.download_data
"""
from pathlib import Path
from urllib.request import urlretrieve

URL = "https://data.opensanctions.org/datasets/latest/eu_fsf/targets.simple.csv"
DEST = Path("data") / "targets.simple.csv"


def main():
    # Always download a fresh copy: the sanctions list is updated often,
    # and screening against an old list could miss newly sanctioned people.
    DEST.parent.mkdir(exist_ok=True)
    print(f"Downloading {URL} ...")
    urlretrieve(URL, DEST)
    lines = DEST.read_text(encoding="utf-8").splitlines()
    print(f"Saved {len(lines) - 1} rows to {DEST}")  # -1: don't count the header line


if __name__ == "__main__":
    main()
