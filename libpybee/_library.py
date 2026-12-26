"""Define the `Library` object, the parsed MusicBee "iTunes" XML library."""

# Standard library
import os
import plistlib
import re
from typing import IO, Any
import urllib.parse as u_parse

# Local
from libpybee._playlist import DuplicatePlaylistError, Playlist
from libpybee._track import DuplicateTrackError, MissingTrackError, Track

# === Constants ===

_DRIVE_PATH = re.compile(r"^/[A-Za-z]:")
# MusicBee writes free-text tags (`A1`, `CD`, `128.000000`) inside <integer>, which plistlib rejects
_NON_INT = re.compile(rb"<integer>(?!-?\d+</integer>)([^<]*)</integer>")


# === Helpers ===


def _url_to_path(url: str) -> str:
    """Convert a `file://localhost/...` URL from the XML into a local path.

    Args:
        url: URL as written by MusicBee (percent-encoded).

    Returns:
        The decoded path, without the leading `/` before a Windows drive letter (`D:/Music/...`). Any other URL
        (a radio stream's `http://...`) is returned unchanged.
    """
    parsed = u_parse.urlparse(url)
    if parsed.scheme != "file":
        return url
    path = u_parse.unquote(parsed.path)
    return path[1:] if _DRIVE_PATH.match(path) else path


def _multi_tag(attributes: dict[str, Any], name: str) -> tuple[str, ...]:
    """Collect a multi-valued tag (`Artist1`, `Artist2`, ...), falling back to the single tag (`Artist`).

    Args:
        attributes: Track attributes from the XML.
        name: Tag name, without index.

    Returns:
        The values in MusicBee's order, repeats dropped (first kept), or `()` when the tag is absent.
    """
    if f"{name}1" not in attributes:
        return (attributes[name],) if name in attributes else ()

    values = []
    idx = 1
    while f"{name}{idx}" in attributes:
        values.append(attributes[f"{name}{idx}"])
        idx += 1
    return tuple(dict.fromkeys(values))


def _number(value: int | str | None) -> int | float | None:
    """Turn a BPM written as decimal text (`"179.000000"`) into a number, an `int` when whole; `None` for other text."""
    if not isinstance(value, str):
        return value
    try:
        number = float(value)
    except ValueError:
        return None
    return int(number) if number.is_integer() else number


def _int_or_none(value: str | None) -> int | None:
    """Cast an optional XML value to `int` (MusicBee writes `Start` / `End` as strings)."""
    return None if value is None else int(value)


# === Library ===


