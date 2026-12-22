"""Turn a match score into a risk level for the analyst.

The thresholds are settings, not facts: a compliance team chooses them
by balancing missed matches against false positives (see src/evaluate.py).
"""

STRONG_MATCH = 95    # score >= 95: strong match
POSSIBLE_MATCH = 85  # score >= 85: possible match, needs review. Below: clear.

STRONG = "strong match"
POSSIBLE = "possible match"
CLEAR = "clear"


def risk_level(score, possible=POSSIBLE_MATCH, strong=STRONG_MATCH):
    """Return "strong match", "possible match" or "clear" for a score from 0 to 100."""
    # Check "clear" first, so a threshold above 95 still works:
    # with possible=97, a score of 96 is clear, not strong.
    if score < possible:
        return CLEAR
    if score >= strong:
        return STRONG
    return POSSIBLE
