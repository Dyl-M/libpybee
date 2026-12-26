"""Tests for `libpybee._library`."""

# Standard library
import datetime as dt
import io
import plistlib

# Third-party
import pytest

# Local
from libpybee import DuplicatePlaylistError, DuplicateTrackError, Library, MissingTrackError


def _xml(tracks: dict, playlists: list) -> io.BytesIO:
    """Build a minimal MusicBee XML library in memory."""
    return io.BytesIO(
        plistlib.dumps({"Music Folder": "file://localhost/D:/Music/", "Tracks": tracks, "Playlists": playlists})
    )


# --- Library information ---


def test_library_info(lib_01) -> None:
    """Verify the library information and counts of the first fixture."""
    assert lib_01.app_version == "3.5.8698.34385"
    assert lib_01.lib_id == "42295079D79ABAC2"
    assert lib_01.music_folder == "D:/dylmp/Music/MusicBee/"
    assert len(lib_01.tracks) == 4211
    assert len(lib_01.playlists) == 20
    assert lib_01.playlist_folders == {}
    assert "Number of tracks: 4211" in str(lib_01)


def test_two_libraries_in_one_process(lib_01, lib_02) -> None:
    """Verify two libraries can be loaded in the same process."""
    # Used to raise DuplicateTrackError: IDs were tracked in a process-wide set
    assert len(lib_02.tracks) == 12073
    assert len(lib_01.tracks) == 4211


def test_file_like_input() -> None:
    """Verify a library can be loaded from a binary file-like object."""
    library = Library(_xml({"1": {"Track ID": 1, "Name": "Strobe"}}, []))
    assert library.lib_path is None
    assert library.tracks["1"].title == "Strobe"


# --- Tracks ---


def test_track_fields(lib_01) -> None:
    """Verify the fields of a known track, including its local file path."""
    track = next(iter(lib_01.tracks.values()), None)
    assert track is not None
    assert track.id == "0001"
    assert (
        track.file_location
        == "D:/dylmp/Music/MusicBee/Music/3LAU/Five Voices _ Mashup [Single]/Five Voices _ Mashup.mp3"
    )
    assert isinstance(track.date_added, dt.datetime)
    assert isinstance(track.bitrate, int)


def test_multi_tags(lib_01) -> None:
    """Verify multi-valued tags are tuples, every track having at least one artist."""
    multi = [t for t in lib_01.tracks.values() if len(t.composer_list) > 1]
    assert multi
    assert all(isinstance(t.composer_list, tuple) for t in multi)
    assert all(t.artist_list for t in lib_01.tracks.values())


@pytest.mark.parametrize(
    ("tags", "expected"),
    [
        (
            {"Artist1": "Zedd", "Artist2": "Alessia Cara", "Artist3": "Zedd", "Artist": "Zedd & Alessia Cara"},
            ("Zedd", "Alessia Cara"),
        ),
        ({"Artist1": "Zedd", "Artist3": "Ignored"}, ("Zedd",)),
        ({"Artist": "deadmau5"}, ("deadmau5",)),
        ({}, ()),
    ],
)
def test_multi_tag_order(tags, expected) -> None:
    """Verify multi-valued tags keep MusicBee's order, drop repeats and fall back to the single tag."""
    assert Library(_xml({"1": {"Track ID": 1, **tags}}, [])).tracks["1"].artist_list == expected


@pytest.mark.parametrize(("tags", "expected"), [({"Grouping": "Night; Drive; Night"}, ("Night", "Drive")), ({}, ())])
def test_grouping(tags, expected) -> None:
    """Verify Grouping is split on "; " in order, without repeats, and defaults to an empty tuple."""
    assert Library(_xml({"1": {"Track ID": 1, **tags}}, [])).tracks["1"].grouping == expected


def test_start_stop_time(lib_01) -> None:
    """Verify Start / End tags are parsed as integers."""
    track = next((t for t in lib_01.tracks.values() if t.start_time is not None), None)
    assert track is not None
    assert (track.start_time, track.stop_time) == (80, 258000)


def test_loved(lib_02) -> None:
    """Verify the Love tag sets Track.loved."""
    assert sum(t.loved for t in lib_02.tracks.values()) == 75


@pytest.mark.parametrize(
    ("tags", "flags"), [({"Love": "L"}, (True, False)), ({"Love": "B"}, (False, True)), ({}, (False, False))]
)
def test_love_and_ban(tags, flags) -> None:
    """Verify the Love tag tells loved ("L") from banned ("B") tracks."""
    track = Library(_xml({"1": {"Track ID": 1, **tags}}, [])).tracks["1"]
    assert (track.loved, track.banned) == flags


