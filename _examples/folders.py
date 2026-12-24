"""Example: Display playlists by (nested) folder."""

import libpybee

library = libpybee.Library("../_tests/test_lib_02.xml")
folders = library.playlist_folders


def show(folder_id: str, depth: int = 0) -> None:
    """Print a folder, its playlists, then its sub-folders."""
    folder = folders[folder_id]
    print("  " * depth + f"FOLDER: {folder['folder_name']}")
    for playlist in folder["playlists"]:
        print("  " * (depth + 1) + str(playlist))
    for child_id, child in folders.items():
        if child["parent_id"] == folder_id:
            show(child_id, depth + 1)


for folder_id, folder in folders.items():
    if folder["parent_id"] is None:
        show(folder_id)
