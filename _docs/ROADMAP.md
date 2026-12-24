# Roadmap

## v0.3.0 — template alignment (in progress)

- [x] Packaging on `pyproject.toml` + uv + hatchling, Python 3.11+
- [x] `Track` / `Playlist` dataclasses, private modules, per-library duplicate checks
- [x] File-like input, `composer_list`, `loved`, `start_time` / `stop_time`, `Playlist.description`, nested folders
- [x] pytest suite on both XML fixtures, ruff + mypy strict
- [x] CI: lint & test matrix, CodeQL, semantic release, trusted publishing, branch sync
- [x] Sphinx + Furo documentation

## Next

- [ ] Search a playlist's tracks by track name
- [ ] Search playlists by name
- [ ] Load an external `.m3u` playlist (not attached to MusicBee) into a `Library`
- [ ] Map more MusicBee tags present in real libraries: `Publisher`, `Lyricist`, `Language`, `Volume Adjustment`,
  `Sort Title` / `Sort Artist` / `Sort Album` / `Sort Album Artist`, `Original Artist`, `Original Album`, `Mood`,
  `Conductor`, `Keywords`, `Custom1..N`, `Episode Description`
- [ ] Publish to conda-forge once v0.3.0 is on PyPI (`noarch: python` recipe through `conda-forge/staged-recipes`)

## Not planned

- libpytunes `Disabled` (#71), `Release Date` (#72), smart / genius playlist detection (#59) and `Distinguished Kind`
  (#57): iTunes-only keys, absent from MusicBee's export
