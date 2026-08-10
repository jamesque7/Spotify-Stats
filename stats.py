"""Turns raw Spotify data into tidy, chart-ready numbers.

Keeping this logic OUT of main.py (routes) and spotify.py (API calls) is the
"separation of concerns" idea from the plan: each file has one job. This file's
job is maths — take messy API data in, hand clean numbers out.
"""
from collections import defaultdict


def minutes_listened_by_day(recent):
    """Add up how many minutes were listened on each calendar day.

    `recent` is Spotify's "recently played" response. We return a shape that a
    chart can read directly:
        {"labels": ["2026-08-08", "2026-08-09"], "values": [6.8, 50.7]}

    NOTE: Spotify only returns your last ~50 plays, so for now this only covers
    the last day or two. Once we store plays in a database, this SAME function
    shape can be fed from the full history instead — the chart won't change.
    """
    minutes_per_day = defaultdict(float)  # any new day starts at 0.0 automatically

    for item in recent["items"]:
        # played_at looks like "2026-08-09T13:59:53.447Z"; the first 10 chars are
        # the date "2026-08-09". (This is the UTC day — good enough for now; using
        # the listener's local timezone is a refinement for later.)
        day = item["played_at"][:10]
        duration_ms = item["track"]["duration_ms"]
        minutes_per_day[day] += duration_ms / 60000  # ms -> minutes (1000 * 60)

    days = sorted(minutes_per_day)  # oldest day first, so the chart reads left->right
    minutes = [round(minutes_per_day[day], 1) for day in days]

    return {"labels": days, "values": minutes}