@pytest.mark.parametrize(
    ("raw", "value"),
    [(b"A1", "A1"), (b"1-12", "1-12"), (b"CD", "CD"), (b"128.000000", "128.000000"), (b"7", 7), (b"-3", -3)],
)
def test_free_text_integer(raw, value) -> None:
    """Verify an <integer> holding text typed in MusicBee loads as that text, while whole numbers stay int."""
    xml = _xml({"1": {"Track ID": 1, "Track Number": 99}}, []).getvalue()
    xml = xml.replace(b"<integer>99</integer>", b"<integer>" + raw + b"</integer>")
    assert Library(io.BytesIO(xml)).tracks["1"].track_number == value


@pytest.mark.parametrize(("raw", "value"), [(b"179.000000", 179), (b"128.5", 128.5), (b"128", 128), (b"fast", None)])
def test_bpm_is_numeric(raw, value) -> None:
    """Verify a decimal BPM becomes a number (int when whole), and non-numeric text becomes None."""
    xml = _xml({"1": {"Track ID": 1, "BPM": 99}}, []).getvalue()
    bpm = Library(io.BytesIO(xml.replace(b"<integer>99</integer>", b"<integer>" + raw + b"</integer>"))).tracks["1"].bpm
    assert (bpm, type(bpm)) == (value, type(value))


def test_counts_default_to_zero() -> None:
    """Verify play and skip counts default to 0 when MusicBee writes no tag."""
    track = Library(_xml({"1": {"Track ID": 1}}, [])).tracks["1"]
    assert (track.play_count, track.skip_count) == (0, 0)


def test_duplicate_track_id() -> None:
    """Verify two tracks with the same ID raise DuplicateTrackError."""
    with pytest.raises(DuplicateTrackError):
        Library(_xml({"1": {"Track ID": 1}, "01": {"Track ID": 1}}, []))


@pytest.mark.parametrize(
    ("url", "path"),
    [
        ("file://localhost/D:/My%20Music/a.mp3", "D:/My Music/a.mp3"),
        ("file://localhost/home/me/a.mp3", "/home/me/a.mp3"),
        ("http://radio.example/live%20mix", "http://radio.example/live%20mix"),
    ],
)
def test_file_location(url, path) -> None:
    """Verify file URLs are decoded into local paths."""
    library = Library(_xml({"1": {"Track ID": 1, "Location": url}}, []))
    assert library.tracks["1"].file_location == path
    assert library.music_folder == "D:/Music/"


# --- Playlists & folders ---


def test_playlist_tracks_are_library_tracks(lib_01) -> None:
    """Verify playlist tracks are the library's Track objects."""
    playlist = next((p for p in lib_01.playlists.values() if p.tracks), None)
    assert playlist is not None
    assert all(lib_01.tracks[t.id] is t for t in playlist.tracks)


def test_folders(lib_02) -> None:
    """Verify playlist folders, their nesting and their playlists."""
    folders = lib_02.playlist_folders
    assert len(folders) == 18
    assert len(lib_02.playlists) == 54
    nested = [f for f in folders.values() if f["parent_id"]]
    assert len(nested) == 12
    assert all(f["parent_id"] in folders for f in nested)
    in_folders = [p for f in folders.values() for p in f["playlists"]]
    assert all(p.folder_id in folders for p in in_folders)


def test_playlist_before_its_folder() -> None:
    """Verify a playlist listed before its folder is still attached to it."""
    playlists = [
        {"Playlist ID": 2, "Name": "Child", "Parent Persistent ID": "F"},
        {"Playlist ID": 1, "Name": "Folder", "Folder": True, "Playlist Persistent ID": "F"},
    ]
    library = Library(_xml({}, playlists))
    assert library.playlist_folders["F"]["playlists"] == [library.playlists["2"]]


def test_playlist_with_missing_folder() -> None:
    """Verify a playlist whose parent folder is absent loads without being attached to any folder."""
    library = Library(_xml({}, [{"Playlist ID": 1, "Name": "Orphan", "Parent Persistent ID": "MISSING"}]))
    assert library.playlists["1"].folder_id == "MISSING"
    assert library.playlist_folders == {}


def test_missing_playlist_track() -> None:
    """Verify a playlist referencing an absent track raises MissingTrackError, still a KeyError."""
    playlists = [{"Playlist ID": 7, "Playlist Items": [{"Track ID": 1}, {"Track ID": 2}]}]
    with pytest.raises(MissingTrackError, match="Playlist 7 references Track ID 2") as error:
        Library(_xml({"1": {"Track ID": 1}}, playlists))
    assert isinstance(error.value, KeyError)
    assert str(error.value) == "Playlist 7 references Track ID 2, absent from this library."


def test_duplicate_playlist_id() -> None:
    """Verify two playlists with the same ID raise DuplicatePlaylistError."""
    with pytest.raises(DuplicatePlaylistError):
        Library(_xml({}, [{"Playlist ID": 1}, {"Playlist ID": 1}]))
