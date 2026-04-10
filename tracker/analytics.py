"""Frequency and posting-window analytics for dashboard display."""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime
from typing import Dict, Iterable, List


def summarize_activity(rows: Iterable[dict]) -> Dict[str, dict]:
    summary: Dict[str, dict] = defaultdict(lambda: {
        "total_posts": 0,
        "platforms": Counter(),
        "hours": Counter(),
    })

    for row in rows:
        name = row["portfolio"]
        summary[name]["total_posts"] += 1
        summary[name]["platforms"][row["platform"]] += 1

        posted_at = row["posted_at"]
        if posted_at:
            try:
                hour = datetime.fromisoformat(posted_at.replace("Z", "+00:00")).hour
                summary[name]["hours"][hour] += 1
            except Exception:
                continue

    cooked: Dict[str, dict] = {}
    for name, payload in summary.items():
        best_windows = [f"{h:02d}:00" for h, _ in payload["hours"].most_common(3)]
        cooked[name] = {
            "total_posts": payload["total_posts"],
            "active_platforms": sorted(payload["platforms"].keys()),
            "platform_breakdown": dict(payload["platforms"]),
            "best_windows": best_windows,
        }

    return cooked


def hourly_distribution(rows: Iterable[dict]) -> List[int]:
    counts = [0] * 24
    for row in rows:
        posted_at = row["posted_at"]
        if not posted_at:
            continue
        try:
            hour = datetime.fromisoformat(posted_at.replace("Z", "+00:00")).hour
            counts[hour] += 1
        except Exception:
            continue
    return counts
