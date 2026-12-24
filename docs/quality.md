# What a sound has to pass

`python3 source/check.py sounds` measures the finished files. It was written apart from the code that makes them, so one mistake cannot hide in both.

| Sound | Loudest 400 ms | Longest |
| --- | --- | --- |
| `startup` | -19 LUFS | 7.2 s |
| `shutdown` | -21 LUFS | 5.4 s |
| `notify` | -21 LUFS | 1.9 s |
| `error` | -21 LUFS | 1.25 s |
| `recycle` | -24 LUFS | 1.7 s |
| `click` | -36 LUFS | 0.16 s |
| `device-in` | -23 LUFS | 1.3 s |
| `device-out` | -24 LUFS | 1.1 s |
| `device-failed` | -22 LUFS | 1.25 s |
| `battery-low` | -22 LUFS | 1.9 s |
| `battery-critical` | -20 LUFS | 1.7 s |
| `charging` | -23 LUFS | 1.8 s |
| `message` | -22 LUFS | 1.6 s |
| `reminder` | -22 LUFS | 2.4 s |
| `alarm` | -21 LUFS | 3.6 s |
| `question` | -22 LUFS | 1.8 s |
| `permission` | -21 LUFS | 1.9 s |
| `screenshot` | -28 LUFS | 0.4 s |
| `volume` | -25 LUFS | 0.35 s |

The check reads this table, and a master may be half a LUFS away from it. The rest is the same for every sound:

| What | Has to be |
| --- | --- |
| Peak | At least 9 dB under full scale |
| First and last sample | Zero, so nothing pops |
| A pop | None in the last quarter; it is told from a late stroke because it stands alone |
| The alarm | Exactly 172,800 or 79,380 frames: it goes round, and its length is part of its rhythm |
| Steady offset | Less than a ten-thousandth of the peak |
| Header | A plain 44-byte WAV header with the true size; only whole chunks may follow the sound |
| Strokes | As many as written down, each within 20 ms, for a sound that is told by its steps |
| Notes | Within a tenth of a semitone, in both qualities, where a tune or a step is written down |

The OS format is its master with left and right added up to one channel: the same length to a tenth of a millisecond, and the same loudness as that sum to a tenth of a dB. What left and right do not share is lost in the sum, so on two speakers the OS format may be up to 2 dB quieter than its master.

## Who decides whether a sound is good?

A person who listens. The measurements only keep out faults that an ear can miss once and never again. Four notes became the default after listening to the three sets side by side.

## What does a new set need?

1. An idea in one sentence that all its sounds share.
2. Every event of `manifest.json`, each at the loudness of the table.
3. A generator in `source/`, with no sample of anybody else, named in `SETS` of `source/impossible_sounds.py`.
4. Its entry in [`manifest.json`](../manifest.json), its table in [the sets](sets.md), and its name, idea and sentences in `SETS` and `EV` of `site/sounds.js`, its colours beside those of the other sets in `site/sounds.css`, and the words that count the sets in `site/index.html`. The tests say what is missing.
5. A comparison with the other sets on the page, by ear, on small speakers and on headphones.
