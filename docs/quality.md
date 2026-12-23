# What a sound has to pass

`python3 source/check.py sounds` measures the finished files. It was written apart from the code that makes them, so one mistake cannot hide in both.

| What | Has to be |
| --- | --- |
| Loudest 400 ms of the startup | -19 LUFS |
| Loudest 400 ms of shutdown, notification and error | -21 LUFS |
| Loudest 400 ms of the Recycle Bin | -24 LUFS |
| Loudest 400 ms of the click | -36 LUFS |
| Peak | At least 9 dB under full scale |
| First and last sample | Zero, so nothing pops |
| Steady offset | Less than a ten-thousandth of the peak |
| Header | A plain 44-byte WAV header with the true size |

The two qualities of a sound have the same length and the same pitch.

## Who decides whether a sound is good?

A person who listens. The measurements only keep out faults that an ear can miss once and never again. Four notes became the default after listening to the three sets side by side.

## What does a new set need?

1. An idea in one sentence that all six sounds share.
2. All six events, each at the loudness of the table.
3. A generator in `source/`, with no sample of anybody else.
4. Its entry in [`manifest.json`](../manifest.json) and its table in [the sets](sets.md).
5. A comparison with the other sets on the page, by ear, on small speakers and on headphones.
