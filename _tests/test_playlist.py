"""Tests for `libpybee._playlist`."""

# Local
from libpybee import Playlist, Track


def test_defaults_and_str() -> None:
    """Verify a bare Playlist has empty defaults and formats as expected."""
    playlist = Playlist(id="12345", name="Chill")
    assert str(playlist) == "[12345] Chill: 0 track(s)."
    assert playlist.tracks == []


def test_to_dict_keeps_track_objects() -> None:
    """Verify to_dict() keeps the Track objects of the playlist."""
    track = Track(id="1")
    playlist = Playlist(id="1", tracks=[track])
    assert playlist.to_dict()["tracks"] == [track]
    assert str(playlist).endswith("1 track(s).")
