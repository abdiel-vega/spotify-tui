from dataclasses import dataclass


@dataclass(frozen=True)
class NowPlaying:
    """what the screen needs to know, whichever music app it came from."""
    title: str
    artist: str
    album: str
    position_ms: int
    duration_ms: int
    is_playing: bool
    cover: bytes | None
    shuffle: bool = False
    repeat: str = "off" # 'track' | 'context' (album/playlist) | 'off'
