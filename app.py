from __future__ import annotations

from datetime import datetime, timezone

from flask import Flask, redirect, render_template, url_for

from tracker.analytics import hourly_distribution, summarize_activity
from tracker.jobs import run_collection_cycle
from tracker.storage import init_db, latest_run, load_all_posts, load_posts

app = Flask(__name__)
init_db()


@app.get("/")
def index():
    posts_24h = [dict(r) for r in load_posts(hours_back=24)]
    all_posts = [dict(r) for r in load_all_posts()]
    summary = summarize_activity(all_posts)
    distribution = hourly_distribution(all_posts)

    grouped = {}
    for row in posts_24h:
        grouped.setdefault(row["portfolio"], []).append(row)

    return render_template(
        "index.html",
        now=datetime.now(timezone.utc),
        latest_run=latest_run(),
        summary=summary,
        posts_24h=grouped,
        hourly=distribution,
    )


@app.post("/run-now")
def run_now():
    run_collection_cycle()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
