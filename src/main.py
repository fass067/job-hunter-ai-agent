import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

import requests

from src.feed_fetcher import collect_new_matches, fetch_remotive_jobs
from src.job_filter import filter_opportunities
from src.job_sources import fetch_himalayas_jobs, fetch_jobicy_jobs


def gather_all_sources() -> List[Dict[str, str]]:
    collected: List[Dict[str, str]] = []
    fetchers = [
        ("remotive", lambda: fetch_remotive_jobs(limit=50)),
        ("jobicy", lambda: fetch_jobicy_jobs(count=30)),
        ("himalayas", lambda: fetch_himalayas_jobs(limit=30)),
    ]
    for name, fn in fetchers:
        try:
            collected.extend(fn())
        except Exception as exc:
            print(f"[warn] {name} failed: {exc}", file=sys.stderr)
    return collected


def serialize_matches(matches: List[Dict[str, object]]) -> List[Dict[str, object]]:
    return [
        {
            "title": m.get("title", ""),
            "company": m.get("company", ""),
            "location": m.get("location", ""),
            "source": m.get("source", ""),
            "score": m.get("score", 0),
            "matched_keywords": m.get("matched_keywords", []),
            "url": m.get("url", ""),
        }
        for m in matches
    ]


def push_to_webhook(webhook_url: str, payload: List[Dict[str, object]], timeout: int = 15) -> int:
    response = requests.post(
        webhook_url,
        json={"count": len(payload), "opportunities": payload},
        timeout=timeout,
    )
    response.raise_for_status()
    return response.status_code


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch and filter new remote opportunities.")
    parser.add_argument("--json", action="store_true", help="Output JSON to stdout")
    parser.add_argument("--webhook", default="", help="POST filtered opportunities to an n8n webhook URL")
    parser.add_argument("--ignore-seen", action="store_true", help="Skip deduplication (for testing)")
    parser.add_argument("--min-score", type=int, default=4, help="Minimum score threshold")
    parser.add_argument("--seen-file", default="data/seen_urls.json", help="Deduplication JSON path")
    args = parser.parse_args()

    raw_items = gather_all_sources()
    if args.ignore_seen:
        matches = filter_opportunities(raw_items, min_score=args.min_score)
    else:
        matches = collect_new_matches(raw_items, Path(args.seen_file), min_score=args.min_score)

    clean = serialize_matches(matches)

    if args.webhook and clean:
        status = push_to_webhook(args.webhook, clean)
        print(f"Sent {len(clean)} opportunities to n8n webhook (HTTP {status})")
    elif args.json:
        print(json.dumps(clean, ensure_ascii=False))
    else:
        print(f"Fetched: {len(raw_items)} | Matches: {len(clean)}")
        for m in clean[:15]:
            print(f"- [{m['score']}][{m['source']}] {m['title']} ({m['location']}) -> {m['url']}")


if __name__ == "__main__":
    main()
