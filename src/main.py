import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

from src.feed_fetcher import collect_new_matches, fetch_remotive_jobs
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch and filter new remote opportunities.")
    parser.add_argument("--json", action="store_true", help="Output JSON for n8n")
    parser.add_argument("--min-score", type=int, default=4, help="Minimum score threshold")
    parser.add_argument(
        "--seen-file",
        default="data/seen_urls.json",
        help="Path to deduplication JSON file",
    )
    args = parser.parse_args()

    raw_items = gather_all_sources()
    matches = collect_new_matches(raw_items, Path(args.seen_file), min_score=args.min_score)

    if args.json:
        clean = [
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
        print(json.dumps(clean, ensure_ascii=False))
    else:
        print(f"Fetched: {len(raw_items)} | New matches: {len(matches)}")
        for m in matches[:15]:
            print(f"- [{m['score']}][{m['source']}] {m['title']} ({m['location']}) -> {m['url']}")


if __name__ == "__main__":
    main()
