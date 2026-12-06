from unittest.mock import Mock, patch

from src.freelance_fetcher import fetch_reddit_hiring


@patch("src.freelance_fetcher.requests.get")
def test_fetch_reddit_hiring_keeps_only_hiring_posts(mock_get):
    mock_resp = Mock()
    mock_resp.json.return_value = {
        "data": {
            "children": [
                {
                    "data": {
                        "title": "[Hiring] Need Python & n8n automation developer",
                        "author": "client1",
                        "selftext": "Remote worldwide paid gig",
                        "permalink": "/r/forhire/comments/abc/hiring_dev/",
                    }
                },
                {
                    "data": {
                        "title": "[For Hire] Video editor available",
                        "author": "dev2",
                        "selftext": "Hire me",
                        "permalink": "/r/forhire/comments/xyz/for_hire/",
                    }
                },
            ]
        }
    }
    mock_get.return_value = mock_resp

    posts = fetch_reddit_hiring("forhire", limit=10)
    assert len(posts) == 1
    assert posts[0]["source"] == "reddit_r_forhire"
    assert posts[0]["url"] == "https://www.reddit.com/r/forhire/comments/abc/hiring_dev/"
