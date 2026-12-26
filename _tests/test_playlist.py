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


def test_repr_leaves_out_tracks() -> None:
    """Verify repr() leaves out the tracks, which make it huge on real playlists."""
    playlist = Playlist(id="1", name="Chill", tracks=[Track(id="1")])
    assert "tracks" not in repr(playlist)
    assert "name='Chill'" in repr(playlist)


def test_mutable_defaults_are_not_shared() -> None:
    """Verify the tracks list default is not shared between playlists."""
    a, b = Playlist(id="1"), Playlist(id="2")
    a.tracks.append(Track(id="1"))
    assert b.tracks == []
