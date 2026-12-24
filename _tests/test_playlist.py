"""Tests for `libpybee._playlist`."""

# Local
from libpybee import Playlist, Track


def test_defaults_and_str():
    playlist = Playlist(id="12345", name="Chill")
    assert str(playlist) == "[12345] Chill: 0 track(s)."
    assert playlist.tracks == []


def test_to_dict_keeps_track_objects():
    track = Track(id="1")
    playlist = Playlist(id="1", tracks=[track])
    assert playlist.to_dict()["tracks"] == [track]
    assert str(playlist).endswith("1 track(s).")
