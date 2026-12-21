"""Clean up names so that small writing differences don't hide a match."""
import re
import unicodedata

# A few letters that don't split into "base letter + accent",
# so the accent-stripping step below can't simplify them on its own.
SPECIAL_LETTERS = {"ł": "l", "ø": "o", "đ": "d", "ß": "ss", "æ": "ae", "ı": "i"}


def normalize_name(name):
    """Return a simplified version of a name for comparing.

    Example: "  José-María  O'Neil " -> "jose maria o neil"
    """
    # 1. Lowercase: "IVANOV" and "Ivanov" become the same.
    name = name.lower()

    # 2. Replace the special letters from the table above.
    for letter, replacement in SPECIAL_LETTERS.items():
        name = name.replace(letter, replacement)

    # 3. Strip accents: "é" -> "e", "š" -> "s".
    #    NFKD splits "é" into two characters: "e" + an accent mark.
    #    Then we keep every character that is not an accent mark.
    name = unicodedata.normalize("NFKD", name)
    name = "".join(ch for ch in name if not unicodedata.combining(ch))

    # 4. Replace punctuation (anything that is not a letter, digit or space) with a space:
    #    "Jean-Pierre" -> "jean pierre".
    name = re.sub(r"[^\w\s]", " ", name)

    # 5. Collapse spaces: several spaces become one, and spaces at the ends are removed.
    name = " ".join(name.split())

    return name
