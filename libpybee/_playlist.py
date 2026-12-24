"""Define the `Playlist` object, one MusicBee playlist."""

# Standard library
from collections.abc import Iterator
from dataclasses import dataclass, field, fields
from typing import Any

# Local
from libpybee._track import Track


@dataclass(eq=False)
class Playlist:
    """A MusicBee playlist. Every attribute but `id` defaults to an empty value.

    Args:
        id: Playlist ID, as the `Playlist ID` XML tag when built by `Library`.
    """

    id: str
    name: str | None = None
    all_items: bool | None = None
    description: str | None = None
    folder_id: str | None = None
    persistent_id: str | None = None
    tracks: list[Track] = field(default_factory=list)

    def __iter__(self) -> Iterator[tuple[str, Any]]:
        """Iterate over the attributes as `(name, value)` pairs."""
        for f in fields(self):
            yield f.name, getattr(self, f.name)

    def __str__(self) -> str:
        """Format the playlist as `[ID] Name: N track(s).`."""
        return f"[{self.id}] {self.name}: {len(self.tracks)} track(s)."

    def to_dict(self) -> dict[str, Any]:
        """Return the playlist as a dictionary (tracks stay `Track` objects)."""
        return dict(self)


class DuplicatePlaylistError(Exception):
    """Raised when a library holds two playlists with the same ID."""
