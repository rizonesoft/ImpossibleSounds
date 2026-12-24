"""Second, independent look at the finished files, written apart from the generator: headers, ends, pops, clipping, loudness, length and pitch.

    python3 source/check.py sounds     (any folder with the sets of manifest.json; needs numpy, and Pillow through look.py)

The loudness and the longest length of each sound are read from the table in docs/quality.md. Ends with 1 when a sound misses."""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from look import read
from verify import ends_true

HERE = Path(__file__).resolve().parents[1]
FORMS = {"masters": (2, 48000, 24), "os-format": (1, 22050, 16)}
NAMES = "C C# D Eb E F F# G Ab A Bb B".split()
# When each note of a tune starts, and which one it has to be. low, high: where to look for it, in Hz.
TUNES = [("four-notes", "startup", .24, 450, 760, ((.02, 70), (.36, 75), (1.06, 77), (1.42, 74))),
         ("four-notes", "shutdown", .24, 450, 760, ((.02, 74), (.52, 77), (.84, 75), (1.42, 70))),
         ("four-notes", "notify", .10, 450, 760, ((0, 75), (.185, 77), (.295, 74))),
         ("endless-rise", "error", .15, 250, 470, ((.035, 62), (.235, 68))),     # half an octave apart
         ("silk", "notify", .16, 430, 470, ((0, 69),)), ("silk", "notify", .16, 500, 560, ((0, 72),)),
         ("silk", "notify", .16, 660, 730, ((.16, 77),)), ("silk", "notify", .16, 750, 830, ((.16, 79),))]
db = lambda ratio: 20 * np.log10(ratio + 1e-9)


def table():
    """{event: (LUFS, longest in seconds)} as docs/quality.md says it."""
    rows = re.findall(r"^\| `([a-z-]+)` \| (-?[\d.]+) LUFS \| ([\d.]+) s \|$", (HERE / "docs/quality.md").read_text(encoding="utf-8"), re.M)
    return {event: (float(loud), float(longest)) for event, loud, longest in rows}


def header(path, channels, rate, bits):
    b = path.read_bytes()
    r = struct.unpack("<4sI4s4sIHHIIHH4sI", b[:44])
    frame = channels * bits // 8
    return r[:4] == (b"RIFF", len(b) - 8, b"WAVE", b"fmt ") and r[4:12] == (16, 1, channels, rate, rate * frame, frame, bits, b"data") and r[12] % frame == 0 and ends_true(b, 44 + r[12] + (r[12] & 1))


def loudness(x):
    """Loudest 400 ms after ITU-R BS.1770, from the two filters as the standard prints them for 48 kHz."""
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(1 << int(np.ceil(np.log2(x.shape[1] + 96000)))))
    shelf = (1.53512485958697 - 2.69169619540638 * z + 1.19839281085285 * z ** 2) / (1 - 1.69065929318241 * z + .73248077421585 * z ** 2)
    high = (1 - z) ** 2 / (1 - 1.99004745483398 * z + .99007225036621 * z ** 2)
    n = 2 * (len(z) - 1)
    heard = np.fft.irfft(np.fft.rfft(x, n) * shelf * high, n)[:, :x.shape[1] + 19200]
    power = np.concatenate([np.zeros(19200), np.cumsum((heard ** 2).sum(0))])
    return -.691 + 10 * np.log10(max(power[19200:] - power[:-19200]) / 19200 + 1e-15)


