"""Backup check used only when the AI is unavailable. Simple rules, no guessing."""

import re

from evidence import find_vague
from models import Finding, Result

TOPICS = {
    "Deadline": (
        r"deadline|\bby \w+day|\d+ (day|week|month)|january|february|march|april|june|july|august|september|october|november|december|\d{1,2}/\d{1,2}",
        "What is the exact deadline?",
    ),
    "Budget": (r"budget|price|cost|₹|\$|\brs\b|\binr\b", "What is the budget?"),
    "Content and materials": (
        r"content|photo|image|logo|text|copy",
        "Who will provide the text, images and logo?",
    ),
    "Target users": (r"customer|user|audience|visitor", "Who is this for?"),
    "Revisions and approval": (
        r"revision|approv|feedback|sign[- ]?off",
        "Who approves the work, and how many revisions are included?",
    ),
}
ASKING = (
    r"need|want|should|must|require|build|create|design|make|add|include|have|will|send|provide"
)


def analyze_basic(text: str) -> Result:
    findings, questions = [], []
    for sentence in filter(None, (s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text))):
        if not re.search(rf"\b({ASKING})", sentence, re.IGNORECASE):
            continue
        vague = find_vague(sentence)
        findings.append(
            Finding(
                category="feature",
                status="Unclear" if vague else "Confirmed",
                detail=sentence,
                quote=sentence,
            )
        )
        questions += [f'What exactly do you mean by "{word}"?' for word in vague]
    if findings:
        for name, (pattern, question) in TOPICS.items():
            if not re.search(pattern, text, re.IGNORECASE):
                findings.append(Finding(category="other", status="Missing", detail=name))
                questions.append(question)
    return Result(findings=findings, questions=list(dict.fromkeys(questions))[:8])
