"""Web server: routes and error messages."""

import json
import logging
import os

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

load_dotenv()  # read backend/.env before the other modules use it

from basic import analyze_basic
from evidence import find_vague, verify
from gemini import ask_gemini
from models import Ask
from rate_limit import hits, limit  # noqa: F401 (tests reset hits)

log = logging.getLogger("briefready")

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGIN", "http://localhost:5173").split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.exception_handler(RequestValidationError)
async def bad_input(_, __):
    return JSONResponse(
        {
            "detail": "Enter a project request of 20 to 5,000 characters, with a few words of detail."
        },
        422,
    )


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/api/analyze")
async def analyze(body: Ask, request: Request):
    ip = request.headers.get("x-forwarded-for", request.client.host).split(",")[0].strip()
    limit(ip, 5, 60)
    limit("everyone", 300, 86400)
    mode = "ai"
    try:
        if not os.getenv("GEMINI_API_KEY"):
            raise KeyError("GEMINI_API_KEY")
        result = await ask_gemini(body.text)
    except (httpx.HTTPError, KeyError, IndexError, ValidationError, json.JSONDecodeError) as e:
        code = e.response.status_code if isinstance(e, httpx.HTTPStatusError) else ""
        log.error("AI failed, using basic check: %s %s", type(e).__name__, code)
        mode, result = "basic", analyze_basic(body.text)
    result = verify(result, body.text)
    return {"mode": mode, **result.model_dump(), "vague": find_vague(body.text)}
