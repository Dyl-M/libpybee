# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.0] - 2026-12-29

### Added

- `MissingTrackError` (a `KeyError`) when a playlist references a track absent from the library, naming the playlist
  and the track ID
- `Track.banned` (`Love` tag set to `"B"`)
- `PlaylistFolder`, with its `parent` folder, child `folders` and `playlists`; `Playlist.folder` links a playlist to
  its folder. Two folders with the same persistent ID raise `DuplicatePlaylistError`
- Full-text search: `Library.search_tracks()` (title, artists, album artist, album, composers, genres),
  `Library.search_playlists()` (name, description) and `Playlist.search()`, ranked, ignoring case and accents, in
  the tantivy query language, with optional typo tolerance (`fuzzy=True`) and a `limit` (10 by default)
- `tantivy` runtime dependency (`>=0.27,<0.28`), the search engine

### Changed

- **Breaking:** `Track.artist_list`, `genre`, `composer_list` and `grouping` are tuples in MusicBee's order, repeats
  dropped, instead of sorted lists; `grouping` defaults to `()` instead of `None`. A list never equals a tuple:
  compare with `("House",)`, not `["House"]`
- **Breaking:** `Track.release_date` is renamed `original_year`, after its XML tag (`Original Year`), and is a tuple
  of dates split on `"; "`, each kept as written (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`), default `()`
- **Breaking:** `Library.playlist_folders` holds `PlaylistFolder` objects instead of dicts: `folder["folder_name"]`
  becomes `folder.name`, `folder_alternate_id` becomes `id`, `parent_id` and `playlists` become attributes
- `repr()` of a `Playlist` leaves out its tracks
- API reference: every `Track`, `Playlist` and `Library` attribute is listed with its type, default and XML
  tag, documented next to its definition, instead of hand-written tables
- API reference: document iteration over `Track` and `Playlist` attributes (`__iter__`, as used by `dict(track)`)

### Removed

- The `unidecode` dependency
- **Breaking:** `Playlist.all_items`: MusicBee writes `All Items` as `True` on every playlist and folder

### Fixed

- Libraries with text in a numeric tag (`A1` or `1-12` as track number, `CD` as disc number, `128.000000` as BPM)
  load instead of failing in `plistlib`: those tags are read as `None`, with one `UserWarning` per library listing
  every track ID, tag and value to fix in MusicBee. A BPM written as a decimal becomes a number instead (`179`, or a
  `float` such as `128.5`)
- Banned tracks (`Love` set to `"B"`) are no longer reported as loved
- `Track.file_location` keeps a stream's `http://` URL as is instead of dropping its host

## [0.3.0] - 2026-12-24

### Added

- `Library` reads the MusicBee XML export from a binary file-like object as well as a path (from libpytunes issue
  #67); iTunes binary plists are not supported
- `Track.composer_list` from MusicBee's `Composer1`, `Composer2`, ... tags
- `Track.loved` (`Love` tag) and `Track.start_time` / `Track.stop_time` (`Start` / `End` tags, in milliseconds)
- `Playlist.description` (`Description` tag)
- `parent_id` on playlist folders, linking nested folders to their parent
- `__version__`, `__author__`, `__all__` and a `py.typed` marker (PEP 561)
- Sphinx documentation (Furo theme): getting started, examples and an API reference with attribute to XML tag tables
- Contributing guide, security policy and roadmap
- CI: lint (ruff, yamllint), strict type checking (mypy), tests on the highest and lowest allowed dependency versions,
  CodeQL analysis, and DeepSource coverage reporting
- Automated releases with python-semantic-release and PyPI publishing through trusted publishing (OIDC)
- `main` → `dev` / `docs` back-merge after every release

### Changed

- **Breaking:** `Track` and `Playlist` are dataclasses built with `Track(id=...)` / `Playlist(id=...)` instead of
  `Track(t_id=...)` / `Playlist(p_id=...)` (from libpytunes PR #75); equality and hashing stay identity-based
- **Breaking:** modules are private (`libpybee._library`, `_track`, `_playlist`): import every name from `libpybee`
- **Breaking:** duplicate track and playlist IDs are checked per library instead of process-wide
- **Breaking:** values keep the type MusicBee writes in the XML: `Track.rating` and `Track.album_rating` are `int`,
  `Track.compilation` defaults to `False` and `Track.genre` to `[]`
- **Breaking:** require Python 3.11 or newer
- Package with `pyproject.toml`, uv and hatchling; the runtime dependency is a compatible range (`unidecode>=1.4,<2`)
- Release tags are `v`-prefixed; earlier tags and releases are renamed `v0.1.0` to `v0.2.1`
- Register playlist folders before playlists, so a playlist listed before its folder is still attached to it
- URL-decode `Library.music_folder`; `Library.__str__` shows the library file and the music folder
- Keep the XML test fixtures in `_tests/fixtures/` and replace the unittest script with a pytest suite
- Maintain `CHANGELOG.md` by hand in the Keep a Changelog format
- Target `dev` with monthly Dependabot updates (uv and GitHub Actions)

### Removed

- `Track.all_tracks` and `Playlist.all_playlists` class sets
- Support for Python 3.8, 3.9 and 3.10 (end-of-life)
- `setup.py` and `requirements.txt`
- mkdocs documentation site and the `_examples` scripts, replaced by the Sphinx documentation
- Changelog generation bot

### Fixed

- `Track.file_location` no longer starts with `/` before the drive letter (`/D:/Music/...`)
- `Track.episode_date` is a declared `Track` attribute (it was set on an undeclared attribute)
- Loading two libraries in the same process no longer raises `DuplicateTrackError`

## [0.2.1] - 2025-05-16

### Changed

- Update the `unidecode` requirement to `~=1.4.0`
- Check dependencies monthly, grouped in a single pull request
- Add the project visual to the README

## [0.2.0] - 2024-08-30

### Added

- `Library.playlist_folders`: every playlist folder, keyed by its Playlist Persistent ID
- `Playlist.folder_id`
- Documentation website on GitHub Pages (usage and references)
- Example scripts

### Changed

- Make `Library.get_tracks`, `get_playlist` and `multi_tag` private

### Removed

- `Library.n_tracks`, `Library.n_playlists`, `Playlist.n_tracks` and `Track.episode_date`

## [0.1.1] - 2024-08-20

### Changed

- Zero-pad track and playlist IDs to the number of digits of the track count
- Run the test workflow on the `dev` branch too
- Update README badges, usage section and installation commands

### Fixed

- `Track.grouping` is `None` when the `Grouping` tag is not filled

## [0.1.0] - 2024-08-20

### Added

- First release, forked from [libpytunes](https://github.com/liamks/libpytunes) and rewritten for MusicBee's library
  export: `Library`, `Track` and `Playlist` objects, multi-valued `Artist` / `Genre` tags
- Unit tests on Python 3.8 to 3.11 with two real MusicBee libraries
- PyPI publishing workflow, issue templates and DeepSource configuration

### Removed

- Source code inherited from libpytunes

[Unreleased]: https://github.com/Dyl-M/libpybee/compare/v0.4.0...dev
[0.4.0]: https://github.com/Dyl-M/libpybee/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/Dyl-M/libpybee/compare/v0.2.1...v0.3.0
[0.2.1]: https://github.com/Dyl-M/libpybee/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/Dyl-M/libpybee/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/Dyl-M/libpybee/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/Dyl-M/libpybee/tree/v0.1.0
