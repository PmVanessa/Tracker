# Tracker

Public social profile tracker for 6 portfolios, built for a no-auth/no-API workflow.

## What it does
- Scrapes public profile pages as a guest visitor (no login cookies, no API keys).
- Tracks discovered posts and timestamps in SQLite.
- Shows one dashboard for all portfolios with:
  - recent posts (last 24h discoveries)
  - active platforms
  - posting frequency and posting windows
- Supports manual run (`/run-now`) and can be scheduled every 24h.

## Tracked portfolios
- DOTTEQ Communications
- JEC (Jet Exclusive Concierge)
- Unedited Plug
- WayGenie
- Unedited Daily
- Quadri Aminu

Handles are defined in `tracker/config.py`.

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
python app.py
```
Open http://127.0.0.1:5000

## 24-hour collection
The dashboard includes a **Run scrape now** button. To automate every 24 hours, use cron:

```bash
0 0 * * * cd /workspace/Tracker && /path/to/.venv/bin/python -c "from tracker.jobs import run_collection_cycle; run_collection_cycle()"
```

Adjust schedule as needed for your preferred timezone and cadence.

## Notes on public scraping
Social platforms can rate-limit, hide content behind JavaScript, or change markup. This app stores failures as records so dashboards still show status per profile.
