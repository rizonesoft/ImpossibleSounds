#!/usr/bin/env python3
"""The pictures of the sounds on the website, site/pictures.js. Each names the master it was drawn from.

    python3 tools/pictures.py            draw each again and say which one differs (needs numpy and Pillow)
    python3 tools/pictures.py --write    write them

Another build of numpy may round a point to the next step, so a picture is right when no point is off by more than one.
"""
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
import whole     # noqa: E402

PLACE = ROOT / "site/pictures.js"
HEAD = "// Frequency pictures of each finished sound: one byte per point, top row is high notes. Drawn by tools/pictures.py.\nwindow.PICTURES="


def draw(path, width, height):
    from look import logspec, read
    sound, rate = read(str(path))
    seconds = sound.shape[1] / rate
    seen = logspec(sound, rate, width, height, 70, 9000, win=4096 if seconds > .6 else 1024, rng=55, tilt=3.0)
    return seconds, base64.b64encode((seen * 255).round().astype("uint8").tobytes()).decode()


def same(old, new):
    try:
        if {k: v for k, v in old.items() if k != "p"} != {k: v for k, v in new.items() if k != "p"}:
            return False
        a, b = (base64.b64decode(p["p"], validate=True) for p in (old, new))     # strict, as a browser is
    except (AttributeError, KeyError, TypeError, ValueError):     # none, or none that a page could draw
        return False
    return len(a) == len(b) and all(abs(x - y) <= 1 for x, y in zip(a, b))


def main():
    write = "--write" in sys.argv[1:]
    listed = json.loads((ROOT / "manifest.json").read_bytes())
    masters = [f["master"] for s in listed["sets"] for f in s["sounds"].values()]
    gone = [m["path"] for m in masters if not (ROOT / m["path"]).is_file() or hashlib.sha256((ROOT / m["path"]).read_bytes()).hexdigest() != m["sha256"]]
    if gone:
        print("no picture without the sound of the manifest: " + ", ".join(gone), file=sys.stderr)
        return 1
    try:
        have = json.loads(re.search(r"window\.PICTURES=(\{.*\});?\s*$", PLACE.read_text(), re.S)[1])
        have = {s: events for s, events in have.items() if isinstance(events, dict)}
    except (OSError, TypeError, ValueError):     # missing, cut off or not a list of pictures: --write draws all of them
        have = {}
    old, made = [], {}
    for a_set in listed["sets"]:
        mine = made[a_set["id"]] = {}
        for event, files in a_set["sounds"].items():
            master = files["master"]
            picture = have.get(a_set["id"], {}).get(event)
            width, height = (360, 150) if event == "startup" else (240, 72)
            seconds, points = draw(ROOT / master["path"], width, height)
            drawn = {"w": width, "h": height, "d": round(seconds, 2), "p": points, "of": master["sha256"][:16]}
            if same(picture, drawn):
                drawn = picture
            else:
                old.append(f"{a_set['id']} {event}")
            mine[event] = drawn
    if write:
        whole.write(PLACE, HEAD + json.dumps(made, separators=(",", ":")) + ";\n")
        return 0
    names = lambda pictures: {f"{s} {e}" for s, events in pictures.items() for e in events}
    if old or names(have) != names(made):
        print("pictures that are not those of the sounds: " + ", ".join(old or sorted(names(have) ^ names(made))), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
