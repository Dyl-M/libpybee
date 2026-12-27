"""Define `_SearchIndex`, the full-text index behind the search methods of `Library` and `Playlist`."""

# Standard library
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any, Generic, TypeVar

# Third-party
import tantivy

# Local
from libpybee._track import Track

# === Constants ===

_T = TypeVar("_T")
_TOKENIZER = "folded"
# Fuzzy terms: no prefix match (it made "lev" match "love"), one edit, a swap of two letters counting as one
_FUZZY: tuple[bool, int, bool] = (False, 1, True)
# Lowercased, then accents folded to ASCII, so "beyonce" matches "Beyoncé"
_ANALYZER = (
    tantivy.TextAnalyzerBuilder(tantivy.Tokenizer.simple())
    .filter(tantivy.Filter.lowercase())
    .filter(tantivy.Filter.ascii_fold())
    .build()
)
# Query field names of a track, with the values each one indexes
_TRACK_FIELDS: dict[str, Callable[[Track], Iterable[str | None]]] = {
    "title": lambda t: (t.title,),
    "artist": lambda t: t.artist_list,
    "album_artist": lambda t: (t.album_artist,),
    "album": lambda t: (t.album,),
    "composer": lambda t: t.composer_list,
    "genre": lambda t: t.genre,
}


# === Index ===


class _SearchIndex(Generic[_T]):
    """An in-memory tantivy index over a list of objects, searched with the tantivy query language.

    Args:
        items: Objects to index; search returns them.
        fields: Query field names, each with a function giving the values it indexes for an object (`None` skipped).
        boosts: Score multiplier per field name.
    """

    def __init__(
        self, items: Sequence[_T], fields: Mapping[str, Callable[[_T], Iterable[str | None]]], boosts: dict[str, float]
    ) -> None:
        """Index every object, keeping its position to map hits back to it."""
        self._items = list(items)
        self._fields = list(fields)
        self._boosts = boosts
        builder = tantivy.SchemaBuilder()
        builder.add_integer_field("pos", stored=True)
        for name in fields:
            builder.add_text_field(name, tokenizer_name=_TOKENIZER)
        self._index = tantivy.Index(builder.build())
        self._index.register_tokenizer(_TOKENIZER, _ANALYZER)

        writer = self._index.writer()
        for pos, item in enumerate(self._items):
            doc = tantivy.Document(pos=pos)
            for name, values in fields.items():
                for value in values(item):
                    if value:
                        doc.add_text(name, value)
            writer.add_document(doc)
        writer.commit()
        writer.wait_merging_threads()
        self._index.reload()

    def search(self, query: str, fuzzy: bool, limit: int | None) -> list[_T]:
        """Return the objects matching `query`, best match first (see `Library.search_tracks` for the arguments)."""
        if limit is not None and limit < 1:
            # tantivy panics on 0 (a BaseException) and overflows on a negative limit
            raise ValueError(f"limit must be at least 1, or None for every match, not {limit}.")
        if not self._items:
            return []
        fuzzy_fields = dict.fromkeys(self._fields if fuzzy else (), _FUZZY)
        try:
            parsed = self._index.parse_query(query, self._fields, field_boosts=self._boosts, fuzzy_fields=fuzzy_fields)
        except ValueError:
            # Text such as a title ("Re: Stacks", "Levels [Remix]") isn't valid syntax as typed: search it as a phrase
            phrase = '"' + query.replace('"', " ") + '"'
            parsed = self._index.parse_query(phrase, self._fields, field_boosts=self._boosts, fuzzy_fields=fuzzy_fields)
        searcher = self._index.searcher()
        hits = searcher.search(parsed, len(self._items) if limit is None else limit).hits
        return [self._items[searcher.doc(address)["pos"][0]] for _, address in hits]


def _without_indexes(state: dict[str, Any]) -> dict[str, Any]:
    """Copy an object's attributes without its cached search indexes, which can't be pickled (rebuilt on search)."""
    return {name: value for name, value in state.items() if not isinstance(value, _SearchIndex)}


def _index_tracks(tracks: Sequence[Track]) -> _SearchIndex[Track]:
    """Index tracks on their title (boosted), artists, album artist, album, composers and genres."""
    return _SearchIndex(tracks, _TRACK_FIELDS, {"title": 3.0})
