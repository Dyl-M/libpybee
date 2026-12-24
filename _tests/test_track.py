"""Tests for `libpybee._track`."""

# Local
from libpybee import Track


def test_defaults() -> None:
    """Verify a bare Track has empty defaults."""
    track = Track(id="X001")
    assert str(track) == "[X001] None - None"
    assert track.artist_list == []
    assert track.play_count == 0
    assert track.loved is False


def test_mutable_defaults_are_not_shared() -> None:
    """Verify list defaults are not shared between tracks."""
    a, b = Track(id="1"), Track(id="2")
    a.artist_list.append("deadmau5")
    assert b.artist_list == []


def test_same_id_allowed_outside_a_library() -> None:
    """Verify tracks with the same ID can coexist outside a library."""
    # Uniqueness is a per-library concern, not a process-wide one
    a, b = Track(id="1"), Track(id="1")
    assert a != b  # identity equality, as before the dataclass rewrite
    assert len({a, b}) == 2  # still hashable


def test_to_dict_and_iter() -> None:
    """Verify to_dict() and iteration expose every attribute in order."""
    track = Track(id="X002", artist="deadmau5", title="Strobe")
    data = track.to_dict()
    assert str(track) == "[X002] deadmau5 - Strobe"
    assert data["id"] == "X002"
    assert data["title"] == "Strobe"
    assert list(data) == [name for name, _ in track]
