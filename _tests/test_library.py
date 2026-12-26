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


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("2013-05-21; 2014; 2013-05-21", ("2013-05-21", "2014")),
        ("2013-05", ("2013-05",)),
        ("213-05-21", ("213-05-21",)),
        (None, ()),
    ],
)
def test_original_year(value, expected) -> None:
    """Verify Original Year is split on "; " in order, without repeats, each date kept as written."""
    tags = {} if value is None else {"Original Year": value}
    assert Library(_xml({"1": {"Track ID": 1, **tags}}, [])).tracks["1"].original_year == expected


def test_original_year_fixture(lib_01) -> None:
    """Verify the fixture's several-date Original Year values are split into tuples of strings."""
    years = [t.original_year for t in lib_01.tracks.values() if t.original_year]
    assert all(isinstance(y, tuple) and all(isinstance(d, str) for d in y) for y in years)
    assert sum(len(y) > 1 for y in years) == 22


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


def _typed_integers(*raws: bytes, tag: str = "Track Number") -> io.BytesIO:
    """Build a library of one track per raw value, each written by hand inside `<integer>` as MusicBee does."""
    xml = _xml({str(i): {"Track ID": i, tag: 1000 + i} for i in range(1, len(raws) + 1)}, []).getvalue()
    for i, raw in enumerate(raws, 1):
        xml = xml.replace(b"<integer>%d</integer>" % (1000 + i), b"<integer>" + raw + b"</integer>")
    return io.BytesIO(xml)


@pytest.mark.parametrize(
    ("tag", "raw"),
    [
        ("Track Number", b"A1"),
        ("Track Number", b"1-12"),
        ("Track Number", b"128.000000"),
        ("Disc Number", b"CD"),
        ("BPM", b"fast"),
    ],
)
def test_numeric_tag_text(tag, raw) -> None:
    """Verify a numeric tag holding text is read as None, with a warning naming the track, tag and value."""
    with pytest.warns(
        UserWarning, match=f"^1 numeric tag\\(s\\) hold text.*: track 1 {tag} '{raw.decode()}'$"
    ) as record:
        track = Library(_typed_integers(raw, tag=tag)).tracks["1"]
    assert track.to_dict()[tag.lower().replace(" ", "_")] is None
    assert record[0].filename == __file__  # points at the Library() call


@pytest.mark.filterwarnings("error")
@pytest.mark.parametrize(
    ("tag", "raw", "value"),
    [
        ("Track Number", b"7", 7),
        ("Track Number", b"-3", -3),
        ("BPM", b"179.000000", 179),
        ("BPM", b"128.5", 128.5),
        ("BPM", b"128", 128),
    ],
)
def test_numeric_tag_number(tag, raw, value) -> None:
    """Verify whole numbers stay int and a decimal BPM becomes a number (int when whole), without a warning."""
    number = Library(_typed_integers(raw, tag=tag)).tracks["1"].to_dict()[tag.lower().replace(" ", "_")]
    assert (number, type(number)) == (value, type(value))


def test_numeric_tag_text_single_warning() -> None:
    """Verify every numeric tag holding text is listed in one warning per library."""
    with pytest.warns(
        UserWarning, match="^2 numeric tag.*: track 1 Track Number 'A1', track 2 Track Number 'B2'$"
    ) as rec:
        Library(_typed_integers(b"A1", b"B2"))
    assert len(rec) == 1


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
    assert len([f for f in folders.values() if f.parent_id]) == 12
    children = [(f, child) for f in folders.values() for child in f.folders]
    assert len(children) == 12
    assert all(child.parent is f and child.parent_id == f.persistent_id for f, child in children)
    in_folders = [(f, p) for f in folders.values() for p in f.playlists]
    assert in_folders
    assert all(p.folder is f and p.folder_id == f.persistent_id for f, p in in_folders)
    assert all(p.folder is None for p in lib_02.playlists.values() if p.folder_id is None)


def test_playlist_before_its_folder() -> None:
    """Verify a playlist and a folder listed before their parent folder are still attached to it."""
    playlists = [
        {"Playlist ID": 3, "Name": "Child", "Parent Persistent ID": "F"},
        {"Playlist ID": 2, "Name": "Sub", "Folder": True, "Playlist Persistent ID": "S", "Parent Persistent ID": "F"},
        {"Playlist ID": 1, "Name": "Folder", "Folder": True, "Playlist Persistent ID": "F"},
    ]
    library = Library(_xml({}, playlists))
    folder, sub = library.playlist_folders["F"], library.playlist_folders["S"]
    assert (folder.id, folder.name, folder.persistent_id, folder.parent_id) == ("1", "Folder", "F", None)
    assert folder.playlists == [library.playlists["3"]]
    assert library.playlists["3"].folder is folder
    assert folder.folders == [sub]
    assert sub.parent is folder
    assert folder.parent is None


def test_playlist_with_missing_folder() -> None:
    """Verify a playlist or folder whose parent folder is absent loads without being attached to any folder."""
    playlists = [
        {"Playlist ID": 1, "Name": "Orphan", "Parent Persistent ID": "MISSING"},
        {"Playlist ID": 2, "Folder": True, "Playlist Persistent ID": "F", "Parent Persistent ID": "MISSING"},
    ]
    library = Library(_xml({}, playlists))
    assert library.playlists["1"].folder_id == "MISSING"
    assert library.playlists["1"].folder is None
    assert library.playlist_folders["F"].parent_id == "MISSING"
    assert library.playlist_folders["F"].parent is None


def test_duplicate_folder() -> None:
    """Verify two folders sharing a persistent ID raise DuplicatePlaylistError."""
    folder = {"Folder": True, "Playlist Persistent ID": "F"}
    with pytest.raises(DuplicatePlaylistError, match="Playlist folder F already exists"):
        Library(_xml({}, [{"Playlist ID": 1, **folder}, {"Playlist ID": 2, **folder}]))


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
