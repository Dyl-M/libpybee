libpybee
========

.. image:: ../../_media/project_banner.png
   :alt: libpybee: MusicBee Library Parser in Python
   :width: 100%

**A MusicBee library parser in Python.**

libpybee reads the "iTunes" XML file that `MusicBee <https://getmusicbee.com/>`_ exports next to its library and
turns it into plain Python objects: tracks, playlists and playlist folders. It is based on Liam Kaufman's
`libpytunes <https://github.com/liamks/libpytunes>`_.

Features
--------

- **Tracks** — every track as a typed :class:`~libpybee.Track` dataclass (tags, ratings, play counts, dates, file path)
- **Multi-valued tags** — artists, genres and composers split from MusicBee's ``Artist1``, ``Artist2``, ... tags,
  as tuples in MusicBee's order
- **Playlists & folders** — :class:`~libpybee.Playlist` objects holding the library's own ``Track`` objects, grouped
  by (nested) playlist folders
- **Search** — ranked full-text search of tracks and playlists, ignoring case and accents, with optional typo
  tolerance (powered by `tantivy <https://github.com/quickwit-oss/tantivy-py>`_)
- **Path or stream** — load the MusicBee XML export from a file path or an in-memory binary stream
- **Typed** — full type hints, ``py.typed`` marker

Quick example
-------------

.. code-block:: python

   import libpybee

   library = libpybee.Library("iTunes Music Library.xml")

   for track in library.tracks.values():
       print(track)  # [0001] deadmau5 - Strobe

.. toctree::
   :maxdepth: 2
   :caption: User Guide

   getting-started
   examples

.. toctree::
   :maxdepth: 2
   :caption: API Reference

   api/library
   api/track
   api/playlist
   api/exceptions

.. toctree::
   :maxdepth: 1
   :caption: Project

   changelog

Acknowledgements
----------------

All contributors from the legacy project ``libpytunes`` are listed
`here <https://github.com/liamks/libpytunes/graphs/contributors>`_.
