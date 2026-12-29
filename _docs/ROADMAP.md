# Roadmap

## v0.3.0 — template alignment (released 2026-12-24)

- [x] Packaging on `pyproject.toml` + uv + hatchling, Python 3.11+
- [x] `Track` / `Playlist` dataclasses, private modules, per-library duplicate checks
- [x] File-like input, `composer_list`, `loved`, `start_time` / `stop_time`, `Playlist.description`, nested folders
- [x] pytest suite on both XML fixtures, ruff + mypy strict
- [x] CI: lint & test matrix, CodeQL, semantic release, trusted publishing, branch sync
- [x] Sphinx + Furo documentation
- [ ] conda-forge: recipe in review (`conda-forge/staged-recipes#36368`), then badge + `conda install` in the docs

## v0.4.0 — API cleanup and search (released 2026-12-29)

### Fixes from more real exports

Three more user exports (5210, 26760 and 739 tracks, MusicBee 3.6 and 3.7; kept out of the repository) were checked
against the parser and this roadmap, along with both fixtures.

- [x] Load libraries with text in a numeric tag: MusicBee writes `A1` / `1-12` (track number), `CD` (disc number),
  `128.000000` (BPM) inside `<integer>`, which made `plistlib` reject the whole 26760-track export. These look like
  input errors: they are read as `None` with one warning listing them all (a decimal BPM is converted instead)
- [x] Tell banned tracks (`Love` = `"B"`) from loved ones (`"L"`): `Track.banned`
- [x] Keep a stream's `http://` `Location` as is (its host was dropped)

### API cleanup (small changes, mostly breaking: grouped in one release)

- [x] Leave `Playlist.tracks` out of `repr()` (`field(repr=False)`): a 516-track playlist's repr is 520k characters
- [x] `artist_list`, `genre`, `composer_list` and `grouping` as tuples in MusicBee's order, deduplicated, default
  `()` (the order MusicBee stores and displays, which sorting loses; tuples are hashable for `groupby()` /
  `value_counts()`; `grouping` is `None` today). Comparing them with a list now returns `False`: document it
- [x] `PlaylistFolder` dataclass instead of the `playlist_folders` dict of dicts, with its parent and child folders
- [x] Rename `release_date` to `original_year`, after its XML tag (`Original Year`, a release date despite its
  name), as a tuple of strings split on `"; "` like `grouping`. No error on unusual values: `YYYY`, `YYYY-MM` and
  `YYYY-MM-DD` all occur, and several `"; "`-separated dates appear in three of five exports (`test_lib_01`
  included), which a strict format would refuse to load. Values in another format (a 3-digit year typo) stay as
  written
- [x] Drop `Playlist.all_items`: `All Items` is `True` on every playlist and folder of all five exports
- [x] Clear error when `Playlist Items` references a missing track (`MissingTrackError`, a `KeyError` subclass)
- [x] Search tracks and playlists by name (merges "search a playlist's tracks" and "search playlists by name"):
  full-text search on tantivy, ranked, case and accent insensitive, optional typo tolerance

## Next — tag coverage

- [ ] `Track.extra` first: every unmapped key kept as read. The most frequent unmapped tags differ from one export to
  the next (`FileHeaderGain` on all 26759 Opus files of one, `DISPLAY ARTIST` on 2342 tracks of another), and
  user-defined tags (`DISPLAY ARTIST`, `Custom1..N`, `Quality`, `LastFmScrobble`) depend on each user's settings
- [ ] Then map the common tags, most frequent first: `Publisher` (15141 tracks in one export), `Language`,
  `Sort Title` / `Sort Artist` / `Sort Album` / `Sort Album Artist` / `Sort Composer`, `Lyricist`, `Conductor`,
  `Keywords`, `Tempo`, `Volume Adjustment`, `FileHeaderGain`, `Original Artist`, `Original Album`, `Mood`, `Origin`,
  `Musician Credits`, `Episode Description`, flags `KeepTracksInSequence` and `RememberPlaybackPosition`

## Next — playlists in and out, library tools

- [ ] Export a playlist to `.m3u8` (MusicBee and most players import it)
- [ ] Load an external `.m3u` playlist (not attached to MusicBee) into a `Library`
- [ ] Compare two exports by `persistent_id`: added / removed tracks, play count and rating changes
- [ ] Report tracks whose `file_location` no longer exists
- [ ] Small CLI (`python -m libpybee`): library summary, JSON dump, playlist export, export comparison

## Exploratory — native `MusicBeeLibrary.mbl` reader

The binary database can be read without exporting: on a 5440-record file every library track matched its XML twin (size,
sample rate, bitrate, duration, rating, play count, dates). It also holds data the XML drops: artist roles (main,
featured, presenter, remixer; the XML only keeps their order), ReplayGain values, sub-second dates, and files outside
the library. It cannot replace the XML: no playlists (stored in separate files), no `Track ID` / `Persistent ID` (the
export generates them), an undocumented format that MusicBee can change in any version, and some tag codes and header
bytes still unidentified.

- [ ] Synthetic `.mbl` fixture (a personal database can't be shipped) and a header version check: the byte at offset 4
  is `02` or `03` in two databases written by the same MusicBee 3.7
- [ ] Opt-in reader for tracks only, documented as unofficial
- [ ] Playlists from MusicBee's playlist files, if their format proves as readable

## v1.0.0

- [ ] Freeze the API once the cleanup above has landed; remove `major_on_zero = false`

## Not planned

- libpytunes `Disabled` (#71), `Release Date` (#72), smart / genius playlist detection (#59) and `Distinguished Kind`
  (#57): iTunes-only keys, absent from MusicBee's export
- Writing back to the library: MusicBee owns its files, use its plugin API instead
- `album_artist_list`: `Album Artist` names the album's main artist or artists as one value, and MusicBee exports no
  `Album Artist1..N`, so splitting it would be a convention of libpybee alone. Each artist of a track is already in
  `artist_list`
- A pandas dependency: `pd.DataFrame(t.to_dict() for t in lib.tracks.values())` is one line
