"""libpybee: a MusicBee library parser (based on Liam Kaufman's "libpytunes")."""

from libpybee._library import Library
from libpybee._playlist import DuplicatePlaylistError, Playlist, PlaylistFolder
from libpybee._track import DuplicateTrackError, MissingTrackError, Track

__version__ = "0.3.0"
__author__ = 'Dylan "dyl-m" Monfret'

__all__ = [
    # Core
    "Library",
    "Playlist",
    "PlaylistFolder",
    "Track",
    # Exceptions
    "DuplicatePlaylistError",
    "DuplicateTrackError",
    "MissingTrackError",
]
