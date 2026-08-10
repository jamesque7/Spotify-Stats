import spotipy
from auth import getSpotifyOAuth


def getSpotifyClient() -> spotipy.Spotify:

    return spotipy.Spotify(auth_manager=getSpotifyOAuth())

def getTopArtists(sp: spotipy.Spotify, limit: int = 20, timeRange: str = "medium_term"):

    topArtists = sp.current_user_top_artists(limit=20, time_range="short_term")
    return topArtists

def getTopTracks(sp: spotipy.Spotify, limit: int = 20, timeRange: str = "medium_term"):

    topTracks = sp.current_user_top_tracks(limit=20, time_range="short_term")
    return topTracks

def getRecentlyPlayed(sp: spotipy.Spotify):
    currentTrack = sp.current_user_playing_track()
    recentTracks = sp.current_user_recently_played(limit=20)

    if currentTrack==None: # Spotify's API returns None if nothing is being played
        return {"playing": False}, recentTracks
    else:
        return currentTrack, recentTracks
    

