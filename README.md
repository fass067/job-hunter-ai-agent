# Job Hunter AI Agent

Automated remote job watcher combining Python API aggregation, strict allowlist geo-filtering, n8n orchestration, Google Gemini AI screening, and real-time Telegram alerts.

## Architecture
- **Python Collectors (`src/`)**: Fetches live remote roles from Remotive, Jobicy, and Himalayas APIs.
- **Allowlist Geo Filter & Scorer (`src/job_filter.py`)**: Blocks country-locked roles and ranks open Worldwide/EMEA/Türkiye roles with word-boundary scoring.
- **Deduplication & Webhook Push (`src/main.py`)**: Tracks seen URLs and delivers only new matches to an n8n Production webhook.
- **n8n + Gemini AI + Telegram (`workflows/job_hunter_n8n.json`)**: Caps batch size for Free Tier limits, evaluates fit + drafts outreach via Gemini, filters for `OUI`, and alerts Telegram.

## Quick Start
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python3 -m pytest -v

## Continuous Watch Mode (every 30 min)
    ./scripts/watch.sh http://localhost:5678/webhook/job
