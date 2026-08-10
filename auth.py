import os
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

SCOPES = "user-top-read user-read-recently-played user-read-currently-playing user-read-email"


def get_spotify_oauth() -> SpotifyOAuth:
    
    clientID = os.getenv("SPOTIFY_CLIENT_ID")
    clientSecret = os.getenv("SPOTIFY_CLIENT_SECRET")
    redirectURI = os.getenv("SPOTIFY_REDIRECT_URI")

    return SpotifyOAuth(
      client_id = clientID, 
      client_secret = clientSecret, 
      redirect_uri = redirectURI, 
      scope = SCOPES
      )