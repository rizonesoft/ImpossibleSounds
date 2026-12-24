# How they are made

Everything is calculated. There is no sample, no recording and no sound of anybody else.

## How do I rebuild all of them?

```
python3 -m pip install -r requirements.txt     # numpy and pillow, in the versions that the sounds were made with
python3 source/impossible_sounds.py build/sounds     # makes all files, beside the published ones
python3 source/check.py build/sounds                 # measures every one
```

A rebuild gives the same sound every time. The first 36 files are about 6 KB larger than their rebuilt ones, because they carry a content-credentials tag behind the sound. So never rebuild into `sounds/` without naming the event: what was published stays as it is, byte for byte, and `tests/older.sha256` holds it.

## How do I see that a published sound comes from its generator?

```
python3 source/verify.py --remake                  # all files, in a minute or two
python3 source/verify.py --remake silk/click       # one sound, in seconds
```

This makes the sounds again in a new folder, compares every sample with the published file and takes the folder away. Nothing in `sounds/` changes. GitHub does the same on Linux and on Windows for every change.

## How do I add a sound for a new event?

1. In one change: its name in `events` of [`manifest.json`](../manifest.json), its loudness and length in [the table](quality.md), its use in `uses` of [`events.json`](../events.json), and out of `planned` there.
2. A function of its name in each of the three generators, `device_in()` for `device-in`, and a sentence for each set in [the sets](sets.md). For the page, its name, its use and a sentence for each set in one of the groups of [`site/words.json`](../site/words.json): without them the website is not built.
3. If it is told by its steps, its strokes and notes in `source/check.py`.
4. Then, for example for `device-in`:

```
python3 tools/events.py --write
python3 source/impossible_sounds.py sounds device-in
python3 source/verify.py --write
python3 tools/pictures.py --write
python3 tools/readme.py --write
python3 source/check.py sounds
python3 tools/drift.py
```

The last command says whether everything that is made here is whole: the sounds, the manifest, the pictures, the guides and the numbers in the README. When a step was ended in the middle, begin again with the first command. Each file is the old one or the new one, never half of one. No command takes a file away: `source/verify.py` names what nobody lists.

## What does each file do?

| File | What it does |
| --- | --- |
| [`source/dsp.py`](../source/dsp.py) | Filters, room and loudness that all sets share |
| [`source/impossible_sounds.py`](../source/impossible_sounds.py) | Makes all sets and writes the WAV files |
| [`source/whole.py`](../source/whole.py) | Writes a whole file or none |
| [`source/four.py`](../source/four.py) | Four notes |
| [`source/rise.py`](../source/rise.py) | The endless rise |
| [`source/silk.py`](../source/silk.py) | Silk |
| [`source/read_cloth.py`](../source/read_cloth.py) | Reads the folds of the wallpaper into `silk_score.json` |
| [`source/look.py`](../source/look.py) | Draws a sound, for looking at it |
| [`source/verify.py`](../source/verify.py) | Compares each file with `manifest.json`, or with its generator |
| [`tools/release.py`](../tools/release.py) | The version, the archives of a release and its publication |
| [`site/words.json`](../site/words.json) | What the website says about each sound and set |
| [`source/check.py`](../source/check.py) | A second look at the finished files, written apart from the generator |

## How do I change a sound?

Change the generator, never the WAV file. Rebuild, listen to it on [the page](https://sounds.impossibleos.co/) beside the other two sets, and run the checks. The pictures on the page are drawn from the sounds and are renewed with them: `python3 tools/pictures.py --write`.

## How do I make a release?

A release is a version with an archive of each set, an archive of everything, one each for Linux desktops, Windows and the Mac, and checksums. A sound that is replaced, added or taken away gets one, and so does a new way to install them.

The Linux archive is made by [`tools/linux_theme.py`](../tools/linux_theme.py) from the masters, [`events.json`](../events.json) and [`install/linux.sh`](../install/linux.sh). `python3 tests/linux/prove.py` installs it in containers of Ubuntu and Fedora as [its guide](linux.md) says, and compares what GNOME and KDE play with the files, sample for sample. It needs Docker. After a release GitHub does the same once more with the archive that people take.

The ZIP for Windows is made by [`tools/windows_scheme.py`](../tools/windows_scheme.py) and holds [`install/windows.ps1`](../install/windows.ps1). `python3 -m unittest tests.test_windows` runs that script on Windows or WSL in a registry branch and a folder of its own, so it never changes the sounds of your computer. The proof for real runs on GitHub alone: it follows [the guide](windows.md) as a normal user, chooses each scheme in the sound window of Windows 11 and plays every file.

The ZIP for the Mac is made by [`tools/mac_sounds.py`](../tools/mac_sounds.py): nine alert sounds as AIFF. Its proof runs on GitHub alone too: it follows [the guide](mac.md), plays each file, and chooses one in System Settings.

1. Raise `version` in [`family.json`](../family.json), and write what changed at the top of [`CHANGELOG.md`](../CHANGELOG.md).
2. Look at it: `python3 tools/release.py --check` and `python3 tools/release.py --out build/release`.
3. Commit, then push the commit and its tag together:

```
git tag v1.0.0
git push --atomic origin main v1.0.0
```

GitHub then checks the tag, tests its commit, proves the archives on each system, builds them, puts them into a draft, reads every file back and only then makes the release public. The website and the README name it a few minutes later.

**What do I do when it fails?** Look at [the releases](https://github.com/rizonesoft/ImpossibleSounds/releases) first.

- The version is not there: nothing is public. After a fault of the network, start the failed run again: it takes its own draft away and begins anew. After a fault in the files, repair it, raise the version and tag that.
- The version is there: it became public, and only the last look at it failed. Start the run again: it reads the release back, changes nothing and says whether it is what was built.

Never move a tag, and never change a release that is public. When the last look finds a difference, raise the version and release that.

## Is the tune anybody else's?

It was compared with about 150 well-known openings and jingles written down from memory, and none has the same four notes in the same order. That is not a legal search.
