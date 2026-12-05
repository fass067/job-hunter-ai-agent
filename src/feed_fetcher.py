import json
from pathlib import Path
from typing import Dict, List, Set

import requests

from src.job_filter import filter_opportunities

REMOTIVE_API_URL = "https://remotive.com/api/remote-jobs"


def fetch_remotive_jobs(limit: int = 50, timeout: int = 15) -> List[Dict[str, str]]:
    response = requests.get(
        REMOTIVE_API_URL,
        params={"limit": limit},
        headers={"User-Agent": "job-hunter-ai-agent/0.1"},
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    jobs = payload.get("jobs", [])

    normalized: List[Dict[str, str]] = []
    for job in jobs:
        normalized.append(
            {
                "title": str(job.get("title", "")),
                "company": str(job.get("company_name", "")),
                "location": str(job.get("candidate_required_location", "")),
                "description": str(job.get("description", "")),
                "url": str(job.get("url", "")),
                "source": "remotive",
            }
        )
    return normalized


def load_seen_urls(seen_path: Path) -> Set[str]:
    if not seen_path.exists():
        return set()
    data = json.loads(seen_path.read_text(encoding="utf-8"))
    return set(str(u) for u in data)


def save_seen_urls(seen_path: Path, urls: Set[str]) -> None:
    seen_path.parent.mkdir(parents=True, exist_ok=True)
    seen_path.write_text(json.dumps(sorted(urls), indent=2), encoding="utf-8")


def collect_new_matches(
    items: List[Dict[str, str]], seen_path: Path, min_score: int = 4
) -> List[Dict[str, object]]:
    seen = load_seen_urls(seen_path)
    filtered = filter_opportunities(items, min_score=min_score)
    new_matches = [item for item in filtered if item.get("url") and item["url"] not in seen]

    if new_matches:
        updated_seen = seen.union(str(item["url"]) for item in new_matches)
        save_seen_urls(seen_path, updated_seen)

    return new_matches


if __name__ == "__main__":
    raw_jobs = fetch_remotive_jobs(limit=50)
    matches = collect_new_matches(raw_jobs, Path("data/seen_urls.json"), min_score=4)
    print(f"Fetched: {len(raw_jobs)} | New matches: {len(matches)}")
    for m in matches[:10]:
        print(f"- [{m['score']}] {m['title']} ({m['location']}) -> {m['url']}")
