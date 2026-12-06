from unittest.mock import Mock, patch

from src.job_sources import fetch_himalayas_jobs, fetch_jobicy_jobs


@patch("src.job_sources.requests.get")
def test_fetch_jobicy_jobs_normalizes_fields(mock_get):
    mock_resp = Mock()
    mock_resp.json.return_value = {
        "jobs": [
            {
                "jobTitle": "French Customer Support",
                "companyName": "GlobalCo",
                "jobGeo": "EMEA",
                "jobDescription": "Remote French and English support.",
                "url": "https://jobicy.com/jobs/1",
            }
        ]
    }
    mock_get.return_value = mock_resp

    jobs = fetch_jobicy_jobs(count=5)
    assert len(jobs) == 1
    assert jobs[0]["source"] == "jobicy"
    assert jobs[0]["location"] == "EMEA"


@patch("src.job_sources.requests.get")
def test_fetch_himalayas_jobs_normalizes_empty_restrictions_to_worldwide(mock_get):
    mock_resp = Mock()
    mock_resp.json.return_value = {
        "jobs": [
            {
                "title": "Python Automation Engineer",
                "companyName": "DataFlow",
                "locationRestrictions": [],
                "description": "Work with n8n and Python.",
                "applicationLink": "https://himalayas.app/jobs/2",
            }
        ]
    }
    mock_get.return_value = mock_resp

    jobs = fetch_himalayas_jobs(limit=5)
    assert len(jobs) == 1
    assert jobs[0]["location"] == "Worldwide"
    assert jobs[0]["source"] == "himalayas"
