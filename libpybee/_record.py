"""Define `_Record`, the base shared by the `Track`, `Playlist` and `PlaylistFolder` dataclasses."""

# Standard library
from collections.abc import Iterator
from dataclasses import dataclass, fields
from typing import Any


# A field-less dataclass, so `fields(self)` is valid for type checkers; eq=False keeps identity equality and hashing
@dataclass(eq=False)
class _Record:
    """Iteration and dictionary conversion for a dataclass, without recursing into nested objects."""

    def __iter__(self) -> Iterator[tuple[str, Any]]:
        """Iterate over the attributes as `(name, value)` pairs."""
        for f in fields(self):
            yield f.name, getattr(self, f.name)

    def to_dict(self) -> dict[str, Any]:
        """Return the attributes as a dictionary (nested `Track`, `Playlist` or `PlaylistFolder` objects kept as is)."""
        return dict(self)
