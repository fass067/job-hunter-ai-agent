import re
from typing import Dict, List

BLOCKED_GEO_PATTERNS: List[str] = [
    "us only",
    "usa only",
    "united states only",
    "must reside in the us",
    "us citizens only",
    "morocco only",
    "uk only",
    "canada only",
    "eu only",
    "eu citizens only",
    "schengen only",
]

BLOCKED_EXACT_LOCATIONS: List[str] = [
    "us",
    "usa",
    "united states",
    "usa, canada",
    "canada",
    "uk",
    "united kingdom",
]

OPEN_GEO_HINTS: List[str] = [
    "worldwide",
    "anywhere",
    "emea",
    "global",
    "turkey",
    "türkiye",
]

POSITIVE_WEIGHTS: Dict[str, int] = {
    "n8n": 4,
    "python": 3,
    "french": 3,
    "français": 3,
    "turkish": 3,
    "türkçe": 3,
    "turkey": 3,
    "türkiye": 3,
    "worldwide": 3,
    "emea": 2,
    "remote": 2,
    "automation": 2,
    "ai": 2,
    "support": 2,
    "electrical": 2,
}


def is_geo_blocked(text: str, location: str = "") -> bool:
    normalized = text.lower()
    if any(pattern in normalized for pattern in BLOCKED_GEO_PATTERNS):
        return True

    loc = location.strip().lower()
    if not loc:
        return False

    has_open_hint = any(hint in loc for hint in OPEN_GEO_HINTS)
    if not has_open_hint:
        if loc in BLOCKED_EXACT_LOCATIONS:
            return True
        if any(tag in loc for tag in ("usa", "united states")):
            return True
    return False


def score_opportunity(title: str, description: str, location: str = "") -> Dict[str, object]:
    combined = f"{title} {description} {location}".lower()
    if is_geo_blocked(combined, location=location):
        return {
            "eligible": False,
            "score": 0,
            "matched_keywords": [],
            "reason": "geo_blocked",
        }

    matched: List[str] = []
    score = 0
    for keyword, weight in POSITIVE_WEIGHTS.items():
        if re.search(rf"\b{re.escape(keyword)}\b", combined):
            matched.append(keyword)
            score += weight

    return {
        "eligible": score > 0,
        "score": score,
        "matched_keywords": sorted(matched),
        "reason": "ok" if score > 0 else "low_relevance",
    }


def filter_opportunities(
    items: List[Dict[str, str]], min_score: int = 3
) -> List[Dict[str, object]]:
    results: List[Dict[str, object]] = []
    for item in items:
        evaluation = score_opportunity(
            title=item.get("title", ""),
            description=item.get("description", ""),
            location=item.get("location", ""),
        )
        if evaluation["eligible"] and int(evaluation["score"]) >= min_score:
            results.append({**item, **evaluation})

    results.sort(key=lambda x: int(x["score"]), reverse=True)
    return results
