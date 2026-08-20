import re

# Keyword taxonomy for detecting "actively hiring for support" intent signal.
# Keys are the canonical category; values are phrases matched against job
# title + description. Keep phrases lowercase.
DEFAULT_TAXONOMY: dict[str, list[str]] = {
    "customer support": [
        "customer support",
        "support agent",
        "support specialist",
        "support representative",
        "customer service representative",
    ],
    "customer success": [
        "customer success",
        "customer success manager",
        "csm",
    ],
    "help desk": [
        "help desk",
        "helpdesk",
        "service desk",
    ],
    "technical support": [
        "technical support",
        "tech support",
        "support engineer",
    ],
}


def _to_pattern(phrase: str) -> re.Pattern[str]:
    # Word-boundary match so short phrases like "csm" don't match inside
    # unrelated words (e.g. "csmart").
    return re.compile(r"\b" + re.escape(phrase) + r"\b", re.IGNORECASE)


def match_keyword(
    text: str, taxonomy: dict[str, list[str]] = DEFAULT_TAXONOMY
) -> str | None:
    """Return the first matching taxonomy phrase found in `text`, or None."""
    if not text:
        return None
    for phrases in taxonomy.values():
        for phrase in phrases:
            if _to_pattern(phrase).search(text):
                return phrase
    return None
