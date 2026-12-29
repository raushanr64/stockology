# Stockology Securities – Claude AI Chatbot

A starter customer-support chatbot using:
- FastAPI (Python backend)
- Anthropic Claude API
- HTML/CSS/JavaScript frontend
- Sentence Transformers + ChromaDB for retrieval-augmented generation (RAG)

## Important before use

This is a development starter, not an approved or production-ready Stockology service.
You only supplied the public website URL, not website-owner access. Obtain written
permission before crawling, embedding, branding, or integrating this project.
Review every extracted page and remove outdated, inaccurate, restricted or sensitive
content. Do not present unverified content as official company policy.

The chatbot must not provide personalised investment advice, trading signals,
guaranteed returns, or account-specific support. Do not collect credentials,
OTPs, PINs, CVVs, or sensitive customer information.

## Requirements

- Python 3.11 or 3.12 recommended
- Anthropic API account and API key
- Internet connection for initial package/model downloads

## Setup (Windows PowerShell)

From the project root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Edit `backend/.env` and add your Anthropic API key. Keep this file private.

## Index public website pages

Only after confirming you are authorised and checking the website's terms and
robots.txt, run:

```powershell
cd backend
python ingest.py          # sirf data/ folder
python ingest.py --crawl  # website bhi (permission ke baad)
```

The crawler has a page limit and delay. It skips pages disallowed by robots.txt.
Inspect the resulting knowledge base and verify its accuracy before answering users.

## Start the API

In the `backend` directory:

```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

API health: http://127.0.0.1:8000/health
API docs: http://127.0.0.1:8000/docs

## Start the frontend

Open a second terminal, go to the `frontend` directory:

```powershell
python -m http.server 5500
```

Open http://127.0.0.1:5500

## Production checklist

Before a real website launch:
1. Obtain written approval and the website source/admin access from the owner.
2. Deploy the backend on HTTPS hosting; do not use localhost in production.
3. Set `ALLOWED_ORIGINS` to the exact approved website origin.
4. Add rate limiting, abuse protection, logging with privacy controls, and monitoring.
5. Store secrets in the hosting provider's secret manager, not in source code.
6. Confirm current Claude model availability in Anthropic Console.
7. Verify all knowledge-base content with the company and add source/date metadata.
8. Have the company approve the chatbot's financial-services disclaimers and escalation flow.
9. Have the website administrator add the approved embed/widget code.

## Troubleshooting

- `ANTHROPIC_API_KEY` not configured: check `backend/.env`.
- Model not found: set `CLAUDE_MODEL` to a model ID currently available to your account.
- CORS error: update `ALLOWED_ORIGINS` and restart the backend.
- No RAG context: run `python ingest.py` after authorised crawling.
- First RAG request may download the embedding model and take longer.
