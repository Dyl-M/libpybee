"""Define the `Track` object, one MusicBee library track."""

# Standard library
from collections.abc import Iterator
from dataclasses import dataclass, field, fields
import datetime as dt
from typing import Any


@dataclass(eq=False)
class Track:
    """A MusicBee track. Every attribute but `id` defaults to an empty value.

    Args:
        id: Track ID, as the zero-padded `Track ID` XML tag when built by `Library`.
    """

    id: str

    # --- Base ---
    title: str | None = None
    artist: str | None = None

    # --- Optional ---
    album: str | None = None
    album_artist: str | None = None
    album_rating: int | None = None
    artist_list: list[str] = field(default_factory=list)
    bitrate: int | None = None
    bpm: int | None = None
    comments: str | None = None
    compilation: bool = False
    composer: str | None = None
    composer_list: list[str] = field(default_factory=list)
    date_added: dt.datetime | None = None
    date_modified: dt.datetime | None = None
    disc_count: int | None = None
    disc_number: int | None = None
    encoder: str | None = None
    episode_date: str | None = None
    file_location: str | None = None
    genre: list[str] = field(default_factory=list)
    grouping: list[str] | None = None
    kind: str | None = None
    last_played: dt.datetime | None = None
    length: int | None = None
    loved: bool = False
    movement_count: int | None = None
    movement_name: str | None = None
    movement_number: int | None = None
    play_count: int = 0
    persistent_id: str | None = None
    rating: int | None = None
    release_date: str | None = None
    sample_rate: int | None = None
    size: int | None = None
    skip_count: int = 0
    skip_date: dt.datetime | None = None
    start_time: int | None = None
    stop_time: int | None = None
    track_count: int | None = None
    track_number: int | None = None
    track_type: str | None = None
    work: str | None = None
    year: int | str | None = None

    def __iter__(self) -> Iterator[tuple[str, Any]]:
        """Iterate over the attributes as `(name, value)` pairs."""
        for f in fields(self):
            yield f.name, getattr(self, f.name)

    def __str__(self) -> str:
        """Format the track as `[ID] Artist - Title`."""
        return f"[{self.id}] {self.artist} - {self.title}"

    def to_dict(self) -> dict[str, Any]:
        """Return the track as a dictionary."""
        return dict(self)


class DuplicateTrackError(Exception):
    """Raised when a library holds two tracks with the same ID."""
