"""Simple in-memory spam protection."""

import time
from collections import defaultdict, deque

from fastapi import HTTPException

hits: dict[str, deque] = defaultdict(deque)


def limit(key: str, maximum: int, seconds: int):
    now, q = time.time(), hits[key]
    while q and q[0] <= now - seconds:
        q.popleft()
    if len(q) >= maximum:
        raise HTTPException(429, "Too many requests. Please wait a minute and try again.")
    q.append(now)
