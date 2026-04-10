"""Public-page scraper that uses Playwright (no auth) and lightweight HTML parsing."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from typing import Iterable, List, Optional

from bs4 import BeautifulSoup
from dateutil import parser as date_parser
from playwright.sync_api import sync_playwright

from tracker.config import PORTFOLIOS, profile_url
from tracker.storage import PostRecord

ISO_DATETIME_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?(\.\d+)?Z?")


def _parse_datetime(value: str) -> Optional[datetime]:
    try:
        return date_parser.parse(value)
    except Exception:
        return None


def _extract_times_from_html(html: str) -> List[datetime]:
    matches = ISO_DATETIME_RE.findall(html)
    timestamps: List[datetime] = []
    # Re-run with full matches.
    for full_match in re.finditer(ISO_DATETIME_RE, html):
        parsed = _parse_datetime(full_match.group(0))
        if parsed:
            timestamps.append(parsed)
    return timestamps[:20]


def _extract_candidates(url: str, html: str) -> List[PostRecord]:
    soup = BeautifulSoup(html, "html.parser")
    texts: List[str] = []

    for tag in soup.select("article, [role='article'], h1, h2, h3, p")[:60]:
        text = tag.get_text(" ", strip=True)
        if len(text) >= 20:
            texts.append(text)

    datetimes = [
        _parse_datetime(t["datetime"])
        for t in soup.select("time[datetime]")[:40]
        if t.get("datetime")
    ]
    datetimes = [dt for dt in datetimes if dt]
    datetimes.extend(_extract_times_from_html(html))

    candidates: List[PostRecord] = []
    for idx, text in enumerate(texts[:10]):
        dt = datetimes[idx] if idx < len(datetimes) else None
        post_id = hashlib.sha1(f"{url}|{text[:120]}".encode("utf-8")).hexdigest()[:16]
        candidates.append(
            PostRecord(
                portfolio="",
                platform="",
                handle="",
                post_id=post_id,
                posted_at=dt,
                content_snippet=text[:300],
                source_url=url,
            )
        )
    return candidates


def scrape_profile(platform: str, handle: str, timeout_ms: int = 25_000) -> List[PostRecord]:
    url = profile_url(platform, handle)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 2400})
        page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
        page.wait_for_timeout(2500)
        html = page.content()
        browser.close()

    return _extract_candidates(url, html)


def scrape_all() -> Iterable[PostRecord]:
    for portfolio in PORTFOLIOS:
        for platform, handle in portfolio.handles.items():
            try:
                records = scrape_profile(platform, handle)
            except Exception as exc:
                fallback = PostRecord(
                    portfolio=portfolio.name,
                    platform=platform,
                    handle=handle,
                    post_id=f"error-{hashlib.md5(str(exc).encode()).hexdigest()[:8]}",
                    posted_at=None,
                    content_snippet=f"Scrape failed: {exc}",
                    source_url=profile_url(platform, handle),
                )
                yield fallback
                continue

            for record in records:
                record.portfolio = portfolio.name
                record.platform = platform
                record.handle = handle
                yield record
