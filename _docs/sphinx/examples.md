# Examples

## Display all library tracks

```python
import libpybee

library = libpybee.Library("iTunes Music Library.xml")

for track in library.tracks.values():
    print(track)  # [track.id] track.artist - track.title
```

## Get all tracks mentioning an artist

`artist_list` holds every artist MusicBee knows for the track (main artists, guests, remixers), in MusicBee's order,
so a search on it also finds featured appearances and remixes.

```python
import libpybee

library = libpybee.Library("iTunes Music Library.xml")

retro_tracks = [track for track in library.tracks.values() if "RetroVision" in track.artist_list]

for track in retro_tracks:
    print(track.title)
```

## Export the library as JSON

```python
import json

import libpybee

library = libpybee.Library("iTunes Music Library.xml")

export = {
    "tracks": [track.to_dict() for track in library.tracks.values()],
    "playlists": [playlist.to_dict() for playlist in library.playlists.values()],
}

with open("library.json", "w", encoding="utf-8") as json_file:
    # default=str serializes datetime values and the Track objects inside playlists
    json.dump(export, json_file, indent=4, default=str)
```

## Export a playlist as CSV

```python
import csv

import libpybee

library = libpybee.Library("iTunes Music Library.xml")
playlist = next(iter(library.playlists.values()))

with open("playlist.csv", "w", encoding="utf-8", newline="") as csv_file:
    writer = csv.writer(csv_file)
    writer.writerow(["artist", "title"])
    writer.writerows((track.artist, track.title) for track in playlist.tracks)
```

## Display playlists by folder

Folders can be nested: `parent` is the parent folder, `None` at the top level, and `folders` holds the child folders.

```python
import libpybee

library = libpybee.Library("iTunes Music Library.xml")


def show(folder: libpybee.PlaylistFolder, depth: int = 0) -> None:
    print("  " * depth + f"FOLDER: {folder.name}")
    for playlist in folder.playlists:
        print("  " * (depth + 1) + str(playlist))
    for child in folder.folders:
        show(child, depth + 1)


for folder in library.playlist_folders.values():
    if folder.parent is None:
        show(folder)
```
