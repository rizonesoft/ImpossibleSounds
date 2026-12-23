#!/usr/bin/env python3
"""The pictures of the sounds on the website, site/pictures.js. Each names the master it was drawn from.

    python3 tools/pictures.py            say which picture belongs to an older sound
    python3 tools/pictures.py --write    draw those again (needs numpy and Pillow)
"""
import base64
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACE = ROOT / "site/pictures.js"
HEAD = "// Frequency pictures of each finished sound: one byte per point, top row is high notes. Drawn by tools/pictures.py.\nwindow.PICTURES="


def draw(path, width, height):
    sys.path.insert(0, str(ROOT / "source"))
    from look import logspec, read
    sound, rate = read(str(path))
    seconds = sound.shape[1] / rate
    seen = logspec(sound, rate, width, height, 70, 10000, win=4096 if seconds > .6 else 1024, rng=55, tilt=3.0)
    return seconds, base64.b64encode((seen * 255).round().astype("uint8").tobytes()).decode()


def main():
    write = "--write" in sys.argv[1:]
    listed = json.loads((ROOT / "manifest.json").read_bytes())
    have = json.loads(re.search(r"window\.PICTURES=(\{.*\});?\s*$", PLACE.read_text(), re.S)[1])
    old, made = [], {}
    for a_set in listed["sets"]:
        mine = made[a_set["id"]] = {}
        for event, files in a_set["sounds"].items():
            master = files["master"]
            picture = have.get(a_set["id"], {}).get(event)
            if not picture or picture.get("of") != master["sha256"][:16]:
                old.append(f"{a_set['id']} {event}")
                if write:
                    width, height = (360, 150) if event == "startup" else (240, 72)
                    seconds, points = draw(ROOT / master["path"], width, height)
                    picture = {"w": width, "h": height, "d": round(seconds, 2), "p": points, "of": master["sha256"][:16]}
            mine[event] = picture
    if write:
        PLACE.write_text(HEAD + json.dumps(made, separators=(",", ":")) + ";\n")
        return 0
    if old or set(have) != set(made):
        print("pictures of an older sound: " + ", ".join(old or sorted(set(have) ^ set(made))), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
