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
TUNES += [("four-notes", "device-in", .09, 400, 1000, ((0, 70), (.13, 75))), ("four-notes", "device-out", .09, 400, 1000, ((0, 75), (.13, 70))),
          ("four-notes", "device-failed", .09, 400, 1000, ((0, 70), (.15, 70), (.30, 70))),
          ("endless-rise", "device-in", .09, 250, 470, ((0, 62), (.12, 66))), ("endless-rise", "device-out", .09, 250, 470, ((0, 66), (.12, 62))),
          ("endless-rise", "device-failed", .09, 250, 470, ((0, 62), (.14, 62), (.28, 62))),
          ("four-notes", "device-failed", .09, 190, 270, ((.02, 58), (.17, 58), (.32, 58))),     # the lower key as well
          ("silk", "device-in", .09, 300, 600, ((0, 65), (.13, 72))), ("silk", "device-out", .09, 300, 600, ((0, 72), (.13, 65))),
          ("silk", "device-failed", .09, 300, 600, ((0, 65), (.15, 65), (.30, 65))),
          ("four-notes", "battery-low", .09, 400, 1000, ((0, 77), (0.27, 75), (0.6, 70))),
          ("four-notes", "battery-critical", .09, 400, 1000, ((0, 77), (0.13, 75), (0.26, 70), (0.52, 77), (0.65, 75), (0.78, 70))),
          ("four-notes", "charging", .09, 400, 1000, ((0, 70), (0.15, 77), (0.3, 82))),
          ("endless-rise", "battery-low", .09, 250, 560, ((0, 69), (0.27, 66), (0.6, 62))),
          ("endless-rise", "battery-critical", .09, 250, 560, ((0, 69), (0.13, 66), (0.26, 62), (0.52, 69), (0.65, 66), (0.78, 62))),
          ("endless-rise", "charging", .09, 250, 560, ((0, 62), (0.12, 66), (0.24, 69), (0.36, 62))),
          ("silk", "battery-low", .09, 300, 800, ((0, 72), (0.27, 69), (0.6, 65))),
          ("silk", "battery-critical", .09, 300, 800, ((0, 72), (0.13, 69), (0.26, 65), (0.52, 72), (0.65, 69), (0.78, 65))),
          ("silk", "charging", .09, 300, 800, ((0, 65), (0.15, 72), (0.3, 77))),
          ("four-notes", "message", .09, 400, 1000, ((0, 77), (0.11, 82), (0.22, 77))),
          ("four-notes", "reminder", .09, 400, 1000, ((0, 75), (0.5, 75))),
          ("four-notes", "alarm", .09, 400, 1000, ((0.0, 70), (0.3, 75), (0.6, 77), (0.9, 74), (1.8, 70), (2.1, 75), (2.4, 77), (2.7, 74))),
          ("endless-rise", "message", .09, 250, 560, ((0, 66), (0.11, 69), (0.22, 66))),
          ("endless-rise", "reminder", .09, 250, 560, ((0, 69), (0.5, 69))),
          ("endless-rise", "alarm", .09, 240, 480, ((0.0, 62), (0.3, 66), (0.6, 69), (0.9, 59), (1.8, 61), (2.1, 64), (2.4, 66), (2.7, 69))),     # a note sounds in every octave
          ("silk", "message", .09, 300, 800, ((0, 72), (0.11, 74), (0.22, 72))),
          ("silk", "reminder", .09, 300, 800, ((0, 69), (0.5, 69))),
          ("silk", "alarm", .09, 300, 800, ((0.0, 65), (0.3, 72), (0.6, 69), (0.9, 72), (1.8, 65), (2.1, 72), (2.4, 74), (2.7, 72))),
          ("four-notes", "question", .09, 400, 1000, ((0, 77), (0.2, 81),)),
          ("four-notes", "permission", .09, 400, 1000, ((0, 70), (0.11, 70), (0.34, 77))),
          ("four-notes", "volume", .09, 400, 1000, ((0, 77),)),
          ("endless-rise", "question", .09, 240, 480, ((0, 69), (0.2, 61),)),
          ("endless-rise", "permission", .09, 240, 480, ((0, 62), (0.11, 62), (0.34, 66))),
          ("endless-rise", "volume", .09, 240, 480, ((0, 69),)),
          ("silk", "question", .09, 300, 800, ((0, 72), (0.2, 76),)),
          ("silk", "permission", .09, 300, 800, ((0, 65), (0.11, 65), (0.34, 72))),
          ("silk", "volume", .09, 300, 800, ((0, 72),))]