def top_bursts(x, rate):
    """Sudden energy at the very top of the band, 2 ms at a time: a pop has it, a note has not."""
    padded = np.pad(x, ((0, 0), (rate // 4, rate // 4)))
    f = np.fft.rfftfreq(padded.shape[1], 1 / rate)
    top = np.fft.irfft(np.fft.rfft(padded) / (1 + np.exp(-(f - (16000 if rate == 48000 else 9000)) / 150)), padded.shape[1])
    top, w = np.abs(top[:, rate // 4:-(rate // 4)]).max(0), rate // 500
    return np.array([top[i:i + w].max() for i in range(0, x.shape[1], w)])


def apart_from(master, small):
    """How much of the small file is not its master with left and right added up, in dB: both are looked at below 9 kHz, tone by tone."""
    seconds = int(np.ceil(max(master.shape[1] / 48000, small.shape[1] / 22050)))
    a, b = np.fft.rfft(master.mean(0), 48000 * seconds)[:9000 * seconds] / 48000, np.fft.rfft(small[0], 22050 * seconds)[:9000 * seconds] / 22050
    return 10 * np.log10((np.abs(a - b) ** 2).sum() / (np.abs(a) ** 2).sum() + 1e-15)


def note(x, rate, at, low, high, win):
    """The strongest note between low and high: its number, with cents as the fraction."""
    piece = x.mean(0)[int((at + .015) * rate):][:int(win * rate)]
    seen, f = np.abs(np.fft.rfft(piece * np.hanning(len(piece)), 1 << 17)), np.fft.rfftfreq(1 << 17, 1 / rate)
    there = (f > low) & (f < high)
    return 69 + 12 * np.log2(f[there][np.argmax(seen[there])] / 440)


def sound(folder, event, lufs, longest):
    """The numbers of one sound in both qualities, and what is wrong with it."""
    bad, heard = [], {}
    for kind, form in FORMS.items():
        path = folder / kind / f"{event}.wav"
        say = lambda what: bad.append(f"{folder.name}/{kind}/{event}.wav: {what}")
        if not path.is_file():
            say("missing")
            continue
        if path.stat().st_size < 1000 or not header(path, *form):
            say("not a plain header with the true size")
            continue
        x, rate = read(str(path))
        heard[kind], peak = x, np.abs(x).max()
        if not peak:
            say("silent")
            continue
        if db(peak) > -9:
            say(f"peak {db(peak):.1f} dB, may be -9")
        if np.abs(x[:, [0, -1]]).max():
            say("does not begin and end at zero")
        if np.abs(x.mean(1)).max() / peak > 1e-4:
            say("has a steady offset")
        tail = top_bursts(x, rate)
        if db(tail[int(len(tail) * .75):].max() / peak) > -70:
            say("a pop near its end")
        if x.shape[1] / rate > longest + .001:
            say(f"{x.shape[1] / rate:.2f} s long, may be {longest}")
    if len(heard) < 2 or bad:
        return bad, None
    master, small = heard["masters"], heard["os-format"]
    loud, level = loudness(master), 10 * np.log10((small ** 2).mean() / (master.mean(0) ** 2).mean())
    apart = abs(small.shape[1] / 22050 - master.shape[1] / 48000) * 1000
    if abs(loud - lufs) > .5:
        bad.append(f"{folder.name}/masters/{event}.wav: {loud:.1f} LUFS, has to be {lufs:.0f}")
    if apart > .1 or abs(level) > .1:
        bad.append(f"{folder.name}/os-format/{event}.wav: {apart:.2f} ms and {level:.2f} dB away from its master")
    lost = loud - loudness(np.stack([master.mean(0)] * 2))
    if lost > 2:
        bad.append(f"{folder.name}/masters/{event}.wav: loses {lost:.1f} dB when left and right are added up, may be 2")
    other = apart_from(master, small)
    if other > -30:
        bad.append(f"{folder.name}/os-format/{event}.wav: not the sound of its master ({other:.0f} dB of it is something else)")
    return bad, (master.shape[1] / 48000, loud, db(np.abs(master).max()), level, other, lost)


def main():
    root, wanted, bad = Path(sys.argv[1]), table(), []
    listed = json.loads((HERE / "manifest.json").read_bytes())
    bad += [f"docs/quality.md has no row for {event}" for event in listed["events"] if event not in wanted]
    print(f"{'set':13} {'sound':16} {'sec':>5} {'LUFS':>6} {'peak':>6} {'os dB':>6} {'other':>6} {'lost':>6}")
    for a_set in listed["sets"]:
        for event in listed["events"]:
            if event in wanted:
                wrong, numbers = sound(root / a_set["id"], event, *wanted[event])
                bad += wrong
                if numbers:
                    print(f"{a_set['id']:13} {event:16} {numbers[0]:5.2f} {numbers[1]:6.1f} {numbers[2]:6.1f} {numbers[3]:6.2f} {numbers[4]:6.1f} {numbers[5]:6.2f}")
    heard = {}
    for a_set, event, win, low, high, notes in TUNES:
        for kind in FORMS:
            path = root / a_set / kind / f"{event}.wav"
            if not path.is_file() or path.stat().st_size < 1000:
                continue     # named above
            if path not in heard:
                heard[path] = read(str(path))
            x, rate = heard[path]
            for at, wanted_note in notes:
                off = 100 * (note(x, rate, at, low, high, win) - wanted_note)
                if abs(off) > 10:
                    bad.append(f"{a_set}/{kind}/{event}.wav: the note at {at} s is {off:+.0f} cents away from {NAMES[wanted_note % 12]}")
    print("\n".join(["PROBLEMS:", *bad]) if bad else "no problems")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
