"""Define `_Record`, the base shared by the `Track` and `Playlist` dataclasses."""

# Standard library
from collections.abc import Iterator
from dataclasses import Field, fields
from typing import Any, ClassVar


class _Record:
    """Iteration and dictionary conversion for a dataclass, without recursing into nested objects."""

    # Set by @dataclass on each subclass; declared so type checkers accept `fields(self)`
    __dataclass_fields__: ClassVar[dict[str, Field[Any]]]

    def __iter__(self) -> Iterator[tuple[str, Any]]:
        """Iterate over the attributes as `(name, value)` pairs."""
        for f in fields(self):
            yield f.name, getattr(self, f.name)

    def to_dict(self) -> dict[str, Any]:
        """Return the attributes as a dictionary (nested `Track` objects are kept as they are)."""
        return dict(self)
