"""Tests for `libpybee._search`, through the search methods of `Library` and `Playlist`."""

# Standard library
import copy
import io
import pickle
import plistlib

# Third-party
import pytest

# Local
from libpybee import Library

_TRACKS = {
    "1": {"Track ID": 1, "Name": "Halo", "Artist": "Beyoncé", "Album": "I Am... Sasha Fierce", "Genre": "R&B"},
    "2": {"Track ID": 2, "Name": "Levels", "Artist": "Avicii", "Album Artist": "Avicii", "Composer": "Tim Bergling"},
    "3": {"Track ID": 3, "Name": "Bangarang", "Artist1": "Skrillex", "Artist2": "Sirah", "Album": "Levels Remixed"},
    "4": {"Track ID": 4, "Name": "Wake Me Up", "Artist": "Avicii", "Genre1": "House", "Genre2": "Folk"},
}
_PLAYLISTS = [
    {"Playlist ID": 7, "Name": "Chill", "Description": "Evening house", "Playlist Items": [{"Track ID": 4}]},
    {"Playlist ID": 8, "Name": "House Party", "Playlist Items": [{"Track ID": 2}, {"Track ID": 3}]},
]


@pytest.fixture(name="library")
def _library() -> Library:
    """Build a small in-memory library with a few searchable tracks and playlists."""
    return Library(io.BytesIO(plistlib.dumps({"Tracks": _TRACKS, "Playlists": _PLAYLISTS})))


def _titles(tracks: list) -> list[str]:
    """List the titles of found tracks, in result order."""
    return [t.title for t in tracks]


# --- Tracks ---


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("beyonce", ["Halo"]),
        ("HALO", ["Halo"]),
        ("artist:sirah", ["Bangarang"]),
        ("album_artist:avicii", ["Levels"]),
        ("album:fierce", ["Halo"]),
        ("composer:bergling", ["Levels"]),
        ("genre:folk", ["Wake Me Up"]),
        ('"wake me"', ["Wake Me Up"]),
        ("avicii -levels", ["Wake Me Up"]),
        ("nothing", []),
        ("", []),
    ],
)
def test_search_tracks(library, query, expected) -> None:
    """Verify each track field, case, accents, phrases and exclusions in a track search."""
    assert _titles(library.search_tracks(query)) == expected


def test_title_ranks_first(library) -> None:
    """Verify a title match ranks above the same word in an album."""
    assert _titles(library.search_tracks("levels")) == ["Levels", "Bangarang"]


@pytest.mark.parametrize(
    ("query", "expected"), [("avici", ["Levels", "Wake Me Up"]), ("aivcii", ["Levels", "Wake Me Up"])]
)
def test_fuzzy(library, query, expected) -> None:
    """Verify a typo or a swap of two letters matches only with fuzzy search."""
    assert library.search_tracks(query) == []
    assert sorted(_titles(library.search_tracks(query, fuzzy=True))) == expected


@pytest.mark.parametrize("query", ["avii", "lev"])
def test_fuzzy_limits(library, query) -> None:
    """Verify fuzzy search allows a single typo per word, and doesn't match word prefixes."""
    assert library.search_tracks(query, fuzzy=True) == []


@pytest.mark.parametrize(("limit", "count"), [(1, 1), (None, 2)])
def test_limit(library, limit, count) -> None:
    """Verify the number of results follows the limit, None returning every match."""
    assert len(library.search_tracks("avicii", limit=limit)) == count


def test_default_limit() -> None:
    """Verify a search returns ten tracks unless told otherwise."""
    tracks = {str(i): {"Track ID": i, "Name": "Song"} for i in range(1, 13)}
    library = Library(io.BytesIO(plistlib.dumps({"Tracks": tracks})))
    assert len(library.search_tracks("song")) == 10


@pytest.mark.parametrize(
    ("query", "expected"),
    [("Wake: Me", ["Wake Me Up"]), ('"Wake [Me"', ["Wake Me Up"]), ("Halo (Live", []), ("title:", [])],
)
def test_invalid_syntax_searched_as_phrase(library, query, expected) -> None:
    """Verify text that isn't valid query syntax as typed is searched as a phrase instead of raising."""
    assert _titles(library.search_tracks(query)) == expected


@pytest.mark.parametrize("limit", [0, -1])
def test_invalid_limit(library, limit) -> None:
    """Verify a limit below 1 raises ValueError, instead of a tantivy panic or overflow."""
    with pytest.raises(ValueError, match=f"limit must be at least 1, or None for every match, not {limit}."):
        library.search_tracks("halo", limit=limit)


def test_pickle_and_copy_after_search(library) -> None:
    """Verify a searched library and playlist can be pickled and deep-copied, their indexes rebuilt on search."""
    library.search_tracks("halo")
    library.search_playlists("chill")
    library.playlists["8"].search("sirah")
    assert pickle.dumps(library)
    assert pickle.dumps(library.playlists["8"])
    clone = copy.deepcopy(library)
    assert _titles(clone.search_tracks("halo")) == ["Halo"]
    assert [p.name for p in clone.search_playlists("chill")] == ["Chill"]
    playlist = copy.deepcopy(library.playlists["8"])
    assert _titles(playlist.search("sirah")) == ["Bangarang"]


def test_empty_library() -> None:
    """Verify searching a library without tracks or playlists finds nothing."""
    library = Library(io.BytesIO(plistlib.dumps({})))
    assert library.search_tracks("halo", limit=None) == []
    assert library.search_playlists("chill") == []


def test_fixture_search(lib_02) -> None:
    """Verify a real library finds a track by its accented title typed without accents."""
    track = next((t for t in lib_02.tracks.values() if t.title and "é" in t.title), None)
    assert track is not None
    assert track in lib_02.search_tracks(track.title.replace("é", "e"), limit=None)


# --- Playlists ---


def test_search_playlists(library) -> None:
    """Verify playlists are found by name before description."""
    assert [p.name for p in library.search_playlists("house")] == ["House Party", "Chill"]
    assert [p.name for p in library.search_playlists("evening")] == ["Chill"]
    assert library.search_playlists("chil") == []
    assert [p.name for p in library.search_playlists("chil", fuzzy=True)] == ["Chill"]


def test_playlist_search(library) -> None:
    """Verify a playlist search only returns that playlist's tracks, and keeps the index out of to_dict()."""
    playlist = library.playlists["8"]
    assert _titles(playlist.search("avicii")) == ["Levels"]
    assert _titles(playlist.search("sirah")) == ["Bangarang"]
    assert playlist.search("sira") == []
    assert _titles(playlist.search("sira", fuzzy=True)) == ["Bangarang"]
    assert library.playlists["7"].search("levels") == []
    assert list(playlist.to_dict()) == ["id", "name", "description", "folder_id", "folder", "persistent_id", "tracks"]
