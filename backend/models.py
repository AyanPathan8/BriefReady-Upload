"""Shapes of the data going in and out."""

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Ask(BaseModel):
    text: str = Field(max_length=5000)

    @field_validator("text")
    @classmethod
    def meaningful(cls, v):
        v = v.strip()
        if len(v) < 20 or len(re.findall(r"[A-Za-z]{2,}", v)) < 4:
            raise ValueError("too short")
        return v


class Finding(BaseModel):
    category: Literal["deliverable", "feature", "date", "constraint", "responsibility", "other"]
    status: Literal["Confirmed", "Unclear", "Missing"]
    detail: str
    quote: str = ""


class Result(BaseModel):
    findings: list[Finding]
    questions: list[str]
