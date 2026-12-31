"""Run `python check_key.py` to save your Gemini key and test it."""

from pathlib import Path

import httpx

key = input("Paste your Gemini API key and press Enter: ").strip().strip("\"'")
Path(__file__).with_name(".env").write_text(
    f"GEMINI_API_KEY={key}\nALLOWED_ORIGIN=http://localhost:5173\n"
)
for model in ("gemini-3.8-flash", "gemini-3.5-flash-lite"):
    try:
        r = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": key},
            json={"contents": [{"parts": [{"text": "Say OK"}]}]},
            timeout=60,
        )
        print(
            model,
            "-> WORKING"
            if r.is_success
            else f"-> FAILED {r.status_code}: {r.json().get('error', {}).get('message')}",
        )
    except Exception as e:
        print(model, "-> could not connect:", type(e).__name__)
