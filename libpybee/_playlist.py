"""Define the `Playlist` and `PlaylistFolder` objects, MusicBee playlists and the folders holding them."""

# Standard library
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any

# Local
from libpybee._record import _Record
from libpybee._search import _index_tracks, _SearchIndex, _without_indexes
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

    def search(self, query: str, *, fuzzy: bool = False, limit: int | None = 10) -> list[Track]:
        """Search this playlist's tracks, as :meth:`Library.search_tracks <libpybee.Library.search_tracks>` does.

        Query fields are ``title`` (weighted highest), ``artist``, ``album_artist``, ``album``, ``composer`` and
        ``genre``. The index is built on the first search: later changes to :attr:`tracks` are not picked up.

        Args:
            query: Words, ``"phrases"``, fields (``artist:avicii``) and operators (``AND``, ``OR``, ``-word``), in
                the tantivy query language. Case and accents are ignored. Text that isn't valid syntax as typed (a
                title such as ``Re: Stacks``) is searched as a phrase.
            fuzzy: Also match words one typo away (``avici`` finds ``Avicii``).
            limit: Maximum number of tracks returned, at least 1, ``None`` for every match.

        Returns:
            The matching tracks, best match first.

        Raises:
            ValueError: ``limit`` is below 1.
        """
        return self._search_index.search(query, fuzzy, limit)

    @cached_property
    def _search_index(self) -> _SearchIndex[Track]:
        """Index the tracks on first search."""
        return _index_tracks(self.tracks)

    def __getstate__(self) -> dict[str, Any]:
        """Leave the search index out of pickles and copies: it is rebuilt on the next search."""
        return _without_indexes(self.__dict__)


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
