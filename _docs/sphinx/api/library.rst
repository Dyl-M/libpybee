Library
=======

.. autoclass:: libpybee.Library
   :members:
   :special-members: __str__

Attributes
----------

.. list-table::
   :header-rows: 1
   :widths: 20 25 55

   * - Attribute
     - Type
     - Value
   * - ``lib_path``
     - ``str | PathLike | None``
     - The ``lib_path`` argument, ``None`` when built from a file-like object
   * - ``app_version``
     - ``str``
     - XML tag ``Application Version`` (MusicBee version)
   * - ``lib_id``
     - ``str``
     - XML tag ``Library Persistent ID``
   * - ``major_version`` / ``minor_version``
     - ``int``
     - XML tags ``Major Version`` / ``Minor Version``
   * - ``music_folder``
     - ``str``
     - XML tag ``Music Folder`` as a local path (``D:/Music/MusicBee/``)
   * - ``tracks``
     - ``dict[str, Track]``
     - Every track, keyed by zero-padded ``Track ID``
   * - ``playlists``
     - ``dict[str, Playlist]``
     - Every playlist (folders excluded), keyed by ``Playlist ID``
   * - ``playlist_folders``
     - ``dict[str, dict]``
     - Every folder, keyed by ``Playlist Persistent ID``: ``folder_name``, ``folder_alternate_id`` (``Playlist ID``),
       ``parent_id`` (parent folder's persistent ID or ``None``) and ``playlists`` (list of ``Playlist``)
