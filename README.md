<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="identity/banner-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="identity/banner-light.png">
  <img alt="Impossible Sounds: three sets of system sounds, made to be heard a thousand times. Below it the pictures of six of the sounds." src="identity/banner-light.png" width="100%">
</picture>

# Impossible Sounds

**The system sounds of Impossible OS.**<br>Three complete sets, each calculated from nothing.

<!-- made:badges -->
[![Tests](https://github.com/rizonesoft/ImpossibleSounds/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/rizonesoft/ImpossibleSounds/actions/workflows/tests.yml)
[![Site](https://github.com/rizonesoft/ImpossibleSounds/actions/workflows/pages.yml/badge.svg?branch=main)](https://github.com/rizonesoft/ImpossibleSounds/actions/workflows/pages.yml)
[![Drift](https://github.com/rizonesoft/ImpossibleSounds/actions/workflows/drift.yml/badge.svg?branch=main)](https://github.com/rizonesoft/ImpossibleSounds/actions/workflows/drift.yml)
[![Sets: 3](https://img.shields.io/badge/Sets-3-0078D4)](https://sounds.impossibleos.co/)
[![Sounds: 57](https://img.shields.io/badge/Sounds-57-0078D4)](https://sounds.impossibleos.co/)
[![Masters: 48 kHz 24-bit](https://img.shields.io/badge/Masters-48%20kHz%2024--bit-0078D4)](docs/quality.md)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-blue)](LICENSE)
<!-- /made:badges -->

<!-- made:family -->
[Impossible OS](https://impossibleos.co/) · [Impossible SDK](https://sdk.impossibleos.co/) · [Impossible Brand](https://brand.impossibleos.co/) · [Impossible Icons](https://icons.impossibleos.co/) · [Impossible Cursors](https://cursors.impossibleos.co/) · [Impossible Wallpapers](https://wallpapers.impossibleos.co/) · [Impossible Fonts](https://fonts.impossibleos.co/) · [Impossible Iodine](https://iodine.impossibleos.co/) · [Calculator](https://calculator.impossibleos.co/) · [Minesweeper](https://minesweeper.impossibleos.co/) · [Sudoku](https://sudoku.impossibleos.co/) · [Screensavers](https://screensavers.impossibleos.co/)
<!-- /made:family -->

</div>

## Where can I hear them?

**[sounds.impossibleos.co](https://sounds.impossibleos.co/)** plays every sound. Hear a set in a row, or compare one event across the three sets, in full quality or in the format the OS uses.

<a href="https://sounds.impossibleos.co/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/site-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/images/site-light.png">
  <img alt="The website: the three sets side by side, each with a picture of its startup sound and a list of its other five sounds." src="docs/images/site-light.png" width="100%">
</picture></a>

<!-- made:counts -->
**3 sets, 57 sounds, 114 files.** Each sound comes as a master (48 kHz, 24-bit, stereo) and in the OS format (22,050 Hz, 16-bit, mono). The default set is Four notes.
<!-- /made:counts -->

<!-- made:release -->
**Newest release:** [1.3.1](https://github.com/rizonesoft/ImpossibleSounds/releases/tag/v1.3.1) of 2026-12-25, with an archive of each set and checksums. [What changed](CHANGELOG.md)
<!-- /made:release -->

## Which sets are there?

| Set | Made of | Idea |
| --- | --- | --- |
| **Four notes** (default) | Felt piano, wood, humming | The tune says im-POS-si-ble: B flat, E flat, F, D |
| **The endless rise** | Glass | One impossible staircase that climbs and lands where it began |
| **Silk** | Cloth and silk strings | The Silk wallpaper read from left to right like sheet music |

Each set has the same sounds: startup, shutdown, notification, error, Recycle Bin, click, and a device that is connected, removed or not working. [What each one says](docs/sets.md).

## How do I use a sound?

1. Download a set on [the website](https://sounds.impossibleos.co/#take), or take the files from [`sounds/`](sounds/).
2. Read [`manifest.json`](manifest.json) when a program has to find them: it names the default set, every file, its length, its format and its SHA-256.
3. Name Impossible Sounds as the source where you list your credits.

[How to use the sounds](docs/use.md) has the steps for a website, for a C program and for Impossible OS. [Impossible Sounds on Windows](docs/windows.md) makes them the sounds of Windows 11, [Impossible Sounds on Linux](docs/linux.md) puts them into GNOME and KDE, and [Impossible Sounds on the Mac](docs/mac.md) has alert sounds for macOS.

## What makes them different?

- **Made from nothing.** Every sound is calculated by the Python in [`source/`](source/). There are no samples, no recordings and no third-party sounds, and [a rebuild gives the same sounds](docs/making.md).
- **Equally loud.** The master of an event has the same loudness in every set, so changing the set never surprises you.
- **Measured.** Clean starts and ends, no clipping, and the notes of the tunes at the right pitch: [every file has to pass](docs/quality.md).

## What is in this repository?

| Path | What it holds |
| --- | --- |
| [`sounds/<set>/masters/`](sounds/) | 48 kHz, 24-bit, stereo WAV |
| [`sounds/<set>/os-format/`](sounds/) | 22,050 Hz, 16-bit, mono WAV with a plain 44-byte header |
| [`manifest.json`](manifest.json) | The default set and every file with its digest |
| [`source/`](source/) | The Python that makes every sound, and the checks |
| [`site/`](site/) | The page of the website |
| [`identity/`](identity/) | Icon and banners, from [Impossible Brand](https://github.com/rizonesoft/ImpossibleBrand) |

What each project of the family takes from another, and whether it is up to date, stands on [the page of the family](https://sdk.impossibleos.co/docs/family.html).

## Licence

The sounds are under [CC BY 4.0](LICENSE): use them in any project, also a commercial one, and name Impossible Sounds. The code in `source/`, `site/`, `tools/` and `tests/` is under [MIT](LICENSE-CODE). What came from elsewhere stands in [CREDITS.md](CREDITS.md).
