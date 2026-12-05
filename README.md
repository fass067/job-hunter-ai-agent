# Job Hunter AI Agent

Automated remote job & freelance opportunity watcher built with Python, n8n, and AI scoring.

## Features
- Filters out geo-locked false positives (e.g., US-only, Morocco-only).
- Scores opportunities for French/English/Turkish remote roles, Python/n8n automation, and AI evaluation.
- Designed to feed structured JSON into an n8n workflow for Telegram/Gmail alerts.

## Setup
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python3 -m pytest -v
