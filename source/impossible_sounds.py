#!/usr/bin/env python3
"""Builds the three Impossible OS sound sets from nothing but arithmetic: no samples, no downloads.

    python3 impossible_sounds.py [output folder]

Writes  <set>/masters/*.wav  (48 kHz, 24-bit, stereo) and  <set>/os-format/*.wav  (22050 Hz, 16-bit, mono, 44-byte header).
manifest.json lists the events and docs/quality.md says how loud and how long each may be; the sound of an event is the
function of its name in four.py, rise.py and silk.py, device_in() for device-in.
Needs Python 3 and numpy. The result is the same on every run."""
import json, os, re, struct, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import rise, silk, four
from dsp import SR, master, smooth
from whole import write

SETS = {"endless-rise": rise, "silk": silk, "four-notes": four}
HERE = Path(__file__).resolve().parents[1]


def plan():
    """{event: (loudness in LUFS of the loudest 400 ms, longest length in seconds)}, in the order of the manifest."""
    said = {}
    for line in (HERE / "docs/quality.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 3 and cells[1].endswith(" LUFS") and cells[2].endswith(" s"):
            said[cells[0].strip("`")] = float(cells[1][:-5]), float(cells[2][:-2])
    events = list(json.loads((HERE / "manifest.json").read_bytes())["events"])
    wrong = [f"docs/quality.md has no row for {e}" for e in events if e not in said]
    wrong += [f"{s} has no sound for {e}" for s, made in SETS.items() for e in events if not callable(getattr(made, e.replace("-", "_"), None))]
    if wrong:
        sys.exit("; ".join(wrong))
    return {e: said[e] for e in events}


def write_master(path, st):
    rng = np.random.default_rng(1)
    q = 2 ** 23 - 1; x = st.T * q
    x = np.where(np.abs(x) > 0, x + rng.random(x.shape) - rng.random(x.shape), 0)
    v = np.clip(np.rint(x), -q, q).astype("<i4"); v[0] = v[-1] = 0
    raw = v.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    head = struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(raw), b"WAVE", b"fmt ", 16, 1, 2, SR, SR * 6, 6, 24, b"data", len(raw))
    write(path, head + raw + (b"\0" if len(raw) & 1 else b""))


def to_os(st):
    """Stereo 48 kHz to mono 22050 Hz with a long, clean filter."""
    m = st.mean(0); n = len(m); pad = SR; x = np.concatenate([np.zeros(pad), m, np.zeros(pad)])
    N = len(x) + (-len(x)) % 160; x = np.pad(x, (0, N - len(x)))          # 48000:22050 is 320:147, so 160-sample blocks give whole numbers twice over
    N2 = N + (-N) % 320; x = np.pad(x, (0, N2 - N)); M = N2 * 147 // 320
    X = np.fft.rfft(x); f = np.fft.rfftfreq(N2, 1 / SR)
    X *= 1 - smooth((f - 9900) / 1050)                                    # ends at 10950 Hz, below the 11025 Hz limit
    y = np.fft.irfft(X[:M // 2 + 1], M) * M / N2
    a = int(round(pad * 22050 / SR)); L = int(np.ceil(n * 22050 / SR)); y = y[a:a + L]
    k = 24; y[:k] *= smooth(np.linspace(0, 1, k)); y[-64:] *= smooth(np.linspace(1, 0, 64))
    return y


def write_os(path, y):
    rng = np.random.default_rng(2); q = 32767
    v = np.clip(np.rint(y * q + rng.random(len(y)) - rng.random(len(y))), -q, q).astype("<i2"); v[0] = v[-1] = 0
    raw = v.tobytes()
    write(path, struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(raw), b"WAVE", b"fmt ", 16, 1, 1, 22050, 44100, 2, 16, b"data", len(raw)) + raw)


def build(job):
    out, s, e, lufs, longest = job
    st, _ = getattr(SETS[s], e.replace("-", "_"))()
    st = master(st, lufs, max_len=longest)
    for d in ("masters", "os-format"): os.makedirs(os.path.join(out, s, d), exist_ok=True)
    write_master(os.path.join(out, s, "masters", e + ".wav"), st)
    write_os(os.path.join(out, s, "os-format", e + ".wav"), to_os(st))
    return "%s/%s  %.2f s" % (s, e, st.shape[1] / SR)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "impossible-sounds"
    pick = sys.argv[2:]
    jobs = [(out, s, e, *numbers) for e, numbers in plan().items() for s in SETS if not pick or s in pick or e in pick or s + "/" + e in pick]
    unknown = [p for p in pick if not any(p in (s, e, s + "/" + e) for _, s, e, *_ in jobs)]
    if unknown: sys.exit("no such sound: " + ", ".join(unknown))
    jobs.sort(key=lambda j: -j[4])                                        # longest first
    with ProcessPoolExecutor(2) as ex:
        for line in ex.map(build, jobs): print(line, flush=True)
