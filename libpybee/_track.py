"""Define the `Track` object, one MusicBee library track."""

# Standard library
from dataclasses import dataclass
import datetime as dt

# Local
from libpybee._record import _Record


@dataclass(eq=False)
class Track(_Record):
    """A MusicBee track, built by :class:`~libpybee.Library` from its XML tags.

    Every attribute but ``id`` defaults to an empty value (``None``, ``()``, ``False`` or ``0``). Flags are ``True``
    when their XML tag is present (``Love`` holds ``"L"`` or ``"B"``, for loved or banned). Numeric tags typed in
    MusicBee (track, disc and movement numbers and counts) are ``int``, or the text itself when it isn't a whole number
    (``"A1"``). Multi-valued tags are tuples in MusicBee's order, without repeats: compare them with a tuple
    (``track.genre == ("House",)``), as a list never equals a tuple.
    """

    #: Track ID (``Track ID``), zero-padded to the number of digits of the track count.
    id: str

    # --- Base ---
    #: Track title (``Name``).
    title: str | None = None
    #: Displayed artist (``Artist``).
    artist: str | None = None

    # --- Optional ---
    #: Album title (``Album``).
    album: str | None = None
    #: Album artist (``Album Artist``).
    album_artist: str | None = None
    #: Album rating from 0 to 100 (``Album Rating``).
    album_rating: int | None = None
    #: Every artist of the track, main, guests and remixers (``Artist1``, ``Artist2``, ... or ``Artist``), in order.
    artist_list: tuple[str, ...] = ()
    #: Banned track (``Love`` is ``"B"``).
    banned: bool = False
    #: Bitrate in kbit/s (``Bit Rate``).
    bitrate: int | None = None
    #: Tempo in beats per minute (``BPM``): ``int``, ``float`` for a fractional tempo, ``None`` for non-numeric text.
    bpm: int | float | None = None
    #: Comments (``Comments``).
    comments: str | None = None
    #: Part of a compilation (``Compilation`` tag present).
    compilation: bool = False
    #: Composer (``Composer``).
    composer: str | None = None
    #: Every composer (``Composer1``, ``Composer2``, ... or ``Composer``), in order.
    composer_list: tuple[str, ...] = ()
    #: Date the track was added to the library (``Date Added``).
    date_added: dt.datetime | None = None
    #: Date the track was last modified (``Date Modified``).
    date_modified: dt.datetime | None = None
    #: Number of discs of the album (``Disc Count``).
    disc_count: int | str | None = None
    #: Disc number in the album (``Disc Number``), a string when not a number (``"CD"``).
    disc_number: int | str | None = None
    #: Encoder (``Encoder``).
    encoder: str | None = None
    #: Episode date, for podcasts (``Episode Date``).
    episode_date: str | None = None
    #: Local path of the file (``Location``, decoded to ``D:/Music/...``), or a stream's URL as is.
    file_location: str | None = None
    #: Genres (``Genre1``, ``Genre2``, ... or ``Genre``), in order.
    genre: tuple[str, ...] = ()
    #: Groupings (``Grouping`` split on ``"; "``), in order.
    grouping: tuple[str, ...] = ()
    #: File kind (``Kind``).
    kind: str | None = None
    #: Last play date (``Play Date UTC``).
    last_played: dt.datetime | None = None
    #: Duration in milliseconds (``Total Time``).
    length: int | None = None
    #: Loved track (``Love`` is ``"L"``).
    loved: bool = False
    #: Number of movements (``Movement Count``).
    movement_count: int | str | None = None
    #: Movement name (``Movement Name``).
    movement_name: str | None = None
    #: Movement number (``Movement Number``).
    movement_number: int | str | None = None
    #: Number of plays (``Play Count``).
    play_count: int = 0
    #: Persistent ID, stable across library exports (``Persistent ID``).
    persistent_id: str | None = None
    #: Rating from 0 to 100 (``Rating``).
    rating: int | None = None
    #: Original release date, as written by MusicBee (``Original Year``).
    release_date: str | None = None
    #: Sample rate in Hz (``Sample Rate``).
    sample_rate: int | None = None
    #: File size in bytes (``Size``).
    size: int | None = None
    #: Number of skips (``Skip Count``).
    skip_count: int = 0
    #: Last skip date (``Skip Date``).
    skip_date: dt.datetime | None = None
    #: Playback start offset in milliseconds (``Start``).
    start_time: int | None = None
    #: Playback stop offset in milliseconds (``End``).
    stop_time: int | None = None
    #: Number of tracks of the album (``Track Count``).
    track_count: int | str | None = None
    #: Track number in the album (``Track Number``), a string when not a number (``"A1"``, ``"1-12"``).
    track_number: int | str | None = None
    #: Track type (``Track Type``).
    track_type: str | None = None
    #: Classical work (``Work``).
    work: str | None = None
    #: Release year (``Year``), an ``int`` or a free-form string when MusicBee stores a full date.
    year: int | str | None = None

    def __str__(self) -> str:
        """Format the track as `[ID] Artist - Title`."""
        return f"[{self.id}] {self.artist} - {self.title}"


class DuplicateTrackError(Exception):
    """Raised when a library holds two tracks with the same ID."""


class MissingTrackError(KeyError):
    """Raised when a playlist references a track ID absent from the library (a ``KeyError``, as before)."""

    def __str__(self) -> str:
        """Show the message as is (`KeyError` would quote it)."""
        return str(self.args[0])
