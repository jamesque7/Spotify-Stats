import spotipy
from auth import get_spotify_oauth


def get_spotify_client() -> spotipy.Spotify:
    
    return spotipy.Spotify(auth_manager=get_spotify_oauth())

def get_top_artists(sp: spotipy.Spotify, limit: int = 20, time_range: str = "medium_term"):
    
    topArtists = sp.current_user_top_artists(limit=20, time_range="short_term")
    return topArtists

def get_top_tracks(sp: spotipy.Spotify, limit: int = 20, time_range: str = "medium_term"):

    topTracks = sp.current_user_top_tracks(limit=20, time_range="short_term")
    return topTracks

def recentlyPlayed(sp: spotipy.Spotify):
    currentTrack = sp.current_user_playing_track()
    recentlyPlayed = sp.current_user_recently_played(limit=20)
    
    if currentTrack==None:
        return {"playing": False}, recentlyPlayed
    else:
        return currentTrack, recentlyPlayed
    

