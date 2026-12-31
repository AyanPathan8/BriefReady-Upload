from fastapi.testclient import TestClient
import os

import httpx
import main
from models import Finding, Result

client = TestClient(main.app)
TEXT = "Build a modern website with a contact form for our bakery."


def fake(*findings):
    async def ask(_):
        return Result(
            findings=[
                Finding(category="feature", status="Confirmed", detail=d, quote=q)
                for d, q in findings
            ],
            questions=["When is it due?"],
        )

    return ask


def setup_function():
    os.environ["GEMINI_API_KEY"] = "test-only"
    main.hits.clear()


def test_evidence_guard(monkeypatch):
    monkeypatch.setattr(
        main, "ask_gemini", fake(("Form", "Contact  Form"), ("Shop", "online shop"))
    )
    for _ in range(2):
        data = client.post("/api/analyze", json={"text": TEXT}).json()
        assert [f["status"] for f in data["findings"]] == ["Confirmed", "Missing"]
        assert data["vague"] == ["modern"]


def test_bad_input():
    for body in [{}, {"text": ""}, {"text": "    "}, {"text": 5}, {"text": "a" * 6000}]:
        assert client.post("/api/analyze", json=body).status_code == 422


def test_failure_is_hidden_and_rate_limited(monkeypatch):
    async def boom(_):
        raise httpx.ConnectError("secret")

    monkeypatch.setattr(main, "ask_gemini", boom)
    codes = [client.post("/api/analyze", json={"text": TEXT}) for _ in range(6)]
    assert "secret" not in codes[0].text
    assert [r.status_code for r in codes] == [200] * 5 + [429]


def test_docs_off():
    assert client.get("/docs").status_code == 404


def test_works_without_key():
    del os.environ["GEMINI_API_KEY"]
    data = client.post("/api/analyze", json={"text": TEXT}).json()
    assert data["mode"] == "basic" and data["findings"] and data["questions"]
