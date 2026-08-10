# Spotify Stats Tracker

A web app to show your listening patterns on *Spotify*. It shows your top artists,
top tracks, recently listened to tracks and a minutes listened bar chart. The chart
grows over time as more of what you listen to is saved.

This was a learning project with the aim to learn as much as I could about frontend and
backend and how they work together when building a real project. I believe I have achieved 
that and will continue to update this project with more features.


## Stack

- **Backend:** Python + [FastAPI](https://fastapi.tiangolo.com/)
- **Spotify API:** [spotipy](https://spotipy.readthedocs.io/) (OAuth + data fetch)
- **Database:** SQLite via SQLAlchemy (accumulates play history over time)
- **Frontend:** server-rendered Jinja2 templates, Tailwind (CDN) + Chart.js

## Screenshots
![Screenshot showing main page](screenshots/mainpage.png)
![Screenshot showing top artists](screenshots/topArtists.png)
![Screenshot showing recently played tracks](screenshots/recentlyPlayed.png)

## How it's organised

| File            | Job                                                              |
|-----------------|-----------------------------------------------------------------|
| `auth.py`       | Spotify OAuth config (scopes, client credentials)               |
| `spotify.py`    | Calls the Spotify API (top tracks/artists, recently-played)     |
| `models.py`     | Database engine + the `Play` table definition                   |
| `store.py`      | Reads/writes rows — saving plays, reading minutes-per-day        |
| `main.py`       | The FastAPI routes that tie it all together                     |
| `templates/`    | The dashboard page (`home.html`)                                |

### Why a database?

I decided to use a database over just simply the raw data the spotify API
returns as the API only returns the ~50 previous tracks played. Using a database
allows me to build a profile on the user over time and eventually be able to 
display data about the user covering more than just a day worth of listening.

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

## Roadmap

**v1.0.0 (this release)** — top tracks/artists, now-playing, recently-played,
and a minutes-listened chart backed by a growing local database.

**Later** — I plan on adding creating playlists based on listening patterns,
friends and sharing and switching to postgres from SQLite.
