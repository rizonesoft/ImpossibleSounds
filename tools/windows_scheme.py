#!/usr/bin/env python3
"""The three sets as sound schemes for Windows, with the script that puts them in.

    python3 tools/windows_scheme.py --out build/windows    a new folder with the ZIP of the release, and beside it what is in it

scheme.json says which event of Windows gets which sound, as events.json maps them. "" is silent on purpose, and "asked"
is the sound that a person may give it. An event
that events.json leaves to the system, such as a call, is not in it, and the script then keeps what the person has. "files"
are the names of all the others, so that a list of checksums that lost its end is known.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import system_zip     # noqa: E402
from common.shell import ROOT, digest, facts, inside, slug
from linux_theme import sixteen

OFF = "control-pressed"     # Windows has no switch for clicks, so they stay empty until the person gives them the file


def files(root=ROOT):
    """{path: bytes} of everything in the ZIP, below its first folder."""
    listed, rows = (json.loads((root / f).read_bytes()) for f in ("manifest.json", "events.json"))
    sets = [{"id": slug(s["id"]), "key": "Impossible" + slug(s["id"]).title().replace("-", ""), "name": f"Impossible Sounds: {s['title']}"} for s in listed["sets"]]
    events = []
    for row in rows["events"]:
        sound = row.get("sound", "")
        if not row.get("left") and (not sound or sound in listed["events"]):
            events += [{"event": name.replace("/", "\\"), "sound": "" if row["event"] == OFF else sound, "asked": sound if row["event"] == OFF else ""} for name in row["windows"]]
    found = {"LICENSE.txt": (root / "LICENSE").read_bytes(), "install.ps1": (root / "install/windows.ps1").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")}
    for made in listed["sets"]:
        for sound, kinds in made["sounds"].items():
            found[f"sounds/{made['id']}/{slug(sound)}.wav"] = sixteen(inside(root, kinds["master"]["path"], "sounds").read_bytes())
    found["scheme.json"] = (json.dumps({"version": facts(root)["version"], "sets": sets, "events": events, "files": sorted(found)}, indent=1) + "\n").encode()
    found["SHA256SUMS"] = "".join(f"{digest(found[path])}  {path}\n" for path in sorted(found)).encode()
    return found


def packed(root=ROOT):
    return system_zip.packed("windows", files, root)


def look(called, content, root=ROOT):
    system_zip.look("windows", files, called, content, root)


if __name__ == "__main__":
    sys.exit(system_zip.main("windows_scheme", __doc__, packed))
