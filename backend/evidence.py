"""Checks quotes against the request and finds vague words."""

import re

from models import Result

VAGUE = [
    "modern",
    "simple",
    "asap",
    "soon",
    "quickly",
    "quick",
    "nice",
    "clean",
    "user-friendly",
    "professional",
    "basic",
    "some",
    "a few",
    "etc",
    "affordable",
    "attractive",
    "fast",
]


def verify(result: Result, text: str) -> Result:
    """Assumption Guard: a finding keeps its status only if its quote is really in the request."""
    for f in result.findings:
        words = f.quote.split()
        pattern = r"(?<!\w)" + r"\s+".join(map(re.escape, words)) + r"(?!\w)"
        match = re.search(pattern, text, re.I) if words and f.status != "Missing" else None
        if match:
            f.quote = match.group(0)
        else:
            f.status, f.quote = "Missing", ""
    return result


def find_vague(text: str) -> list[str]:
    return [w for w in VAGUE if re.search(rf"\b{re.escape(w)}\b", text, re.I)]
