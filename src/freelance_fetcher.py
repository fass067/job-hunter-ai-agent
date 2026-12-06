from typing import Dict, List

import requests


def fetch_reddit_hiring(
    subreddit: str = "forhire", limit: int = 25, timeout: int = 15
) -> List[Dict[str, str]]:
    url = f"https://www.reddit.com/r/{subreddit}/new.json"
    response = requests.get(
        url,
        params={"limit": limit},
        headers={"User-Agent": "macos:job-hunter-ai-agent:v0.2 (by /u/fass067)"},
        timeout=timeout,
    )
    response.raise_for_status()
    children = response.json().get("data", {}).get("children", [])

    items: List[Dict[str, str]] = []
    for child in children:
        post = child.get("data", {})
        title = str(post.get("title", ""))
        if "[hiring]" not in title.lower():
            continue
        permalink = str(post.get("permalink", ""))
        items.append(
            {
                "title": title,
                "company": str(post.get("author", "")),
                "location": "Remote",
                "description": str(post.get("selftext", "")),
                "url": f"https://www.reddit.com{permalink}" if permalink else "",
                "source": f"reddit_r_{subreddit}",
            }
        )
    return items
