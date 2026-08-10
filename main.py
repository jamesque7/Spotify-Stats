from fastapi import FastAPI, Request # Request is needed by Jinja2 to render a template
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates # FastAPI's wrapper around the Jinja2 engine
from auth import get_spotify_oauth
from spotify import get_spotify_client, get_top_artists, get_top_tracks, recentlyPlayed
from store import save_plays, minutes_by_day_from_db
import spotipy

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.get("/")
def home(request: Request):
    sp = get_spotify_client()
    top_tracks = get_top_tracks(sp)
    top_artists = get_top_artists(sp)
    current, recent = recentlyPlayed(sp)

    # Bank any new plays from this fetch into the database. Spotify only ever
    # hands back the last ~50, so doing this on every visit is how we slowly
    # accumulate a full history that outlives that rolling window.
    save_plays(recent)

    # Now read the chart from the DB (the full stored history) instead of just
    # the live ~50 plays. Same {labels, values} shape, so the template is unchanged.
    listening = minutes_by_day_from_db()

    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={
            "top_tracks": top_tracks,
            "top_artists": top_artists,
            "current": current,
            "recent": recent,
            "listening": listening,
        },
    )

@app.get("/login")
def login():
    oauth = get_spotify_oauth()
    redirectURL = oauth.get_authorize_url()

    return RedirectResponse(redirectURL)

@app.get("/callback")
def redirect(code: str):
    oauth = get_spotify_oauth()
    accessToken = oauth.get_access_token(code, as_dict=False)

    sp = spotipy.Spotify(auth_manager=get_spotify_oauth())
    user = sp.current_user()

    return f"Welcome {user['display_name']}"


@app.get("/top-artists")
def top_artists(): # Return user's top artists
    sp = get_spotify_client()
    return get_top_artists(sp)

@app.get("/top-tracks")
def top_tracks(): # Return user's top tracks

    sp = get_spotify_client()
    return get_top_tracks(sp)

@app.get("/recently-played")
def recently_played():
    sp = get_spotify_client()
    return recentlyPlayed(sp)
