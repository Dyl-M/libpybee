# Roadmap

## v0.3.0 — template alignment (released 2026-12-24)

- [x] Packaging on `pyproject.toml` + uv + hatchling, Python 3.11+
- [x] `Track` / `Playlist` dataclasses, private modules, per-library duplicate checks
- [x] File-like input, `composer_list`, `loved`, `start_time` / `stop_time`, `Playlist.description`, nested folders
- [x] pytest suite on both XML fixtures, ruff + mypy strict
- [x] CI: lint & test matrix, CodeQL, semantic release, trusted publishing, branch sync
- [x] Sphinx + Furo documentation
- [ ] conda-forge: recipe in review (`conda-forge/staged-recipes#36368`), then badge + `conda install` in the docs

## Next — API cleanup (small changes, mostly breaking: group them in one release)

- [x] Leave `Playlist.tracks` out of `repr()` (`field(repr=False)`): a 516-track playlist's repr is 520k characters
- [x] `artist_list`, `genre`, `composer_list` and `grouping` as tuples in MusicBee's order, deduplicated, default
  `()` (the order MusicBee stores and displays, which sorting loses; tuples are hashable for `groupby()` /
  `value_counts()`; `grouping` is `None` today). Comparing them with a list now returns `False`: document it
- [ ] `PlaylistFolder` dataclass instead of the `playlist_folders` dict of dicts, with its parent and child folders
- [ ] Rename `release_date` to `original_year`, after its XML tag (`Original Year`, a release date despite its
  name). It stays a string, only in the `YYYY` or `YYYY-MM-DD` format (a real calendar date): any other value raises a
  dedicated error listing every offending track ID and value in one go, to fix them in MusicBee in a single pass. Fix
  the 22 values of `test_lib_01` (several `"; "`-separated dates) in the same change, or every test using it fails
- [x] Clear error when `Playlist Items` references a missing track (`MissingTrackError`, a `KeyError` subclass)
- [ ] Search tracks and playlists by name (merges "search a playlist's tracks" and "search playlists by name")

## Next — tag coverage

- [ ] Map the tags found in real exports, most frequent first: `Publisher` (5510 tracks in `test_lib_02`),
  `Sort Title` / `Sort Artist` / `Sort Album` / `Sort Album Artist`, `Language`, `Keywords`, `Tempo`,
  `Volume Adjustment`, `Lyricist`, `Original Artist`, `Original Album`, `Mood`, `Origin`, `Conductor`,
  `Musician Credits`, `Episode Description`, flags `KeepTracksInSequence` and `RememberPlaybackPosition`
- [ ] `Track.extra`: every unmapped key kept as read, for user-defined custom tags (`DISPLAY ARTIST`,
  `Custom1..N`) whose names depend on each user's MusicBee settings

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
the library. It cannot replace the XML:
no playlists (stored in separate files), no `Track ID` / `Persistent ID` (the export generates them), an
undocumented format that MusicBee can change in any version, and some tag codes and header bytes still unidentified.

- [ ] Synthetic `.mbl` fixture (a personal database can't be shipped) and a header version check
- [ ] Opt-in reader for tracks only, documented as unofficial
- [ ] Playlists from MusicBee's playlist files, if their format proves as readable

## v1.0.0

- [ ] Freeze the API once the cleanup above has landed; remove `major_on_zero = false`

## Not planned

- libpytunes `Disabled` (#71), `Release Date` (#72), smart / genius playlist detection (#59) and `Distinguished Kind`
  (#57): iTunes-only keys, absent from MusicBee's export
- Writing back to the library: MusicBee owns its files, use its plugin API instead
- A pandas dependency: `pd.DataFrame(t.to_dict() for t in lib.tracks.values())` is one line