class Library:
    """A parsed MusicBee library.

    Args:
        lib_path: Path to the "iTunes" XML file exported by MusicBee, or a binary file-like object holding that XML.

    Raises:
        DuplicateTrackError: Two tracks share the same ID.
        DuplicatePlaylistError: Two playlists share the same ID.
        MissingTrackError: A playlist references a track absent from the library.
    """

    def __init__(self, lib_path: str | os.PathLike[str] | IO[bytes]) -> None:
        """Read the XML file and build every `Track`, `Playlist` and playlist folder."""
        if isinstance(lib_path, (str, os.PathLike)):
            #: The ``lib_path`` argument, ``None`` when the library was read from a file-like object.
            self.lib_path: str | os.PathLike[str] | None = lib_path
            with open(lib_path, "rb") as lib_file:
                data = lib_file.read()
        else:
            self.lib_path = None
            data = lib_path.read()
        mbl = plistlib.loads(_NON_INT.sub(rb"<string>\1</string>", data))

        # --- Library information ---
        #: Format version written by MusicBee (``Major Version``).
        self.major_version: int | None = mbl.get("Major Version")
        #: Format version written by MusicBee (``Minor Version``).
        self.minor_version: int | None = mbl.get("Minor Version")
        #: MusicBee version (``Application Version``).
        self.app_version: str | None = mbl.get("Application Version")
        #: Music folder as a local path (``Music Folder``, decoded to ``D:/Music/MusicBee/``).
        self.music_folder: str = _url_to_path(mbl.get("Music Folder", ""))
        #: Library identifier (``Library Persistent ID``).
        self.lib_id: str | None = mbl.get("Library Persistent ID")

        # --- Tracks & playlists ---
        tracks_raw: dict[str, dict[str, Any]] = mbl.get("Tracks", {})
        self._id_width = len(str(len(tracks_raw)))
        #: Every :class:`~libpybee.Track`, keyed by zero-padded ``Track ID``.
        self.tracks: dict[str, Track] = {}
        #: Every :class:`~libpybee.Playlist` (folders excluded), keyed by ``Playlist ID``.
        self.playlists: dict[str, Playlist] = {}
        #: Every playlist folder, keyed by ``Playlist Persistent ID``, as a dict with ``folder_name``,
        #: ``folder_alternate_id`` (``Playlist ID``), ``parent_id`` (parent folder's persistent ID, ``None`` at the
        #: top level) and ``playlists`` (list of :class:`~libpybee.Playlist`).
        self.playlist_folders: dict[str, dict[str, Any]] = {}
        self._load_tracks(tracks_raw)
        self._load_playlists(mbl.get("Playlists", []))

    def __str__(self) -> str:
        """Summarize the library."""
        return (
            "- MusicBee Library Information -\n"
            f"* MusicBee Version: {self.app_version}\n"
            f"* Library ID: {self.lib_id}\n"
            f"* Library file: {self.lib_path}\n"
            f"* Music folder: {self.music_folder}\n"
            f"* Major Version: {self.major_version}\n"
            f"* Minor Version: {self.minor_version}\n"
            f"* Number of tracks: {len(self.tracks)}\n"
            f"* Number of playlists: {len(self.playlists)}\n"
            f"* Number of playlist folders: {len(self.playlist_folders)}"
        )

    # --- Loaders ---

    def _track_id(self, raw_id: int) -> str:
        """Format a `Track ID` XML value as a zero-padded string key."""
        return f"{raw_id:0{self._id_width}d}"

    def _load_tracks(self, tracks_raw: dict[str, dict[str, Any]]) -> None:
        """Build a `Track` for each XML track and store it in `tracks`."""
        for attributes in tracks_raw.values():
            t_id = self._track_id(attributes["Track ID"])
            if t_id in self.tracks:
                raise DuplicateTrackError(f"Track ID {t_id} already exists in this library.")

            get = attributes.get
            self.tracks[t_id] = Track(
                id=t_id,
                title=get("Name"),
                artist=get("Artist"),
                album=get("Album"),
                album_artist=get("Album Artist"),
                album_rating=get("Album Rating"),
                artist_list=_multi_tag(attributes, "Artist"),
                bitrate=get("Bit Rate"),
                bpm=_number(get("BPM")),
                comments=get("Comments"),
                compilation="Compilation" in attributes,
                composer=get("Composer"),
                composer_list=_multi_tag(attributes, "Composer"),
                date_added=get("Date Added"),
                date_modified=get("Date Modified"),
                disc_count=get("Disc Count"),
                disc_number=get("Disc Number"),
                encoder=get("Encoder"),
                episode_date=get("Episode Date"),
                file_location=_url_to_path(attributes["Location"]) if "Location" in attributes else None,
                genre=_multi_tag(attributes, "Genre"),
                grouping=tuple(dict.fromkeys(attributes["Grouping"].split("; "))) if "Grouping" in attributes else (),
                kind=get("Kind"),
                last_played=get("Play Date UTC"),
                length=get("Total Time"),
                loved=get("Love") == "L",
                banned=get("Love") == "B",
                movement_count=get("Movement Count"),
                movement_name=get("Movement Name"),
                movement_number=get("Movement Number"),
                play_count=get("Play Count", 0),
                persistent_id=get("Persistent ID"),
                rating=get("Rating"),
                release_date=get("Original Year"),
                sample_rate=get("Sample Rate"),
                size=get("Size"),
                skip_count=get("Skip Count", 0),
                skip_date=get("Skip Date"),
                start_time=_int_or_none(get("Start")),
                stop_time=_int_or_none(get("End")),
                track_count=get("Track Count"),
                track_number=get("Track Number"),
                track_type=get("Track Type"),
                work=get("Work"),
                year=get("Year"),
            )

    def _playlist_tracks(self, p_id: str, items: list[dict[str, Any]]) -> list[Track]:
        """Resolve a playlist's `Playlist Items` into the library's `Track` objects, in order."""
        tracks = []
        for item in items:
            t_id = self._track_id(item["Track ID"])
            if t_id not in self.tracks:
                raise MissingTrackError(f"Playlist {p_id} references Track ID {t_id}, absent from this library.")
            tracks.append(self.tracks[t_id])
        return tracks

    def _load_playlists(self, playlists_raw: list[dict[str, Any]]) -> None:
        """Build playlist folders, then a `Playlist` for each XML playlist, linked to its folder."""
        # Folders first, so a playlist listed before its folder still finds it
        for attributes in playlists_raw:
            if attributes.get("Folder"):
                self.playlist_folders[attributes["Playlist Persistent ID"]] = {
                    "folder_name": attributes.get("Name"),
                    "folder_alternate_id": str(attributes.get("Playlist ID")),
                    "parent_id": attributes.get("Parent Persistent ID"),
                    "playlists": [],
                }

        for attributes in playlists_raw:
            if attributes.get("Folder"):
                continue

            p_id = str(attributes.get("Playlist ID"))
            if p_id in self.playlists:
                raise DuplicatePlaylistError(f"Playlist ID {p_id} already exists in this library.")

            playlist = Playlist(
                id=p_id,
                name=attributes.get("Name"),
                all_items=attributes.get("All Items"),
                description=attributes.get("Description"),
                folder_id=attributes.get("Parent Persistent ID"),
                persistent_id=attributes.get("Playlist Persistent ID"),
                tracks=self._playlist_tracks(p_id, attributes.get("Playlist Items", [])),
            )
            self.playlists[p_id] = playlist

            if playlist.folder_id is not None and playlist.folder_id in self.playlist_folders:
                self.playlist_folders[playlist.folder_id]["playlists"].append(playlist)
