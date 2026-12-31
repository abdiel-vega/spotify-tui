<p align="center">
  <img src="https://upload.wikimedia.org/wikipedia/commons/8/84/Spotify_icon.svg" alt="Spotify logo" width="80"/>
  &nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/5/5f/Apple_Music_icon.svg" alt="Apple Music logo" width="80"/>
</p>

<h1 align="center">Spotify / Apple Music TUI</h1>

<p align="center">
  <em>simple terminal tui for spotify and apple music, built with python</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+"/>
  <img src="https://img.shields.io/badge/platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows"/>
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="MIT License"/>
</p>

---

## introduction

This project is a **Python-based terminal user interface** that shows what's playing and lets you control it without leaving your terminal. It works with **Spotify** or **Apple Music**, and you pick which one in a `.env` file. Both get the same live dashboard with full-color album art, track progress and single-keypress controls.

- **Apple Music** is controlled through Windows' own media controls, the same ones your keyboard's media keys use. There is no login and no API key.
- **Spotify** is controlled through its Web API. It takes more setup, but adds search, volume, shuffle and repeat.

---

## features

| Feature                             | Spotify | Apple Music |
| ----------------------------------- | :-----: | :---------: |
| Title, artist, album and album art  |   yes   |     yes     |
| Live progress bar                   |   yes   |     yes     |
| Play / pause                        |   yes   |     yes     |
| Next / previous track               |   yes   |     yes     |
| Shuffle                             |   yes   |     no      |
| Repeat                              |   yes   |     no      |
| Volume                              |   yes   |     no      |
| Search tracks, albums and playlists |   yes   |     no      |
| Works without a login or API key    |   no    |     yes     |

The Apple Music app doesn't let other programs change shuffle or repeat, and Windows' media controls have no volume or search. The TUI hides the commands your music app doesn't support.

---

## setup

You need Windows and Python 3.11 or newer.

### 1 · clone & install

```bash
git clone https://github.com/abdiel-vega/spotify-tui.git
cd spotify-tui

# create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

# install dependencies
pip install -r requirements.txt
```

Then follow the steps for your music app.

### 2a · Apple Music

1. Install the [Apple Music app](https://apps.microsoft.com/detail/9PFHDD62MXS1) from the Microsoft Store and sign in.
2. Play a song in it.
3. Launch the TUI:

```bash
python main.py run
```

Apple Music is the default, so it doesn't need a `.env` file. The TUI only sees the desktop app, not Apple Music in a browser.

### 2b · Spotify

Spotify requires the owner of the developer app to have [Spotify Premium](https://developer.spotify.com/blog/2026-02-06-update-on-developer-access-and-platform-security).

1. Go to the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) and click **Create App**.
2. Set the **Redirect URI** to `http://127.0.0.1:8888/callback`.
3. Copy your **Client ID** and **Client Secret** into a `.env` file in the project root:

```env
MUSIC_APP=spotify
SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here
SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback
```

4. Open Spotify on any device and play a song.
5. Launch the TUI. The first run opens a browser to log in, and the token is cached after that:

```bash
python main.py run
```

### switching between them

Change `MUSIC_APP` in `.env` to `apple` or `spotify` and start the TUI again.

---

## controls

These run the moment you press the key, no Enter needed:

| Key | Action                                          | Works with           |
| --- | ----------------------------------------------- | -------------------- |
| `p` | Toggle play / pause                             | Spotify, Apple Music |
| `n` | Skip to next track                              | Spotify, Apple Music |
| `b` | Go to previous track                            | Spotify, Apple Music |
| `f` | Toggle shuffle on / off                         | Spotify              |
| `r` | Cycle repeat mode (off → context → track → off) | Spotify              |
| `q` | Quit the TUI                                    | Spotify, Apple Music |

Type these and press Enter:

| Command     | Action                                              | Works with |
| ----------- | --------------------------------------------------- | ---------- |
| `v <0-100>` | Set volume to a specific percentage                 | Spotify    |
| `s <query>` | Search for tracks, albums and playlists             | Spotify    |
| `<number>`  | Play that search result                             | Spotify    |
| `c`         | Clear search results and return to now-playing view | Spotify    |

### standalone commands

Every action is also a one-shot command for scripting or quick use:

```bash
# both apps
python main.py play
python main.py pause
python main.py next
python main.py previous

# spotify only
python main.py volume 75
python main.py shuffle --on
python main.py repeat track
python main.py search "Daft Punk" --type all --limit 10
```

---

## how it works

### live album art

Album covers are rendered in **true-color ANSI** using the Unicode half-block character (`▀`). Each terminal character holds two pixel rows, the foreground color for the top pixel and the background color for the bottom one, which doubles the vertical resolution. Results are cached, so the art only re-renders when the track changes.

### flicker-free screen, instant keys

The interface refreshes 4 times per second on Rich's alternate screen buffer. A background thread reads keypresses with `msvcrt`, which is why common actions don't need Enter.

### one screen, two music apps

Each music app has its own client in `api/`. Both return the same `NowPlaying` record and list the keys they support, so the screen doesn't need to know which app is playing.

### project structure

```
spotify-tui/
├── main.py                      # entry point - tui commands & interactive loop
├── api/
│   ├── player.py                # picks the music app from MUSIC_APP
│   ├── now_playing.py           # the record both clients return
│   ├── apple_music_client.py    # Apple Music through Windows' media controls
│   └── spotify_client.py        # Spotify through spotipy
├── auth/
│   └── spotify_auth.py          # Spotify OAuth setup
├── ui/
│   ├── display.py               # Rich layout builder - now-playing & search views
│   └── ascii_art.py             # album cover → half-block ANSI art converter
├── requirements.txt
└── .env                         # music app & spotify credentials (git-ignored)
```

### dependencies

| Package           | Role                                                                                                     |
| ----------------- | -------------------------------------------------------------------------------------------------------- |
| **rich**          | Draws the live terminal UI.                                                                              |
| **click**         | Defines the commands (`run`, `play`, `pause`, `search`, etc.) and checks their arguments.                |
| **Pillow**        | Opens and resizes album covers so they can be turned into ANSI colors.                                   |
| **winrt**         | Reads and controls the Apple Music app through Windows' media controls.                                  |
| **spotipy**       | Logs in to Spotify and wraps its Web API.                                                                |
| **requests**      | Downloads album covers from Spotify.                                                                     |
| **python-dotenv** | Loads the settings in `.env`.                                                                            |
| **ascii-magic**   | Bundled as a reference for ASCII art conversion. The project uses its own half-block renderer.           |

### Spotify scopes

The Spotify login asks for these permissions:

| Scope                         | Purpose                                              |
| ----------------------------- | ---------------------------------------------------- |
| `user-read-playback-state`    | Read current track, progress, shuffle/repeat state   |
| `user-modify-playback-state`  | Play, pause, skip, set volume, toggle shuffle/repeat |
| `user-read-currently-playing` | Get the currently playing track                      |
| `playlist-read-private`       | Access private playlists in search results           |
| `user-library-read`           | Read saved library data                              |
