from typing import Dict, List
import xml.etree.ElementTree as ET

import requests

JOBICY_API_URL = "https://jobicy.com/api/v2/remote-jobs"
HIMALAYAS_API_URL = "https://himalayas.app/jobs/api"
WWR_RSS_URL = "https://weworkremotely.com/remote-jobs.rss"
DEFAULT_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; job-hunter-ai-agent/0.3)"}


def fetch_jobicy_jobs(count: int = 30, timeout: int = 15) -> List[Dict[str, str]]:
    response = requests.get(
        JOBICY_API_URL,
        params={"count": count},
        headers=DEFAULT_HEADERS,
        timeout=timeout,
    )
    response.raise_for_status()
    jobs = response.json().get("jobs", [])

    normalized: List[Dict[str, str]] = []
    for job in jobs:
        normalized.append(
            {
                "title": str(job.get("jobTitle", "")),
                "company": str(job.get("companyName", "")),
                "location": str(job.get("jobGeo", "")),
                "description": str(job.get("jobDescription", "") or job.get("jobExcerpt", "")),
                "url": str(job.get("url", "")),
                "source": "jobicy",
            }
        )
    return normalized


def fetch_himalayas_jobs(limit: int = 30, timeout: int = 15) -> List[Dict[str, str]]:
    response = requests.get(
        HIMALAYAS_API_URL,
        params={"limit": limit},
        headers=DEFAULT_HEADERS,
        timeout=timeout,
    )
    response.raise_for_status()
    jobs = response.json().get("jobs", [])

    normalized: List[Dict[str, str]] = []
    for job in jobs:
        raw_loc = job.get("locationRestrictions", [])
        if isinstance(raw_loc, list):
            location = ", ".join(str(x) for x in raw_loc) if raw_loc else "Worldwide"
        else:
            location = str(raw_loc or "Worldwide")

        normalized.append(
            {
                "title": str(job.get("title", "")),
                "company": str(job.get("companyName", "")),
                "location": location,
                "description": str(job.get("description", "") or job.get("excerpt", "")),
                "url": str(job.get("applicationLink", "") or job.get("guid", "")),
                "source": "himalayas",
            }
        )
    return normalized


def fetch_weworkremotely_jobs(limit: int = 30, timeout: int = 15) -> List[Dict[str, str]]:
    response = requests.get(WWR_RSS_URL, headers=DEFAULT_HEADERS, timeout=timeout)
    response.raise_for_status()
    root = ET.fromstring(response.text)

    normalized: List[Dict[str, str]] = []
    for item in root.findall("./channel/item")[:limit]:
        raw_title = (item.findtext("title") or "").strip()
        if ":" in raw_title:
            company, title = [p.strip() for p in raw_title.split(":", 1)]
        else:
            company, title = "", raw_title
        region = (item.findtext("region") or "").strip() or "Worldwide"
        description = (item.findtext("description") or "").strip()
        url = (item.findtext("link") or "").strip()
        normalized.append(
            {
                "title": title,
                "company": company,
                "location": region,
                "description": description,
                "url": url,
                "source": "weworkremotely",
            }
        )
    return normalized