from src.job_filter import filter_opportunities, is_geo_blocked, score_opportunity


def test_blocks_morocco_only_even_with_french():
    res = score_opportunity(
        title="French Customer Support",
        description="Remote support role, Morocco only.",
        location="Morocco",
    )
    assert res["eligible"] is False
    assert res["reason"] == "geo_blocked"


def test_blocks_us_only_for_n8n():
    assert is_geo_blocked("Looking for n8n + Python dev (US only)") is True


def test_scores_relevant_remote_opportunity():
    res = score_opportunity(
        title="French AI Evaluator & Python Automation",
        description="Remote worldwide role using n8n and Python.",
        location="EMEA / Turkey",
    )
    assert res["eligible"] is True
    assert int(res["score"]) >= 10
    assert "n8n" in res["matched_keywords"]


def test_filter_opportunities_sorts_and_filters():
    items = [
        {"title": "Senior Java US Only", "description": "Remote US only", "url": "1"},
        {"title": "Warehouse Worker", "description": "Local physical job", "url": "2"},
        {"title": "French Support Remote", "description": "Worldwide EMEA", "url": "3"},
        {"title": "n8n Python Freelance Gig", "description": "Remote automation", "url": "4"},
    ]
    filtered = filter_opportunities(items, min_score=4)
    assert len(filtered) == 2
    assert filtered[0]["url"] == "3"
    assert filtered[1]["url"] == "4"


def test_blocks_usa_canada_location_without_only():
    res = score_opportunity(
        title="Customer Service Representative",
        description="Remote support role.",
        location="USA, Canada",
    )
    assert res["eligible"] is False
    assert res["reason"] == "geo_blocked"


def test_ai_keyword_does_not_match_inside_email():
    res = score_opportunity(
        title="Office Clerk",
        description="Send an email with details.",
        location="Worldwide",
    )
    assert "ai" not in res["matched_keywords"]


def test_blocks_single_country_non_open_location():
    res = score_opportunity(
        title="Data Analyst",
        description="Remote Python role.",
        location="Japan, South Korea",
    )
    assert res["eligible"] is False
    assert res["reason"] == "geo_blocked"


def test_blocks_single_country_non_open_location():
    res = score_opportunity(
        title="Data Analyst",
        description="Remote Python role.",
        location="Japan, South Korea",
    )
    assert res["eligible"] is False
    assert res["reason"] == "geo_blocked"


def test_blocks_single_country_non_open_location():
    res = score_opportunity(
        title="Data Analyst",
        description="Remote Python role.",
        location="Japan, South Korea",
    )
    assert res["eligible"] is False
    assert res["reason"] == "geo_blocked"


def test_blocks_single_country_non_open_location():
    res = score_opportunity(
        title="Data Analyst",
        description="Remote Python role.",
        location="Japan, South Korea",
    )
    assert res["eligible"] is False
    assert res["reason"] == "geo_blocked"
