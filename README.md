# BriefReady
Paste a client request, see what is Confirmed, Unclear or Missing (with the client's own words), then edit and copy the brief, checklist and questions.

## Run locally (Node 22+, Python 3.12+, a Gemini API key from Google AI Studio)
Backend:

    cd backend
    python -m venv .venv
    .venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python check_key.py           # paste your key; it is saved to .env and tested
    uvicorn main:app --no-server-header

Frontend (second terminal): `cd frontend && npm install && npm run dev`, then open http://localhost:5173

If the AI is busy the app tries a lighter model, then a labelled rule-based check.

## Deploy
1. Push this folder to GitHub.
2. Render: New > Web Service > your repo. Root directory `backend`. Build `pip install -r requirements.txt`.
   Start `uvicorn main:app --host 0.0.0.0 --port $PORT --no-server-header`.
   Environment: `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-3.8-flash`, `PYTHON_VERSION=3.12.8`.
3. Vercel: Add New > Project > same repo. Root directory `frontend`. Environment `VITE_API_URL=https://YOUR-SERVICE.onrender.com` (no trailing slash).
4. In Render add `ALLOWED_ORIGIN=https://YOUR-APP.vercel.app` (no trailing slash) and redeploy.

## Code map
backend: `main.py` routes, `models.py` data shapes, `gemini.py` AI call, `evidence.py` quote and vague-word checks, `rate_limit.py` spam protection.
frontend/src: `App.jsx` main screen, `components/` screen parts, `draft.js` builds the brief, `constants.js` settings.

## How it works
React (Vite, Tailwind) -> FastAPI `POST /api/analyze` -> Gemini (JSON schema) -> Pydantic validation -> Python check that each quote exists in the request. A finding with no matching quote becomes Missing. Vague words come from a fixed list. The brief is built from the findings.

## Security
Key only on the server; no accounts, database or admin page, so no passwords are stored. Input limits, rate limit (5/min per IP, 300/day in total), restricted CORS, API docs off, generic errors, HTTPS on Vercel and Render.
Limits: the IP limit can be bypassed with a forged header (the daily cap still applies); rate counts reset on restart.

## Testing
`pip install pytest && python -m pytest` in `backend`: 5 tests (evidence check and repeat use, bad input, hidden errors and rate limit, docs off). The Gemini call is faked in tests.

## Privacy and disclosure
The app saves nothing, but request text goes to Google Gemini, whose data terms apply. Built with AI coding assistance (Claude). Planning was discussed with ChatGPT.

## Roadmap
1. Check quoted meaning, not only that the words exist.
2. Rank questions by effect on scope and delivery.
3. PDF/DOCX export.
