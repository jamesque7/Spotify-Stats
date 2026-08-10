# Spotify Stats Tracker

A cosy web app for seeing what you *really* listen to on Spotify — your top
tracks and artists, what's playing right now, your recently-played, and a
minutes-listened chart that grows over time.

This is a full-stack learning project. The goal is as much to understand how the
backend and frontend fit together as it is to ship the app, so the code is
comment-heavy on purpose.

## Stack

- **Backend:** Python + [FastAPI](https://fastapi.tiangolo.com/)
- **Spotify API:** [spotipy](https://spotipy.readthedocs.io/) (OAuth + data fetch)
- **Database:** SQLite via SQLAlchemy (accumulates play history over time)
- **Frontend:** server-rendered Jinja2 templates, Tailwind (CDN) + Chart.js

## How it's organised

Each file has one job ("separation of concerns"):

| File            | Job                                                              |
|-----------------|-----------------------------------------------------------------|
| `auth.py`       | Spotify OAuth config (scopes, client credentials)               |
| `spotify.py`    | Calls the Spotify API (top tracks/artists, recently-played)     |
| `stats.py`      | Turns raw API data into chart-ready numbers                     |
| `models.py`     | Database engine + the `Play` table definition                   |
| `store.py`      | Reads/writes rows — saving plays, reading minutes-per-day        |
| `main.py`       | The FastAPI routes that tie it all together                     |
| `templates/`    | The dashboard page (`home.html`)                                |

### Why a database?

Spotify only ever returns your **last ~50 plays** — a rolling window that never
accumulates. To chart minutes listened *over time*, the app saves each new play
into a local database on every visit (skipping ones it's already seen). Over
days and weeks this builds a real history that outlives Spotify's short window.

## Running it locally

1. Create a Spotify app at the [developer dashboard](https://developer.spotify.com/dashboard)
   and add `http://localhost:8000/callback` as a redirect URI.
2. Copy your credentials into a `.env` file (this file is gitignored):

   ```
   SPOTIFY_CLIENT_ID=your_client_id
   SPOTIFY_CLIENT_SECRET=your_client_secret
   SPOTIFY_REDIRECT_URI=http://localhost:8000/callback
   ```

3. Install dependencies and start the server:

   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   uvicorn main:app
   ```

4. Visit `http://localhost:8000/login` **once** to authorise, then open
   `http://localhost:8000/` for your dashboard.

> **Note:** run `uvicorn main:app` without `--reload` — the auto-reloader can
> hang while watching the `venv/` folder. Template edits still hot-reload; Python
> changes need a manual restart.

## Notes on the Spotify API

Since late 2024 Spotify removed several fields for new apps, so a few originally
planned features aren't possible: **genres** and **artist/track popularity** come
back empty, which rules out genre stats and a "mainstream-ness" personality
score. Everything this app shows is built from data that's still available:
minutes listened, when you listen, top tracks/artists, and recently-played.

## Roadmap

**v1.0.0 (this release)** — top tracks/artists, now-playing, recently-played,
and a minutes-listened chart backed by a growing local database.

**Later** — playlists from your listening activity; friends and sharing;
Postgres + a proper Tailwind build step at deployment.
