import re
from typing import Dict, List

BLOCKED_GEO_PATTERNS: List[str] = [
    "us only", "usa only", "united states only", "must reside in the us",
    "us citizens only", "morocco only", "uk only", "canada only",
    "eu only", "eu citizens only", "schengen only",
]

BLOCKED_SENIORITY_PATTERNS: List[str] = [
    "senior", "sr", "staff", "principal", "director", "vp", "vice president",
    "head of", "chief", "cto", "cpo", "ceo", "cfo", "cio",
    "manager", "architect", "distinguished", "fellow",
    "tech lead", "team lead", "technical lead", "engineering lead",
    "lead engineer", "lead developer", "lead software", "lead data", "lead ai",
    "iii", "iv", "l5", "l6", "l7",
]

OPEN_GEO_HINTS: List[str] = [
    "worldwide", "anywhere", "emea", "global", "turkey", "türkiye", "international",
]

POSITIVE_WEIGHTS: Dict[str, int] = {
    "n8n": 4, "esp32": 4, "arduino": 4, "python": 3, "french": 3, "français": 3,
    "turkish": 3, "türkçe": 3, "turkey": 3, "türkiye": 3, "worldwide": 3,
    "iot": 3, "whatsapp": 3, "chatbot": 3, "embedded": 3, "firmware": 3, "rag": 3,
    "emea": 2, "remote": 2, "automation": 2, "ai": 2, "support": 2,
    "electrical": 2, "llm": 2, "workflow": 2,
}


def is_geo_blocked(text: str, location: str = "") -> bool:
    if any(p in text.lower() for p in BLOCKED_GEO_PATTERNS):
        return True
    loc = location.strip().lower()
    if not loc or loc == "remote":
        return False
    return not any(h in loc for h in OPEN_GEO_HINTS)


def is_seniority_blocked(title: str) -> bool:
    t = title.lower()
    return any(re.search(rf"\b{re.escape(p)}\b", t) for p in BLOCKED_SENIORITY_PATTERNS)


def score_opportunity(title: str, description: str, location: str = "") -> Dict[str, object]:
    combined = f"{title} {description} {location}".lower()
    if is_geo_blocked(combined, location=location):
        return {"eligible": False, "score": 0, "matched_keywords": [], "reason": "geo_blocked"}
    if is_seniority_blocked(title):
        return {"eligible": False, "score": 0, "matched_keywords": [], "reason": "seniority_blocked"}
    matched = [k for k in POSITIVE_WEIGHTS if re.search(rf"\b{re.escape(k)}\b", combined)]
    score = sum(POSITIVE_WEIGHTS[k] for k in matched)
    return {
        "eligible": score > 0,
        "score": score,
        "matched_keywords": sorted(matched),
        "reason": "ok" if score > 0 else "low_relevance",
    }


def filter_opportunities(items: List[Dict[str, str]], min_score: int = 3) -> List[Dict[str, object]]:
    results = []
    for item in items:
        ev = score_opportunity(item.get("title", ""), item.get("description", ""), item.get("location", ""))
        if ev["eligible"] and int(ev["score"]) >= min_score:
            results.append({**item, **ev})
    results.sort(key=lambda x: int(x["score"]), reverse=True)
    return results