ROUND = ("alarm",)     # begins again at its end until it is stopped, so its length is part of its rhythm
# When each stroke of a sound begins, and that it has no other.
STROKES = {("four-notes", "notify"): (0, .185, .295), ("four-notes", "error"): (0, .235),
           ("endless-rise", "notify"): (0, .115, .235), ("endless-rise", "error"): (0, .20), ("silk", "notify"): (0, .15), ("silk", "error"): (0, .185),
           ("four-notes", "device-in"): (0, .13), ("four-notes", "device-out"): (0, .13), ("four-notes", "device-failed"): (0, .15, .30),
           ("endless-rise", "device-in"): (0, .12), ("endless-rise", "device-out"): (0, .12), ("endless-rise", "device-failed"): (0, .14, .28),
           ("silk", "device-in"): (0, .13), ("silk", "device-out"): (0, .13), ("silk", "device-failed"): (0, .15, .30),
           ("four-notes", "battery-low"): (0, 0.27, 0.6),
           ("four-notes", "battery-critical"): (0, 0.13, 0.26, 0.52, 0.65, 0.78),
           ("four-notes", "charging"): (0, 0.15, 0.3),
           ("endless-rise", "battery-low"): (0, 0.27, 0.6),
           ("endless-rise", "battery-critical"): (0, 0.13, 0.26, 0.52, 0.65, 0.78),
           ("endless-rise", "charging"): (0, 0.12, 0.24, 0.36),
           ("silk", "battery-low"): (0, 0.27, 0.6),
           ("silk", "battery-critical"): (0, 0.13, 0.26, 0.52, 0.65, 0.78),
           ("silk", "charging"): (0, 0.15, 0.3),
           ("four-notes", "message"): (0, 0.11, 0.22),
           ("four-notes", "reminder"): (0, 0.5),
           ("four-notes", "alarm"): (0.0, 0.3, 0.6, 0.9, 1.8, 2.1, 2.4, 2.7),
           ("endless-rise", "message"): (0, 0.11, 0.22),
           ("endless-rise", "reminder"): (0, 0.5),
           ("endless-rise", "alarm"): (0.0, 0.3, 0.6, 0.9, 1.8, 2.1, 2.4, 2.7),
           ("silk", "message"): (0, 0.11, 0.22),
           ("silk", "reminder"): (0, 0.5),
           ("silk", "alarm"): (0.0, 0.3, 0.6, 0.9, 1.8, 2.1, 2.4, 2.7),
           ("four-notes", "question"): (0, 0.2),
           ("four-notes", "permission"): (0, 0.11, 0.34),
           ("four-notes", "volume"): (0,),
           ("four-notes", "screenshot"): (0, .10),
           ("endless-rise", "question"): (0, 0.2),
           ("endless-rise", "permission"): (0, 0.11, 0.34),
           ("endless-rise", "volume"): (0,),
           ("endless-rise", "screenshot"): (0, .10),
           ("silk", "question"): (0, 0.2),
           ("silk", "permission"): (0, 0.11, 0.34),
           ("silk", "volume"): (0,),
           ("silk", "screenshot"): (0, .10)}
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


def pops(x, rate, last=None):
    """Is there a pop in the last quarter of a sound? When its last stroke begins is heard here and not taken from a list. A pop of up to 18 ms stands alone: just
    before it and after it there is far less, and both its edges are sharp. A stroke dies away, so when one is that late, only the last twentieth has to be quiet altogether."""
    high = db(top_bursts(x, rate) / np.abs(x).max() + 1e-9)
    late, end = int(len(high) * .75), int(len(high) * .95)
    if last is None:
        last = max(strokes(x, rate), default=0)
    if last < late / 500 - .1:
        return high[late:].max() > -70
    wide = np.pad(high, (4, 13), constant_values=-180)     # wide[i + 4] is high[i]
    edges = [(min(wide[i + 4], wide[i + 4 + k]), max(wide[i:i + 3].max(), wide[i + k + 6:i + k + 9].max())) for i in range(late, len(high)) for k in range(9)]
    return high[end:].max() > -70 or any(edge > -60 and edge - around > 10 for edge, around in edges)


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


def strokes(x, rate):
    """When something new is struck, in seconds: many tones between 150 and 8000 Hz grow at once within 16 ms. A quarter of the strongest is the least that counts."""
    wide, step = int(.024 * rate), int(.004 * rate)
    m = np.pad(x.mean(0), (wide, wide))
    f, win = np.fft.rfftfreq(wide, 1 / rate), np.hanning(wide)
    seen = np.sqrt(np.array([np.abs(np.fft.rfft(m[i:i + wide] * win)) for i in range(0, len(m) - wide, step)])[:, (f > 150) & (f < 8000)])
    grown, found = np.maximum(seen[4:] - seen[:-4], 0).sum(1), []
    least = .25 * grown.max()
    for i in np.argsort(-grown):
        if grown[i] < least:
            break
        if all(abs(i - other) * step / rate >= .07 for other in found):
            found.append(i)
    return [(i + 4) * step / rate - .012 for i in sorted(found)]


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
        if pops(x, rate):
            say("a pop near its end")
        elif (folder.name, event) not in STROKES and max(strokes(x, rate), default=0) >= .75 * x.shape[1] / rate - .1:
            say("a stroke near its end, and its strokes are not written down")
        if event in ROUND and x.shape[1] != round(longest * rate):
            say(f"{x.shape[1]} frames, has to go round in exactly {round(longest * rate)}")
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


def told(root, a_set, event, events):
    """What is wrong with the notes and the strokes of one sound, in both qualities."""
    bad = []
    for kind in FORMS:
        path = root / a_set / kind / f"{event}.wav"
        say = lambda what: bad.append(f"{a_set}/{kind}/{event}.wav: {what}")
        if not path.is_file() or path.stat().st_size < 1000:
            if event not in events:
                say("missing, and it has a tune")
            continue     # the others are named with the measures
        x, rate = read(str(path))
        for win, low, high, notes in [t[2:] for t in TUNES if t[:2] == (a_set, event)]:
            for at, wanted_note in notes:
                off = 100 * (note(x, rate, at, low, high, win) - wanted_note)
                if abs(off) > 10:
                    say(f"the note at {at} s is {off:+.0f} cents away from {NAMES[wanted_note % 12]}")
        if (a_set, event) in STROKES:
            at, right = strokes(x, rate), STROKES[a_set, event]
            if len(at) != len(right) or max(abs(a - b) for a, b in zip(at, right)) > .02:
                say(f"strokes at {', '.join(f'{a:.2f}' for a in at)} s, has to be {', '.join(f'{a:.2f}' for a in right)}")
    return bad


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
    for a_set, event in dict.fromkeys([(s, e) for s, e, *_ in TUNES] + list(STROKES)):
        bad += told(root, a_set, event, listed["events"] if a_set in [s["id"] for s in listed["sets"]] else ())
    print("\n".join(["PROBLEMS:", *bad]) if bad else "no problems")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
