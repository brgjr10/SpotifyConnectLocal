import os
import logging

import spotipy
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

load_dotenv()

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=os.getenv("SPOTIFY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIFY_REDIRECT_URI"),
    scope="playlist-modify-private playlist-modify-public user-read-private",
    cache_path=".cache",
    show_dialog=True
))

current_user = sp.current_user()
logger.debug("CURRENT USER: %s", current_user)
logger.debug("TOKEN SCOPE: %s", sp.auth_manager.get_cached_token()["scope"])

playlist = sp.current_user_playlist_create(
    name="Fast Driving Playlist",
    public=False
)

logger.info("Playlist created: %s", playlist["id"])
track_uris = []

with open("songs.txt", "r", encoding="utf-8") as f:
    songs = f.readlines()

for song in songs:
    song = song.strip()

    if not song:
        continue

    if " - " in song:
        artist, track = song.split(" - ", 1)
        query = f'track:{track} artist:{artist}'
    else:
        query = song

    if not query.strip():
        continue

    try:
        results = sp.search(q=query, type="track", limit=1)
        tracks = results["tracks"]["items"]

        if tracks:
            track_uris.append(tracks[0]["uri"])
            logger.info("Found: %s", tracks[0]["name"])
        else:
            logger.warning("Not found: %s", song)

    except Exception as e:
        logger.error("Search failed for: %s | Error: %s", song, e)

logger.info("TOTAL TRACKS FOUND: %d", len(track_uris))

if track_uris:
    for i in range(0, len(track_uris), 100):
        sp.playlist_add_items(
            playlist["id"],
            track_uris[i:i+100]
        )

logger.info("UPLOAD COMPLETE")
logger.info("Playlist created successfully!")
