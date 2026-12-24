# How they are made

Everything is calculated. There is no sample, no recording and no sound of anybody else.

## How do I rebuild all of them?

```
python3 -m pip install numpy pillow
python3 source/impossible_sounds.py sounds     # makes all 36 files
python3 source/verify.py --write               # renews manifest.json
python3 source/check.py sounds                 # measures every one
```

A rebuild gives the same sound every time. The rebuilt files are about 6 KB smaller, because the content-credentials tag of the published files is not added, so their digests change while the sound does not.

## What does each file do?

| File | What it does |
| --- | --- |
| [`source/dsp.py`](../source/dsp.py) | Filters, room and loudness that all sets share |
| [`source/impossible_sounds.py`](../source/impossible_sounds.py) | Makes all sets and writes the WAV files |
| [`source/whole.py`](../source/whole.py) | Writes a whole file or none |
| [`source/four.py`](../source/four.py) | Four notes |
| [`source/rise.py`](../source/rise.py) | The endless rise |
| [`source/silk.py`](../source/silk.py) | Silk |
| [`source/read_cloth.py`](../source/read_cloth.py) | Reads the folds of the wallpaper into [`source/silk_score.json`](../source/silk_score.json) |
| [`source/look.py`](../source/look.py) | Draws a sound, for looking at it |
| [`source/verify.py`](../source/verify.py) | Every file is the one `manifest.json` names, in its place, and `manifest.json` has the events of [the guide](use.md) |
| [`source/check.py`](../source/check.py) | A second look at the finished files, written apart from the generator |

## How do I change a sound?

Change the generator, never the WAV file. Rebuild, listen to it on [the page](https://sounds.impossibleos.co/) beside the other two sets, and run the checks. The pictures on the page are drawn from the sounds and are renewed with them: `python3 tools/pictures.py --write`.

## Is the tune anybody else's?

It was compared with about 150 well-known openings and jingles written down from memory, and none has the same four notes in the same order. That is not a legal search.
