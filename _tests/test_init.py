"""Tests for the `libpybee` package exports."""

# Standard library
import importlib.metadata

# Local
import libpybee


def test_all_exports_exist() -> None:
    """Verify every name in __all__ is exported."""
    assert all(hasattr(libpybee, name) for name in libpybee.__all__)


def test_version_matches_metadata() -> None:
    """Verify __version__ matches the installed package metadata."""
    assert libpybee.__version__ == importlib.metadata.version("libpybee")
