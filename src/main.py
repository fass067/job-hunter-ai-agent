import argparse, json, os, sys
from pathlib import Path
from typing import Dict, List
import requests

from src.feed_fetcher import collect_new_matches, fetch_remotive_jobs
from src.freelance_fetcher import fetch_reddit_hiring
from src.job_filter import filter_opportunities
from src.job_sources import (
    fetch_himalayas_jobs,
    fetch_jobicy_jobs,
    fetch_weworkremotely_jobs,
)

PORTFOLIO_URL = "https://fass067.github.io"


def gather_all_sources() -> List[Dict[str, str]]:
    collected: List[Dict[str, str]] = []
    for name, fn in [
        ("remotive", lambda: fetch_remotive_jobs(limit=50)),
        ("jobicy", lambda: fetch_jobicy_jobs(count=30)),
        ("himalayas", lambda: fetch_himalayas_jobs(limit=30)),
        ("weworkremotely", lambda: fetch_weworkremotely_jobs(limit=30)),
        ("reddit_forhire", lambda: fetch_reddit_hiring(subreddit="forhire", limit=25)),
        ("reddit_hiring", lambda: fetch_reddit_hiring(subreddit="hiring", limit=25)),
    ]:
        try:
            collected.extend(fn())
        except Exception as exc:
            print(f"[warn] {name} failed: {exc}", file=sys.stderr)
    return collected


def build_quick_pitch(opp: Dict[str, object]) -> str:
    kw_raw = opp.get("matched_keywords", [])
    kws = {str(x).lower() for x in kw_raw} if isinstance(kw_raw, list) else {str(kw_raw).lower()}
    title = str(opp.get("title", "")).strip()

    if kws & {"esp32", "arduino", "iot", "embedded", "firmware"}:
        return (
            f"Hi! I saw your post ({title}). I'm a final-year Electrical & Electronics "
            f"Engineering student specializing in ESP32/Arduino debugging, sensors, OLED/relays, "
            f"and Wokwi simulation. Portfolio & demos: {PORTFOLIO_URL} — happy to take a quick look!"
        )
    if kws & {"n8n", "whatsapp", "chatbot", "rag", "workflow", "automation", "llm"}:
        return (
            f"Hi! I saw your post ({title}). I build clean n8n AI workflows & 24/7 WhatsApp/"
            f"Instagram chatbots (OpenAI/Gemini/Claude, RAG, Google Sheets & Calendar) with full "
            f"JSON ownership. Portfolio: {PORTFOLIO_URL} — happy to map out a fast solution!"
        )
    return (
        f"Hi! I'm interested in {title}. I'm a final-year Electrical & Electronics Engineering "
        f"student skilled in Python, n8n AI automation, and embedded systems (EN/FR/TR). "
        f"Portfolio: {PORTFOLIO_URL} — available to discuss details!"
    )


def send_telegram(opportunities: List[Dict[str, object]]) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        raise RuntimeError("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID")
    endpoint = f"https://api.telegram.org/bot{token}/sendMessage"
    for m in opportunities[:10]:
        kw = m.get("matched_keywords", "")
        if isinstance(kw, list):
            kw = ", ".join(str(x) for x in kw)
        pitch = build_quick_pitch(m)
        text = (
            f"OUI [{m.get('score', '')}] {m.get('title', '')}\n"
            f"Entreprise : {m.get('company', 'N/A')} ({m.get('location', 'Remote')})\n"
            f"Source : {m.get('source', '')}\n"
            f"Mots-cles : {kw}\n"
            f"{m.get('url', '')}\n\n"
            f"Brouillon rapide :\n{pitch}"
        )
        r = requests.post(
            endpoint,
            json={"chat_id": chat_id, "text": text, "disable_web_page_preview": True},
            timeout=15,
        )
        r.raise_for_status()
    print(f"Sent {min(len(opportunities), 10)} alerts to Telegram")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--json", action="store_true")
    p.add_argument("--webhook", default="")
    p.add_argument("--telegram", action="store_true")
    p.add_argument("--ignore-seen", action="store_true")
    p.add_argument("--min-score", type=int, default=4)
    p.add_argument("--seen-file", default="data/seen_urls.json")
    args = p.parse_args()

    raw = gather_all_sources()
    matches = (
        filter_opportunities(raw, min_score=args.min_score)
        if args.ignore_seen
        else collect_new_matches(raw, Path(args.seen_file), min_score=args.min_score)
    )
    clean = [
        {k: m.get(k, "") for k in ("title", "company", "location", "source", "score", "matched_keywords", "url")}
        for m in matches
    ]

    if args.telegram and clean:
        send_telegram(clean)
    elif args.webhook and clean:
        r = requests.post(args.webhook, json={"count": len(clean), "opportunities": clean}, timeout=15)
        r.raise_for_status()
        print(f"Sent {len(clean)} opportunities to n8n (HTTP {r.status_code})")
    elif args.json:
        print(json.dumps(clean, ensure_ascii=False))
    else:
        print(f"Fetched: {len(raw)} | Matches: {len(clean)}")
        for m in clean[:10]:
            print(f"- [{m['score']}][{m['source']}] {m['title']} ({m['location']}) -> {m['url']}")


if __name__ == "__main__":
    main()