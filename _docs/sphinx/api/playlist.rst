Playlist
========

.. autoclass:: libpybee.Playlist
   :members: to_dict
   :special-members: __str__

Attributes
----------

.. list-table::
   :header-rows: 1
   :widths: 20 25 55

   * - Attribute
     - Type
     - XML tag (when built by ``Library``)
   * - ``id``
     - ``str``
     - ``Playlist ID``
   * - ``name``
     - ``str | None``
     - ``Name``
   * - ``all_items``
     - ``bool | None``
     - ``All Items``
   * - ``description``
     - ``str | None``
     - ``Description``
   * - ``folder_id``
     - ``str | None``
     - ``Parent Persistent ID`` (key in ``Library.playlist_folders``)
   * - ``persistent_id``
     - ``str | None``
     - ``Playlist Persistent ID``
   * - ``tracks``
     - ``list[Track]``
     - ``Playlist Items``, resolved to the library's ``Track`` objects
