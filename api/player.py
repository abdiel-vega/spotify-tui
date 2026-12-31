"""
picks the music app to control.

`player` is one of the client modules. each one has:
    NAME                  what to call the app on screen
    KEYS                  the command keys the app supports (see COMMANDS in ui/display.py)
    get_current_track()   a NowPlaying, or None when nothing is loaded
plus one function for every command in KEYS.
"""
import importlib
import os

from dotenv import load_dotenv

load_dotenv()

CLIENTS = {
    "apple": "api.apple_music_client",
    "spotify": "api.spotify_client",
}

choice = os.getenv("MUSIC_APP", "apple").strip().lower()
if choice not in CLIENTS:
    raise SystemExit(f"MUSIC_APP is '{choice}'. use one of: {', '.join(CLIENTS)}")

player = importlib.import_module(CLIENTS[choice])
