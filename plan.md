## Overview

My Spotify Stats Tracker is going to be a web application that lets users track statistics about their music listening on Spotify. Users will be able to see things like how many minutes/hours they have listened to, their top artists and songs, what they are currently listening to, and more.

The app is meant to be casual rather than deeply analytical — something people enjoy and share with friends to see what they *really* listen to. I want it to have a cosy, friendly feel rather than a clinical dashboard.

## Goals

**Product goals**

- Give the user a clear insight into their listening activity.
- A clean, readable interface that's easy and fun to share with friends and family.

**Learning goals**

- Understand how a backend and frontend work together to deliver a full-stack product.
- Learn how to design an efficient, well-structured backend.
- Learn how to display statistics graphically from code (data visualisation).
- Learn frontend design.

> 💡 **In plain English — "full-stack":** A web app has two halves. The *frontend* is what runs in the user's browser (the pages, buttons, charts they see). The *backend* is the program running on a server that does the real work — talking to Spotify, storing data, and doing calculations. "Full-stack" just means I'm building both halves.
> 

## Scope

**v1 (first working version)**

- Must display basic listening stats plus recent and currently-playing activity.

**Later (after v1 works)**

- Create playlists from recommendations, top tracks, top artists, etc.
- Add friends and basic social/sharing features.

> 💡 **Why scope it this way:** It's tempting to build everything at once. Defining a small "v1" means I have a finished, working product sooner, and I can learn from it before adding harder features. This is the standard idea of a **MVP (Minimum Viable Product)** — the smallest version that's genuinely useful.
> 

# Features

## v1

- Display most-listened-to artists, tracks, and genres for a chosen time frame (e.g. last 4 weeks, last 6 months, all time).
- Use graphs to visualise listening activity (e.g. top artists as a bar chart).
- Show what the user is currently listening to, with a friendly message if nothing is playing.
- Display recently played artists and tracks.
- A music "personality" / taste summary (see the API note below on how this can be built now).

## Later

- Let users create playlists from their listening activity and recommendations.
- Let users add friends and share their listening activity.

> ⚠️ **Important reality check on the Spotify API (read before building features):** In November 2024 Spotify **removed several endpoints for new apps**. If I request them I'll get a `403` (forbidden) error. This changes a few of the features above, so it's worth knowing up front:
> 

> Frontend Styling - Tailwind
> 

> - **"Recommended music"** — the dedicated *Recommendations* endpoint is no longer available to new apps. For v1, I'll either drop this or fake it cheaply (e.g. show the user's own top tracks they haven't played recently). True recommendations move to *Later* and may need a different approach.
> 

> - **"Music personality breakdown"** — this is normally built from *Audio Features* (danceability, energy, "valence"/mood), which is also now removed for new apps. Instead I can build a lightweight personality summary from data that *is* still available: top genres, how mainstream the artists are (Spotify gives each artist a "popularity" score), and listening variety.
> 

> - **"Genres"** — Spotify never tagged individual *songs* with genres. Genres come attached to *artists*. So genre stats are done by looking at the user's top artists and counting their genres. This works, it's just approximate.
> 

> - **"Minutes/hours listened"** — Spotify does **not** give a lifetime total of how long you've listened. The API only returns your *last 50* recently played tracks. So a true historical total isn't available; I can only estimate from top tracks, or accumulate the figure *myself over time* by regularly saving what the user has played. Worth deciding early how I want to handle this (see Data model and Roadmap).
> 

> 
> 

> The endpoints that **are** still available and form the backbone of v1: user profile, **top artists/tracks** (with short/medium/long time ranges), **recently played**, **currently playing**, artist info (incl. genres + popularity), and search.
> 

# Technicals

## Tech stack

**Language** — Python.

**Backend framework** — FastAPI.

> 💡 **What FastAPI is:** A Python toolkit for building the backend — specifically an **API** (the set of web addresses my frontend calls to get data, e.g. `/stats/top-artists`). It's called "Fast" because it's quick to write and quick to run, and it auto-generates interactive docs so I can test my own endpoints in the browser.
> 

**Database** — SQLite during development, switching to PostgreSQL at deployment. Using SQLAlchemy as the ORM.

> 💡 **What these mean:**
> 

> - A **database** is where the app stores data that needs to persist (user accounts, saved tokens, listening history).
> 

