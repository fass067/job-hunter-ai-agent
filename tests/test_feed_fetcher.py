from pathlib import Path
from unittest.mock import Mock, patch

from src.feed_fetcher import collect_new_matches, fetch_remotive_jobs


@patch("src.feed_fetcher.requests.get")
def test_fetch_remotive_jobs_normalizes_response(mock_get):
    mock_resp = Mock()
    mock_resp.json.return_value = {
        "jobs": [
            {
                "title": "Python Automation Engineer",
                "company_name": "Acme",
                "candidate_required_location": "Worldwide",
                "description": "Build n8n and Python workflows.",
                "url": "https://example.com/job/1",
            }
        ]
    }
    mock_get.return_value = mock_resp

    jobs = fetch_remotive_jobs(limit=10)
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Python Automation Engineer"
    assert jobs[0]["location"] == "Worldwide"


def test_collect_new_matches_deduplicates_seen_urls(tmp_path: Path):
    seen_file = tmp_path / "seen.json"
    items = [
        {
            "title": "French Support Remote",
            "description": "Worldwide EMEA",
            "location": "Worldwide",
            "url": "https://example.com/1",
        },
        {
            "title": "Python US Only",
            "description": "Remote US only",
            "location": "USA",
            "url": "https://example.com/2",
        },
    ]

    first_run = collect_new_matches(items, seen_file, min_score=4)
    assert len(first_run) == 1
    assert first_run[0]["url"] == "https://example.com/1"

    second_run = collect_new_matches(items, seen_file, min_score=4)
    assert len(second_run) == 0
