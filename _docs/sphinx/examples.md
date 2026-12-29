# Examples

Outputs below come from a sample MusicBee library, shortened where marked `...`.

## Display all library tracks

```python
import libpybee

library = libpybee.Library("iTunes Music Library.xml")

for track in library.tracks.values():
    print(track)  # [track.id] track.artist - track.title
```

```text
[0001] 3LAU - Five Voices / Mashup
[0002] 3LAU (feat. Luciana) - We Came To Bang [Original Mix]
[0003] Adam K (feat. Matthew Steeper) - Come Alive
[0004] Adam Lambert - Ghost Town [Tritonal Remix]
[0005] Aerion - Stellar
...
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

```text
Flash [Original Mix]
Bubbles [Extended Mix]
Elevate [Original Mix]
Here We Go
Over Again [Extended Mix]
...
```

## Search tracks and playlists

`search_tracks()` matches the title, artists, album artist, album, composers and genres, best match first (a title
match ranks highest). Case and accents are ignored, so `beyonce` finds `Beyoncé`. The query follows
[the tantivy query language](https://docs.rs/tantivy/latest/tantivy/query/struct.QueryParser.html): `"phrases"`,
fields (`artist:`, `album_artist:`, `album:`, `composer:`, `genre:`, `title:`), `AND` / `OR` and `-word` to exclude.
Text that isn't valid syntax as typed, such as a title with a colon or brackets (`Re: Stacks`), is searched as a
phrase.

```python
import libpybee

library = libpybee.Library("iTunes Music Library.xml")

# The 10 best matches
print(*library.search_tracks("strobe"), sep="\n")
```

```text
[3640] deadmau5 - Strobe [Dimension Remix]
[2467] deadmau5 - Strobe [Original Mix]
```

```python
# Every match
print(*library.search_tracks("artist:deadmau5 -remix", limit=None), sep="\n")
```

```text
[1599] deadmau5 - Some Chords [Original Mix]
[1726] deadmau5 - maths [Original Mix]
[2467] deadmau5 - Strobe [Original Mix]
[2748] deadmau5 & Wolfgang Gartner - Channel 43 [Extended Mix]
[2520] deadmau5 (feat. Rob Swire) - Monophobia [Extended Mix]
[2150] deadmau5 (feat. Rob Swire) - Ghosts 'n' Stuff [Original Mix]
```

```python
# One typo away per word: finds the deadmau5 tracks
library.search_tracks("deadmau", fuzzy=True)
# Playlists by name, then description
print(*library.search_playlists("stream"), sep="\n")
```

```text
[5462] 🚫 Stream Banned: 284 track(s).
[5460] 🎮 Stream List (Live): 250 track(s).
[5461] 🎮 Stream List (Unlimited): 250 track(s).
```

```python
# Tracks within one playlist
print(*library.playlists["5448"].search("house", limit=5), sep="\n")
```

```text
[2739] SWACQ - Holy House [Extended Mix]
[2423] RetroVision - House Beat [Extended Mix]
[1887] Dr Phunk - Safe House [Extended Mix]
[3579] stromae - House'llelujah
[2292] The Knocks & Captain Cuts - House Party [Zookëper Brown Note Remix]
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

`library.json`:

```text
{
    "tracks": [
        {
            "id": "0001",
            "title": "Five Voices / Mashup",
            "artist": "3LAU",
            "album": "Five Voices / Mashup [Single]",
            "album_artist": "3LAU",
            "album_rating": null,
            "artist_list": [
                "3LAU"
            ],
            ...
            "date_added": "2023-03-10 22:30:36",
            ...
        },
        ...
    ],
    "playlists": [
        ...
        {
            "id": "5471",
            "name": "[CHECK] Labels",
            "description": null,
            "folder_id": "FD98C80600000000",
            "folder": "PlaylistFolder(id='5468', name='🛠️ CHECKS', parent_id=None, persistent_id='FD98C80600000000')",
            "persistent_id": "FD98C806AF9F546F",
            "tracks": [
                "[1013] Virtual Riot - Turn Up",
                "[3550] Muse - Supremacy",
                ...
            ]
        },
        ...
    ]
}
```

## Export a playlist as CSV

```python
import csv

import libpybee

library = libpybee.Library("iTunes Music Library.xml")
playlist = library.search_playlists("stream list live", limit=1)[0]

with open("playlist.csv", "w", encoding="utf-8", newline="") as csv_file:
    writer = csv.writer(csv_file)
    writer.writerow(["artist", "title"])
    writer.writerows((track.artist, track.title) for track in playlist.tracks)
```

`playlist.csv`:

```text
artist,title
Aaron Hibell,ascension
ABIS,Pull Me Under
"Above & Beyond, Zoe Johnston",Carry Me Home [Koven Remix]
Ace Aura,Abyss
...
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

```text
FOLDER: 🎉 2026 YEAR MIXES
  [5446] ✅ 2026 Selection: 108 track(s).
  FOLDER: 🗜️Pre-selections
    [5443] 🌐 From Global Playlist: 106 track(s).
    [5444] 🛠️ Not in Global Playlist: 3 track(s).
    [5445] 🚫 Exclusions: 1 track(s).
FOLDER: 🎧 DJ PLAYLISTS
  [5448] 🎧 GLOBAL PLAYLIST: 4415 track(s).
  [5449] 🎧 HOT RELEASES: 7 track(s).
  [5450] 🎧 HOT TRACK: 7 track(s).
FOLDER: 📦 BLACK BOX Project
  FOLDER: BLACK BOX Filters
    [5453] '21 and older Selection: 3064 track(s).
    [5454] '22 Selection: 150 track(s).
    ...
FOLDER: 📹 STREAM
  [5460] 🎮 Stream List (Live): 250 track(s).
  [5461] 🎮 Stream List (Unlimited): 250 track(s).
  [5462] 🚫 Stream Banned: 284 track(s).
...
```