> - **SQLite** is a tiny database that's just a single file on my computer — zero setup, perfect for building and testing.
> 

> - **PostgreSQL** is a heavier-duty database better suited to a live app with real users, so I'll switch to it when I deploy.
> 

> - **SQLAlchemy (ORM)** — an **ORM (Object-Relational Mapper)** lets me work with database rows as normal Python objects instead of writing raw SQL. A big bonus: it mostly hides the difference between SQLite and PostgreSQL, so switching later is much less painful.
> 

**Spotify API access** — Spotipy.

> 💡 **What Spotipy is:** A ready-made Python library that wraps the Spotify Web API. Instead of manually building web requests, handling URLs, and refreshing login tokens, I call simple methods like `sp.current_user_top_artists()`. It handles a lot of the fiddly auth plumbing for me.
> 

**Frontend styling** — Tailwind CSS.

> 💡 **What Tailwind is:** A styling toolkit. Instead of writing separate CSS files, I add small utility classes directly in my HTML (e.g. `text-center`, `p-4`, `rounded-xl`) to control layout, spacing, and colour. It makes building a consistent, good-looking UI fast.
> 

**Hosting / deployment** — TBD (see Deployment section below for the shortlist).

## Architecture — how the pieces fit together

The flow of data in v1 looks like this:

1. **User's browser** → loads a page from my app.
2. **My FastAPI backend** → receives the request, and on the user's behalf asks the **Spotify Web API** for their data (via Spotipy).
3. **Spotify** → returns the raw data (top artists, recently played, etc.).
4. **My backend** → processes/aggregates it (counts genres, builds chart data), optionally saves some of it to the **database**, and renders an HTML page.
5. **Browser** → displays the finished, styled page with charts.

> 💡 **Why route everything through my backend instead of calling Spotify straight from the browser?** Two reasons: (1) **secrets** — my Spotify app password ("client secret") must never be exposed in browser code, so the backend holds it; (2) **control** — the backend is where I do the maths, caching, and storage. The browser just shows the result.
> 

## Authentication — the Spotify login (OAuth) flow

Users log in with their own Spotify account using **OAuth**.

> 💡 **What OAuth is, simply:** OAuth is the "Log in with Spotify" mechanism. The user never gives *me* their Spotify password. Instead Spotify shows them a permission screen ("This app wants to see your top artists and recently played — allow?"). If they agree, Spotify hands my app a temporary **access token** — a key that lets my app read only what the user approved, and nothing more.
> 

The flow (Authorization Code flow) step by step:

1. User clicks **"Log in with Spotify"** in my app.
2. My app redirects them to Spotify's permission page, listing the **scopes** (permissions) I'm asking for.
3. User approves; Spotify redirects back to my app with a one-time **code**.
4. My backend swaps that code (plus my secret client ID) for an **access token** and a **refresh token**.
5. My app uses the access token to fetch data. When it expires (after ~1 hour), the **refresh token** quietly gets a new one — so the user doesn't have to log in again. Spotipy handles most of this for me.

**Scopes I'll likely need:** `user-top-read` (top artists/tracks), `user-read-recently-played`, `user-read-currently-playing` / `user-read-playback-state`, and `user-read-email` / `user-read-private` for basic profile info. (Playlist creation, in *Later*, would add `playlist-modify-*` scopes.)

> 💡 **What a "scope" is:** A single, specific permission. Asking for only the scopes I actually need is good practice — it's less for the user to worry about on the consent screen, and safer.
> 

## Data model — what I'll store

Even though Spotify is the source of truth, I'll store some data myself so the app is fast and can show trends over time:

- **User** — Spotify user ID, display name, and their tokens (so they stay logged in).
- **Snapshot / ListeningHistory** — periodic saves of what they've played, so I can build up a real "minutes listened" total and trends that Spotify won't give me directly.
- **Cached stats** (optional) — recently computed top artists/tracks, so I'm not hammering the Spotify API on every page load (it has **rate limits** — a cap on how many requests I can make in a window).

> 💡 **Why store anything at all if Spotify has the data?** Two reasons: **speed** (reading my own database is faster than calling Spotify every time) and **history** (Spotify only remembers your last 50 plays — if I want long-term trends, I have to record them myself).
> 

> 
> 

