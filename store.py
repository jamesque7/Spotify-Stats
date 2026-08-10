"""Database operations — reading and writing rows — for the Spotify Stats app.

This is separate from models.py on purpose:
  - models.py describes WHAT the tables look like (the Play columns).
  - store.py is the code that actually READS and WRITES rows.
Same "separation of concerns" idea as spotify.py (API calls) vs stats.py (maths).
"""
from collections import defaultdict

from models import SessionLocal, Play


def save_plays(recent):
    """Save any NEW plays from Spotify's recently-played into the database.

    Spotify's recently-played overlaps between calls (it's always "the last ~50"),
    so we must skip plays we've already stored, or we'd count them again and again.
    The played_at timestamp is our unique key for "have we seen this play before?".
    """
    session = SessionLocal()  # open a "workspace" to talk to the database

    # What's already stored? Pull every played_at we already have into a set
    # (a set makes "is X in here?" checks instant). In SQL this is roughly:
    #   SELECT played_at FROM plays;
    existing = {row[0] for row in session.query(Play.played_at).all()}

    for item in recent["items"]:
        played_at = item["played_at"]

        # Dedupe: if we've already stored this exact play, skip it. Without this
        # every page load would re-insert the same ~50 plays and inflate totals.
        # (played_at is also `unique=True` in the model, so the DB is a second
        #  line of defence — but checking here keeps us from throwing errors.)
        if played_at in existing:
            continue

        # Build one row, mapping Spotify's fields onto our columns. `duration_ms`
        # is the track length in milliseconds — we store it raw and convert to
        # minutes later, at read time, so we never lose precision.
        play = Play(
            played_at=played_at,
            track_name=item["track"]["name"],
            artist_name=item["track"]["artists"][0]["name"],
            durationMS=item["track"]["duration_ms"],
        )
        session.add(play)  # stage it — nothing is written to disk yet

        # Add it to our in-memory set too, so if the same played_at somehow
        # appears twice in ONE response we still only insert it once.
        existing.add(played_at)

    session.commit()  # write everything we staged in one go
    session.close()   # close the workspace


def minutes_by_day_from_db():
    """Sum minutes listened per calendar day, read from the whole stored history.

    Same output shape as stats.minutes_listened_by_day():
        {"labels": ["2026-08-08", "2026-08-09"], "values": [6.8, 50.7]}
    so the chart and template don't change — we've just swapped the DATA SOURCE
    from "Spotify's last ~50 plays" to "everything we've ever banked in the DB".
    As the app runs over days/weeks, this chart grows into a real trend.
    """
    session = SessionLocal()
    rows = session.query(Play.played_at, Play.durationMS).all()
    session.close()

    minutes_per_day = defaultdict(float)  # any new day starts at 0.0 automatically
    for played_at, duration_ms in rows:
        day = played_at[:10]                       # "2026-08-09T..." -> "2026-08-09"
        minutes_per_day[day] += duration_ms / 60000  # ms -> minutes (1000 * 60)

    days = sorted(minutes_per_day)  # oldest day first, so the chart reads left->right
    minutes = [round(minutes_per_day[day], 1) for day in days]

    return {"labels": days, "values": minutes}
