"""Define the `Playlist` object, one MusicBee playlist."""

# Standard library
from dataclasses import dataclass, field

# Local
from libpybee._record import _Record
from libpybee._track import Track


@dataclass(eq=False)
class Playlist(_Record):
    """A MusicBee playlist, built by :class:`~libpybee.Library` from its XML tags.

    Every attribute but ``id`` defaults to an empty value (``None`` or ``[]``).
    """

    #: Playlist ID (``Playlist ID``).
    id: str
    #: Playlist name (``Name``).
    name: str | None = None
    #: Whether the playlist shows all items (``All Items``).
    all_items: bool | None = None
    #: Playlist description (``Description``).
    description: str | None = None
    #: Persistent ID of the parent folder (``Parent Persistent ID``), a key of
    #: :attr:`Library.playlist_folders <libpybee.Library.playlist_folders>`.
    folder_id: str | None = None
    #: Persistent ID (``Playlist Persistent ID``).
    persistent_id: str | None = None
    #: The library's :class:`~libpybee.Track` objects in playlist order (``Playlist Items``), left out of ``repr()``.
    tracks: list[Track] = field(default_factory=list, repr=False)

    def __str__(self) -> str:
        """Format the playlist as `[ID] Name: N track(s).`."""
        return f"[{self.id}] {self.name}: {len(self.tracks)} track(s)."


class DuplicatePlaylistError(Exception):
    """Raised when a library holds two playlists with the same ID."""