> 🔒 **Note on tokens:** access/refresh tokens are sensitive (they unlock someone's account data). They should be stored securely and never committed to GitHub. I'll keep secrets in **environment variables** (config values kept outside my code), not hard-coded.
> 

## Suggested project structure

A clean starting layout (can evolve):

- `app/main.py` — starts the FastAPI app and defines routes.
- `app/spotify.py` — all Spotify/Spotipy calls live here.
- `app/auth.py` — the login/OAuth flow.
- `app/models.py` — database tables (SQLAlchemy).
- `app/stats.py` — the logic that turns raw Spotify data into stats/chart data.
- `app/templates/` — the Jinja2 HTML pages.
- `app/static/` — CSS/images/JS.
- `.env` — secrets (client ID, client secret) — **kept out of GitHub** via `.gitignore`.

> 💡 **Why split it up like this?** Keeping Spotify code, auth, database, and stats in separate files (rather than one giant file) makes the project far easier to understand, test, and change later. This is called **separation of concerns**.
> 

## Frontend

For v1, the frontend will be **server-rendered templates using Jinja2**. After v1 works, I'll build a separate, richer frontend using React.

> 💡 **What "server-rendered with Jinja2" means:** My Python backend fills in an HTML template with the user's data and sends the finished page to the browser. It's the simplest approach and lets me focus on the backend first.
> 

> 
> 

> 💡 **Why move to React later:** **React** is a JavaScript library for building more interactive, app-like frontends (things that update instantly without reloading the page). It's more powerful but adds complexity, so it's a deliberate *v2* upgrade — and it's great portfolio experience.
> 

For charts, I'll use a JavaScript charting library (e.g. **Chart.js**) in the templates to draw the graphs.

## Deployment & hosting

> 💡 **What "deployment" means:** Putting the app on the public internet so other people can use it via a URL, instead of it only running on my own computer.
> 

Shortlist of beginner-friendly options to evaluate (most have free tiers):

- **Render** or **Railway** — can host the FastAPI backend *and* a PostgreSQL database together; simple to set up.
- **Fly.io** — similar, slightly more control.
- **Vercel / Netlify** — great for the *React* frontend later, but the Python backend still needs one of the hosts above.

Whichever I pick, I'll need to: set my secrets as environment variables on the host, add my deployed URL to the Spotify app's **Redirect URIs** (Spotify only allows logins to come back to URLs I've pre-registered), and switch the database from SQLite to PostgreSQL.

# Development roadmap

A rough order to build things, smallest useful step first:

1. **Setup** — create a Spotify Developer app, get the client ID/secret, set up the Python project and FastAPI "hello world".
2. **Login works** — implement the OAuth flow end to end; successfully log in and print the user's name.
3. **First real stat** — fetch and display top artists on a plain page (no styling yet).
4. **More stats** — add top tracks, recently played, currently playing, and genre counts.
5. **Make it look good** — add Tailwind styling and Chart.js graphs; build the cosy UI.
6. **Persist data** — add the database; start saving listening snapshots so trends/minutes can build over time.
7. **Polish & deploy** — tidy up, handle the "nothing playing" cases, deploy to a host with PostgreSQL.
8. **v2 onwards** — React frontend, playlist creation, friends/social features.

# Risks & open questions

- **API limits (covered above):** recommendations, audio features, and related-artists are off-limits for new apps — features relying on them need rethinking.
- **"Minutes listened":** decide early whether to (a) estimate from available data, or (b) commit to recording plays over time for a real total. Affects the data model.
- **Rate limits:** avoid calling Spotify on every page load — cache results in the database.
- **Token security:** never commit secrets; store tokens safely.
- **Quota / app mode:** new Spotify apps start in "development mode" with a limited number of allowed users until I request an extension — fine for personal use and a portfolio demo, but worth knowing before sharing widely.

# Success criteria

v1 is "done" when:

- A user can log in with Spotify safely.
- They can see their top artists, top tracks, top genres, recently played, and what's currently playing.
- At least one stat is shown as a clear graph.
- The interface looks cosy and is easy to share (a clean, screenshot-friendly page).

# Learning resources

- Spotify for Developers — Web API docs and authorization guide.
- FastAPI official docs (excellent beginner tutorial).
- Spotipy documentation.
- Tailwind CSS docs; Chart.js docs.