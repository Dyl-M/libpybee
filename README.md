![](https://raw.githubusercontent.com/Dyl-M/libpybee/main/_media/project_banner.png)

[![PyPI](https://img.shields.io/pypi/v/libpybee?logo=pypi&logoColor=white)](https://pypi.org/project/libpybee/)
![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue?logo=python&logoColor=white)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
![License](https://img.shields.io/github/license/Dyl-M/libpybee)

![Status](https://img.shields.io/badge/status-beta-green?style=flat-square)
[![Lint & Test](https://img.shields.io/github/actions/workflow/status/Dyl-M/libpybee/lint-and-test.yml?label=Lint%20%26%20Test&style=flat-square&logo=github-actions&logoColor=white)](https://github.com/Dyl-M/libpybee/actions/workflows/lint-and-test.yml)
[![DeepSource](https://app.deepsource.com/gh/Dyl-M/libpybee.svg/?label=active+issues&show_trend=true&token=QCUsSXrxx0Gn8hbQxa9G0KcW)](https://app.deepsource.com/gh/Dyl-M/libpybee/)
[![DeepSource](https://app.deepsource.com/gh/Dyl-M/libpybee.svg/?label=code+coverage&show_trend=true&token=QCUsSXrxx0Gn8hbQxa9G0KcW)](https://app.deepsource.com/gh/Dyl-M/libpybee/)

A MusicBee Library Parser, by Dylan "[Dyl-M](https://github.com/Dyl-M)" Monfret, based on [Liam "liamks" Kaufman's](http://liamkaufman.com/) [`libpytunes`](https://github.com/liamks/libpytunes).

## MusicBee settings requirements and Disclaimers

* To use this package, you need to enable MusicBee to export the library in XML format for iTunes (`Edit` > `Edit Preferences` > `Library`), as shown in the image below.

![](https://raw.githubusercontent.com/Dyl-M/libpybee/main/_media/MB_Preferences_Screenshot.jpg)

* The file should end up in the same place as your library's `.mbl` file.
* The language in which this file is exported depends on the language set in MusicBee. For the time being, this package will only support library XML files written in English, so you'll need to set MusicBee's language to English (`Edit` > `Edit Preferences` > `General`). "English (US)" is recommended.
* Before using `libpybee`, it is also recommended to back up / to copy this XML file associated to your MusicBee Library elsewhere. I cannot guarantee at this time that no damage will occur to your file while using the package.
* Requires Python 3.11 or newer.

## Installation

```shell
uv add libpybee     # with uv
pip install libpybee  # with pip
```

## Usage

```python
import libpybee

library = libpybee.Library("iTunes Music Library.xml")

# `tracks` maps each track ID to a `Track` object
for track in library.tracks.values():
    print(track)  # [track.id] track.artist - track.title

# Ranked full-text search, ignoring case and accents
for track in library.search_tracks("beyonce"):
    print(track.title)
```

More samples in the [documentation](https://dyl-m.github.io/libpybee/examples.html).

Full documentation ➡️ [dyl-m.github.io/libpybee](https://dyl-m.github.io/libpybee/).

## Contributing

See [CONTRIBUTING.md](https://github.com/Dyl-M/libpybee/blob/main/CONTRIBUTING.md). Security issues: see [SECURITY.md](https://github.com/Dyl-M/libpybee/blob/main/SECURITY.md).

## Acknowledgements

All contributors from the legacy project `libpytunes` are listed [here](https://github.com/liamks/libpytunes/graphs/contributors).