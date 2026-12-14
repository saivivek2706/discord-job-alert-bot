from conftest import run
from jobbot.http import HttpClient
from jobbot.sources import build_sources
from jobbot.sources.public_boards import (
    ArbeitnowSource,
    RemotiveSource,
    parse_arbeitnow,
    parse_remotive,
)


def test_parse_arbeitnow_public_feed():
    jobs = parse_arbeitnow({"data": [{
        "slug": "backend-engineer-acme",
        "title": "Backend Engineer",
        "company_name": "Acme",
        "location": "Bengaluru",
        "remote": False,
        "url": "https://arbeitnow.com/jobs/backend-engineer-acme",
        "created_at": "2026-12-13T10:00:00Z",
        "description": "<p>3-5 years of experience</p>",
    }]})
    assert len(jobs) == 1
    job = jobs[0]
    assert job.source == "arbeitnow"
    assert job.company == "Acme"
    assert job.location == "Bengaluru"
    assert (job.yoe_min, job.yoe_max) == (3.0, 5.0)


def test_parse_remotive_public_feed():
    jobs = parse_remotive({"jobs": [{
        "id": 123,
        "title": "Java Developer",
        "company_name": "Remote Co",
        "candidate_required_location": "India",
        "url": "https://remotive.com/remote-jobs/software-dev/java-developer-123",
        "publication_date": "2026-12-13T10:00:00",
        "description": "<p>3+ years experience</p>",
    }]})
    assert len(jobs) == 1
    job = jobs[0]
    assert job.source == "remotive"
    assert job.remote is True
    assert job.location == "India"
    assert job.yoe_min == 3.0


def test_build_sources_registers_public_feeds():
    http = HttpClient(min_delay=0.01)
    sources = build_sources(http, ["arbeitnow", "remotive"], {})
    assert [source.name for source in sources] == ["arbeitnow", "remotive"]
    assert isinstance(sources[0], ArbeitnowSource)
    assert isinstance(sources[1], RemotiveSource)
    run(http.close())
