Track
=====

.. autoclass:: libpybee.Track
   :members: to_dict
   :special-members: __str__

Attributes
----------

Every attribute but ``id`` defaults to ``None`` (``[]`` for lists, ``False`` for flags, ``0`` for counters).
Flags are ``True`` when the XML tag is present.

.. list-table::
   :header-rows: 1
   :widths: 20 25 55

   * - Attribute
     - Type
     - XML tag (when built by ``Library``)
   * - ``id``
     - ``str``
     - ``Track ID``, zero-padded
   * - ``title``
     - ``str``
     - ``Name``
   * - ``artist``
     - ``str``
     - ``Artist`` (displayed artist)
   * - ``album``
     - ``str``
     - ``Album``
   * - ``album_artist``
     - ``str``
     - ``Album Artist``
   * - ``album_rating``
     - ``int``
     - ``Album Rating`` (0 to 100)
   * - ``artist_list``
     - ``list[str]``
     - ``Artist1``, ``Artist2``, ... or ``Artist``, sorted
   * - ``bitrate``
     - ``int``
     - ``Bit Rate``
   * - ``bpm``
     - ``int``
     - ``BPM``
   * - ``comments``
     - ``str``
     - ``Comments``
   * - ``compilation``
     - ``bool``
     - ``Compilation``
   * - ``composer``
     - ``str``
     - ``Composer``
   * - ``composer_list``
     - ``list[str]``
     - ``Composer1``, ``Composer2``, ... or ``Composer``, sorted
   * - ``date_added``
     - ``datetime``
     - ``Date Added``
   * - ``date_modified``
     - ``datetime``
     - ``Date Modified``
   * - ``disc_count``
     - ``int``
     - ``Disc Count``
   * - ``disc_number``
     - ``int``
     - ``Disc Number``
   * - ``encoder``
     - ``str``
     - ``Encoder``
   * - ``episode_date``
     - ``str``
     - ``Episode Date``
   * - ``file_location``
     - ``str``
     - ``Location`` as a local path (``D:/Music/...``)
   * - ``genre``
     - ``list[str]``
     - ``Genre1``, ``Genre2``, ... or ``Genre``, sorted
   * - ``grouping``
     - ``list[str]``
     - ``Grouping`` split on ``"; "``
   * - ``kind``
     - ``str``
     - ``Kind``
   * - ``last_played``
     - ``datetime``
     - ``Play Date UTC``
   * - ``length``
     - ``int``
     - ``Total Time`` (milliseconds)
   * - ``loved``
     - ``bool``
     - ``Love``
   * - ``movement_count``
     - ``int``
     - ``Movement Count``
   * - ``movement_name``
     - ``str``
     - ``Movement Name``
   * - ``movement_number``
     - ``int``
     - ``Movement Number``
   * - ``play_count``
     - ``int``
     - ``Play Count``
   * - ``persistent_id``
     - ``str``
     - ``Persistent ID``
   * - ``rating``
     - ``int``
     - ``Rating`` (0 to 100)
   * - ``release_date``
     - ``str``
     - ``Original Year``
   * - ``sample_rate``
     - ``int``
     - ``Sample Rate``
   * - ``size``
     - ``int``
     - ``Size`` (bytes)
   * - ``skip_count``
     - ``int``
     - ``Skip Count``
   * - ``skip_date``
     - ``datetime``
     - ``Skip Date``
   * - ``start_time``
     - ``int``
     - ``Start`` (milliseconds)
   * - ``stop_time``
     - ``int``
     - ``End`` (milliseconds)
   * - ``track_count``
     - ``int``
     - ``Track Count``
   * - ``track_number``
     - ``int``
     - ``Track Number``
   * - ``track_type``
     - ``str``
     - ``Track Type``
   * - ``work``
     - ``str``
     - ``Work``
   * - ``year``
     - ``int | str``
     - ``Year`` (free-form string when MusicBee stores a full date)
