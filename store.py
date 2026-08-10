from collections import defaultdict

from models import SessionLocal, Play


def savePlays(recent):

    session = SessionLocal()

    existing = {row[0] for row in session.query(Play.playedAt).all()}

    for item in recent["items"]:
        playedAt = item["played_at"]

        if playedAt in existing: # Check if we have already stored this play.
            continue             # Without this spotify would store the same ~50 plays and inflate totals

        play = Play(
            playedAt=playedAt,
            trackName=item["track"]["name"],
            artistName=item["track"]["artists"][0]["name"],
            durationMS=item["track"]["duration_ms"], # Store the duration in ms and convert to minutes during analysis for precision
        )
        session.add(play)

        existing.add(playedAt)

    session.commit()
    session.close()

def minutesByDayFromDb():
    session = SessionLocal()
    rows = session.query(Play.playedAt, Play.durationMS).all()
    session.close()

    minutesPerDay = defaultdict(float)
    for playedAt, durationMS in rows:
        day = playedAt[:10]
        minutesPerDay[day] += durationMS / 60000

    days = sorted(minutesPerDay)
    minutes = [round(minutesPerDay[day], 1) for day in days]

    return {"labels": days, "values": minutes}
