# Getting Started

## MusicBee settings

libpybee reads the XML file MusicBee writes for iTunes compatibility. Enable it in `Edit` > `Edit Preferences` >
`Library`:

![MusicBee preferences: export the library as an iTunes XML file](../../_media/MB_Preferences_Screenshot.jpg)

- The file is written next to your library's `.mbl` file.
- Tag names in this file follow MusicBee's display language: set it to English (`Edit` > `Edit Preferences` >
  `General`, "English (US)" recommended). Other languages are not supported.
- libpybee only reads the file, but back it up before experimenting anyway.

## Installation

Requires Python 3.11 or newer.

With uv (recommended):

```bash
uv add libpybee
```

With pip:

```bash
pip install libpybee
```

## First steps

```python
import libpybee

library = libpybee.Library("iTunes Music Library.xml")
print(library)
```

```text
- MusicBee Library Information -
* MusicBee Version: 3.6.9202.37404
* Library ID: 42295079D79ABAC2
* Library file: iTunes Music Library.xml
* Music folder: E:/Musique/MusicBee/
* Major Version: 1
* Minor Version: 1
* Number of tracks: 5210
* Number of playlists: 34
* Number of playlist folders: 9
```

`Library` parses everything on construction:

- `library.tracks` — `{track_id: Track}`. Keys are the XML `Track ID` zero-padded to the number of digits of the
  track count (`"0001"` in a library of 4211 tracks).
- `library.playlists` — `{playlist_id: Playlist}`. A playlist's `tracks` are the same objects as in `library.tracks`.
- `library.playlist_folders` — `{persistent_id: PlaylistFolder}`, nested folders included. A folder links to its
  `parent` (`None` at the top level), its child `folders` and its `playlists`; a playlist links back to its `folder`.

`Library` also reads the same MusicBee XML export from a binary file-like object, for a file kept in an archive or
downloaded in memory (iTunes binary plists are not supported):

```python
import io
import zipfile

import libpybee

with zipfile.ZipFile("backup.zip") as archive:
    library = libpybee.Library(io.BytesIO(archive.read("iTunes Music Library.xml")))
```

## Value types

Values keep the type MusicBee writes in the XML. Most are plain `int`, `str`, `bool` or `datetime`, but:

- `year` is an `int` (`2015`) or, when MusicBee stores a full date, a free-form string (`"21/05/2013"`,
  `"2022.12.31"`). libpybee does not guess the format.
- `original_year` (XML `Original Year`, a release date despite its name) is a tuple of strings, one per date, each
  as written (`("2013-05-21",)`, `("2013", "2014-02-10")`). `episode_date` is a string.
- `rating` and `album_rating` are integers from 0 to 100 (MusicBee stores half-stars as steps of 10).
