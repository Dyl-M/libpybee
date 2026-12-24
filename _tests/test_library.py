"""Tests for `libpybee._library`."""

# Standard library
import datetime as dt
import io
import plistlib

# Third-party
import pytest

# Local
from libpybee import DuplicatePlaylistError, DuplicateTrackError, Library
from libpybee._library import _url_to_path


def _xml(tracks: dict, playlists: list) -> io.BytesIO:
    """Build a minimal MusicBee XML library in memory."""
    return io.BytesIO(
        plistlib.dumps({"Music Folder": "file://localhost/D:/Music/", "Tracks": tracks, "Playlists": playlists})
    )


# --- Library information ---


def test_library_info(lib_01):
    assert lib_01.app_version == "3.5.8698.34385"
    assert lib_01.lib_id == "42295079D79ABAC2"
    assert lib_01.music_folder == "D:/dylmp/Music/MusicBee/"
    assert len(lib_01.tracks) == 4211
    assert len(lib_01.playlists) == 20
    assert lib_01.playlist_folders == {}
    assert "Number of tracks: 4211" in str(lib_01)


def test_two_libraries_in_one_process(lib_01, lib_02):
    # Used to raise DuplicateTrackError: IDs were tracked in a process-wide set
    assert len(lib_02.tracks) == 12073
    assert len(lib_01.tracks) == 4211


def test_file_like_input():
    library = Library(_xml({"1": {"Track ID": 1, "Name": "Strobe"}}, []))
    assert library.lib_path is None
    assert library.tracks["1"].title == "Strobe"


# --- Tracks ---


def test_track_fields(lib_01):
    track = next(iter(lib_01.tracks.values()))
    assert track.id == "0001"
    assert (
        track.file_location
        == "D:/dylmp/Music/MusicBee/Music/3LAU/Five Voices _ Mashup [Single]/Five Voices _ Mashup.mp3"
    )
    assert isinstance(track.date_added, dt.datetime)
    assert isinstance(track.bitrate, int)


def test_multi_tags(lib_01):
    multi = [t for t in lib_01.tracks.values() if len(t.composer_list) > 1]
    assert multi
    assert all(t.composer_list == sorted(t.composer_list, key=str.lower) for t in multi)
    assert all(t.artist_list for t in lib_01.tracks.values())


def test_start_stop_time(lib_01):
    track = next(t for t in lib_01.tracks.values() if t.start_time is not None)
    assert (track.start_time, track.stop_time) == (80, 258000)


def test_loved(lib_02):
    assert sum(t.loved for t in lib_02.tracks.values()) == 75


def test_duplicate_track_id():
    with pytest.raises(DuplicateTrackError):
        Library(_xml({"1": {"Track ID": 1}, "01": {"Track ID": 1}}, []))


@pytest.mark.parametrize(
    ("url", "path"),
    [
        ("file://localhost/D:/My%20Music/a.mp3", "D:/My Music/a.mp3"),
        ("file://localhost/home/me/a.mp3", "/home/me/a.mp3"),
    ],
)
def test_url_to_path(url, path):
    assert _url_to_path(url) == path


# --- Playlists & folders ---


def test_playlist_tracks_are_library_tracks(lib_01):
    playlist = next(p for p in lib_01.playlists.values() if p.tracks)
    assert all(lib_01.tracks[t.id] is t for t in playlist.tracks)


def test_folders(lib_02):
    folders = lib_02.playlist_folders
    assert len(folders) == 18
    assert len(lib_02.playlists) == 54
    nested = [f for f in folders.values() if f["parent_id"]]
    assert len(nested) == 12
    assert all(f["parent_id"] in folders for f in nested)
    in_folders = [p for f in folders.values() for p in f["playlists"]]
    assert all(p.folder_id in folders for p in in_folders)


def test_playlist_before_its_folder():
    playlists = [
        {"Playlist ID": 2, "Name": "Child", "Parent Persistent ID": "F"},
        {"Playlist ID": 1, "Name": "Folder", "Folder": True, "Playlist Persistent ID": "F"},
    ]
    library = Library(_xml({}, playlists))
    assert library.playlist_folders["F"]["playlists"] == [library.playlists["2"]]


def test_duplicate_playlist_id():
    with pytest.raises(DuplicatePlaylistError):
        Library(_xml({}, [{"Playlist ID": 1}, {"Playlist ID": 1}]))
