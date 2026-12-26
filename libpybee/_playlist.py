"""Define the `Playlist` and `PlaylistFolder` objects, MusicBee playlists and the folders holding them."""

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
    #: The parent :class:`~libpybee.PlaylistFolder`, ``None`` at the top level or when the folder is absent, left out of
    #: ``repr()``.
    folder: "PlaylistFolder | None" = field(default=None, repr=False)
    #: Persistent ID (``Playlist Persistent ID``).
    persistent_id: str | None = None
    #: The library's :class:`~libpybee.Track` objects in playlist order (``Playlist Items``), left out of ``repr()``.
    tracks: list[Track] = field(default_factory=list, repr=False)

    def __str__(self) -> str:
        """Format the playlist as `[ID] Name: N track(s).`."""
        return f"[{self.id}] {self.name}: {len(self.tracks)} track(s)."


@dataclass(eq=False)
class PlaylistFolder(_Record):
    """A MusicBee playlist folder, built by :class:`~libpybee.Library` from its XML tags.

    Folders can be nested. Every attribute but ``id`` defaults to an empty value (``None`` or ``[]``); the links to
    other objects are left out of ``repr()``.
    """

    #: Folder ID (``Playlist ID``).
    id: str
    #: Folder name (``Name``).
    name: str | None = None
    #: Persistent ID of the parent folder (``Parent Persistent ID``), ``None`` at the top level.
    parent_id: str | None = None
    #: The parent :class:`~libpybee.PlaylistFolder`, ``None`` at the top level or when the folder is absent.
    parent: "PlaylistFolder | None" = field(default=None, repr=False)
    #: Persistent ID (``Playlist Persistent ID``), its key in
    #: :attr:`Library.playlist_folders <libpybee.Library.playlist_folders>`.
    persistent_id: str | None = None
    #: The child folders, in XML order.
    folders: list["PlaylistFolder"] = field(default_factory=list, repr=False)
    #: The :class:`~libpybee.Playlist` objects in this folder, in XML order.
    playlists: list[Playlist] = field(default_factory=list, repr=False)


class DuplicatePlaylistError(Exception):
    """Raised when a library holds two playlists, or two playlist folders, with the same ID."""
