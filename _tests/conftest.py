"""Shared fixtures: the two MusicBee XML libraries, parsed once per session."""

# Standard library
from pathlib import Path

# Third-party
import pytest

# Local
from libpybee import Library

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def lib_01() -> Library:
    """Library with 4211 tracks, 20 playlists and no folder."""
    return Library(FIXTURES / "test_lib_01.xml")


@pytest.fixture(scope="session")
def lib_02() -> Library:
    """Library with 12073 tracks, 54 playlists and 18 folders (12 nested)."""
    return Library(FIXTURES / "test_lib_02.xml")
