# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `Library` reads the MusicBee XML export from a binary file-like object as well as a path (from libpytunes issue
  #67)
- `Track.composer_list` from MusicBee's `Composer1`, `Composer2`, ... tags
- `Track.loved` (`Love` tag), `Track.start_time` / `Track.stop_time` (`Start` / `End` tags, milliseconds)
- `Playlist.description` (`Description` tag)
- Playlist folders record their parent folder in `parent_id` (nested folders)
- `__version__`, `__all__` and a `py.typed` marker (PEP 561)
- Sphinx documentation (Furo theme) with an API reference generated from the docstrings, replacing the mkdocs site
  and the `_examples` scripts

### Changed

- **Breaking:** `Track` and `Playlist` are dataclasses built with `Track(id=...)` / `Playlist(id=...)` instead of
  `Track(t_id=...)` / `Playlist(p_id=...)` (from libpytunes PR #75)
- **Breaking:** modules are private (`libpybee._library`, ...); import every name from `libpybee` directly
- **Breaking:** duplicate IDs are checked per library; the `Track.all_tracks` and `Playlist.all_playlists` class
  sets are removed
- **Breaking:** `Track.rating` and `Track.album_rating` are `int` (as written in the XML), `Track.compilation`
  defaults to `False` and `Track.genre` to `[]`
- **Breaking:** requires Python 3.11 or newer (3.8, 3.9 and 3.10 are end-of-life)
- Packaging moves to `pyproject.toml` (hatchling, uv); releases are automated with python-semantic-release and
  published to PyPI through trusted publishing, with `v`-prefixed tags
- `music_folder` is URL-decoded; `Library.__str__` shows the library file and the music folder

### Fixed

- `Track.file_location` no longer starts with `/` before the drive letter (`/D:/Music/...`)
- `Track.episode_date` is declared on `Track` (it was set by `Library` on an undeclared attribute)
- Loading two libraries in the same process no longer raises `DuplicateTrackError`
- A playlist listed before its folder in the XML is still attached to that folder

## [0.2.1] - 2025-05-16

### Changed

- Update `unidecode` requirement to `~=1.4.0`

## [0.2.0] - 2024-08-30

### Added

- `Library.playlist_folders`: every playlist folder, keyed by Playlist Persistent ID
- `Playlist.folder_id`
- Documentation website on GitHub Pages

### Changed

- `Library.get_tracks`, `get_playlist` and `multi_tag` are private

### Removed

- `Library.n_tracks`, `Library.n_playlists`, `Playlist.n_tracks` and `Track.episode_date`

## [0.1.1] - 2024-08-20

### Changed

- Track and playlist IDs are zero-padded to the number of digits of the track count

### Fixed

- `Track.grouping` is `None` when the `Grouping` tag is not filled

## [0.1.0] - 2024-08-20

### Added

- First release, forked from [libpytunes](https://github.com/liamks/libpytunes) and adapted to MusicBee's library
  export

[Unreleased]: https://github.com/Dyl-M/libpybee/compare/0.2.1...HEAD
[0.2.1]: https://github.com/Dyl-M/libpybee/compare/0.2.0...0.2.1
[0.2.0]: https://github.com/Dyl-M/libpybee/compare/0.1.1...0.2.0
[0.1.1]: https://github.com/Dyl-M/libpybee/compare/0.1.0...0.1.1
[0.1.0]: https://github.com/Dyl-M/libpybee/tree/0.1.0
