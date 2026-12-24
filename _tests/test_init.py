"""Tests for the `libpybee` package exports."""

# Standard library
import importlib.metadata

# Local
import libpybee


def test_all_exports_exist():
    assert all(hasattr(libpybee, name) for name in libpybee.__all__)


def test_version_matches_metadata():
    assert libpybee.__version__ == importlib.metadata.version("libpybee")
