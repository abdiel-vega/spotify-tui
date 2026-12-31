"""
controls the Apple Music app through Windows' own media controls, the same
ones behind the keyboard's media keys. no account, key or login needed.

the app doesn't let other programs change shuffle, repeat or the position.
"""
from winrt.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionManager as SessionManager,
    GlobalSystemMediaTransportControlsSessionPlaybackStatus as PlaybackStatus,
)
from winrt.windows.storage.streams import Buffer, InputStreamOptions

from api.now_playing import NowPlaying

NAME = "Apple Music"
KEYS = frozenset("pnb")

manager = SessionManager.request_async().get()


def get_session():
    """the Apple Music app's media session, or None when the app is closed."""
    for session in manager.get_sessions():
        if session.source_app_user_model_id.startswith("AppleInc.AppleMusicWin"):
            return session
    return None


# --- playback controls ---

def play():
    if session := get_session():
        session.try_play_async().get()

def pause():
    if session := get_session():
        session.try_pause_async().get()

def next_track():
    if session := get_session():
        session.try_skip_next_async().get()

def previous_track():
    if session := get_session():
        session.try_skip_previous_async().get()


# --- now playing ---

def read_cover(thumbnail) -> bytes | None:
    if thumbnail is None:
        return None
    with thumbnail.open_read_async().get() as stream:
        buffer = Buffer(stream.size)
        stream.read_async(buffer, stream.size, InputStreamOptions.NONE).get()
        return bytes(buffer) or None

def get_current_track() -> NowPlaying | None:
    session = get_session()
    if session is None:
        return None

    song = session.try_get_media_properties_async().get()
    if not song.title:
        return None

    # the app leaves the album field empty and sends "artist — album" as the artist
    artist, _, album = song.artist.partition(" — ")
    timeline = session.get_timeline_properties()

    return NowPlaying(
        title=song.title,
        artist=artist,
        album=album,
        position_ms=int(timeline.position.total_seconds() * 1000),
        duration_ms=int(timeline.end_time.total_seconds() * 1000),
        is_playing=session.get_playback_info().playback_status == PlaybackStatus.PLAYING,
        cover=read_cover(song.thumbnail),
    )
