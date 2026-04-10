"""Run 24-hour scrape cycles and persistence."""

from __future__ import annotations

from tracker.scraper import scrape_all
from tracker.storage import close_run, create_run, upsert_posts


def run_collection_cycle() -> tuple[int, int]:
    run_id = create_run(notes="24h public-page scrape")
    inserted = 0
    try:
        inserted = upsert_posts(scrape_all())
        close_run(run_id, status="success", notes=f"Inserted {inserted} new records")
        return run_id, inserted
    except Exception as exc:
        close_run(run_id, status="failed", notes=str(exc))
        raise
