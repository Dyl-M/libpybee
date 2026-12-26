"""Tests for `libpybee._playlist`."""

# Local
from libpybee import Playlist, PlaylistFolder, Track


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


def test_folder_repr_and_equality_with_cycles() -> None:
    """Verify linked folders and playlists keep repr() short and compare by identity, despite their cycles."""
    parent = PlaylistFolder(id="1", name="Parent", persistent_id="P")
    child = PlaylistFolder(id="2", name="Child", parent_id="P", parent=parent, persistent_id="C")
    playlist = Playlist(id="3", folder_id="C", folder=child)
    parent.folders.append(child)
    child.playlists.append(playlist)
    assert repr(child) == "PlaylistFolder(id='2', name='Child', parent_id='P', persistent_id='C')"
    assert "folder=" not in repr(playlist)
    assert child == parent.folders[0]
    assert child != PlaylistFolder(id="2", name="Child", parent_id="P", persistent_id="C")
    assert child.to_dict()["playlists"] == [playlist]


def test_folder_mutable_defaults_are_not_shared() -> None:
    """Verify the folders and playlists list defaults are not shared between folders."""
    a, b = PlaylistFolder(id="1"), PlaylistFolder(id="2")
    a.folders.append(b)
    a.playlists.append(Playlist(id="1"))
    assert (b.folders, b.playlists, b.parent) == ([], [], None)
