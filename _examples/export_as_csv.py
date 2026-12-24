"""Example: Export the tracks of a playlist as a CSV file."""

import csv

import libpybee

library = libpybee.Library("../_tests/test_lib_01.xml")
playlist = list(library.playlists.values())[1]

with open("playlist.csv", "w", encoding="utf-8", newline="") as csv_file:
    writer = csv.writer(csv_file)
    writer.writerow(["artist", "title"])
    writer.writerows((track.artist, track.title) for track in playlist.tracks)
