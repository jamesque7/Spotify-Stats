from fastapi import FastAPI, Request 
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates 
from auth import getSpotifyOAuth
from spotify import getSpotifyClient, getTopArtists, getTopTracks, getRecentlyPlayed
from store import savePlays, minutesByDayFromDb
import spotipy

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.get("/")
def home(request: Request):
    sp = getSpotifyClient()
    topTracks = getTopTracks(sp)
    topArtists = getTopArtists(sp)
    current, recent = getRecentlyPlayed(sp)
    savePlays(recent)
    listening = minutesByDayFromDb()

    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={
            "topTracks": topTracks,
            "topArtists": topArtists,
            "current": current,
            "recent": recent,
            "listening": listening,
        },
    )

@app.get("/login")
def login():
    oauth = getSpotifyOAuth()
    redirectURL = oauth.get_authorize_url()

    return RedirectResponse(redirectURL)

@app.get("/callback")
def redirect(code: str):
    oauth = getSpotifyOAuth()
    accessToken = oauth.get_access_token(code, as_dict=False)

    sp = spotipy.Spotify(auth_manager=getSpotifyOAuth())
    user = sp.current_user()

    return f"Welcome {user['display_name']}"


@app.get("/top-artists")
def topArtists():
    sp = getSpotifyClient()
    return getTopArtists(sp)

@app.get("/top-tracks")
def topTracks():
    sp = getSpotifyClient()
    return getTopTracks(sp)

@app.get("/recently-played")
def recentlyPlayed():
    sp = getSpotifyClient()
    return getRecentlyPlayed(sp)
