"""Additional keyless public job-board APIs: Arbeitnow and Remotive.

These sources complement (rather than scrape) Naukri, Indeed, Foundit, Cutshort,
Wellfound or Glassdoor. They expose public job feeds and require no user credentials.
"""

from __future__ import annotations

from typing import Any

from ..filters import parse_experience
from ..http import HttpClient
from ..models import Job, SearchQuery, REMOTE
from ..util import clean, parse_datetime, strip_html
from .base import FeedSource


def _experience(title: str, description: Any) -> tuple[float | None, float | None]:
    found = parse_experience(f"{title} {strip_html(description)}")
    return found if found else (None, None)


def parse_arbeitnow(payload: dict[str, Any]) -> list[Job]:
    """Parse Arbeitnow's public job-board API response."""
    jobs: list[Job] = []
    for item in payload.get("data") or []:
        if not isinstance(item, dict):
            continue
        title = clean(item.get("title"))
        url = clean(item.get("url"))
        job_id = str(item.get("slug") or item.get("id") or url)
        if not title or not url or not job_id:
            continue
        low, high = _experience(title, item.get("description"))
        remote = bool(item.get("remote"))
        location = clean(item.get("location")) or ("Remote" if remote else "")
        jobs.append(
            Job(
                source="arbeitnow",
                source_label="Arbeitnow",
                job_id=job_id,
                title=title,
                company=clean(item.get("company_name")),
                location=location,
                url=url,
                posted_at=parse_datetime(item.get("created_at")),
                remote=remote,
                yoe_min=low,
                yoe_max=high,
            )
        )
    return jobs


class ArbeitnowSource(FeedSource):
    name = "arbeitnow"
    label = "Arbeitnow"

    def __init__(self, http: HttpClient) -> None:
        super().__init__()
        self.http = http

    async def load(self) -> list[Job]:
        payload = await self.http.get_json("https://www.arbeitnow.com/api/job-board-api")
        return parse_arbeitnow(payload)


def parse_remotive(payload: dict[str, Any]) -> list[Job]:
    """Parse Remotive's public remote-jobs API response."""
    jobs: list[Job] = []
    for item in payload.get("jobs") or []:
        if not isinstance(item, dict):
            continue
        title = clean(item.get("title"))
        url = clean(item.get("url"))
        job_id = str(item.get("id") or url)
        if not title or not url or not job_id:
            continue
        low, high = _experience(title, item.get("description"))
        location = clean(item.get("candidate_required_location")) or "Worldwide"
        jobs.append(
            Job(
                source="remotive",
                source_label="Remotive",
                job_id=job_id,
                title=title,
                company=clean(item.get("company_name")),
                location=location,
                url=url,
                posted_at=parse_datetime(item.get("publication_date")),
                remote=True,
                yoe_min=low,
                yoe_max=high,
            )
        )
    return jobs


class RemotiveSource(FeedSource):
    name = "remotive"
    label = "Remotive"

    def __init__(self, http: HttpClient) -> None:
        super().__init__()
        self.http = http

    def supports(self, query: SearchQuery) -> bool:
        return REMOTE in query.workplaces

    async def load(self) -> list[Job]:
        payload = await self.http.get_json(
            "https://remotive.com/api/remote-jobs",
            params={"limit": 100},
        )
        return parse_remotive(payload)
