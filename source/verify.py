#!/usr/bin/env python3
"""Checks that the sounds and manifest.json name each other, that every sound is the one the manifest describes and stands
in the place of its set, quality and event, and that the events have the names that docs/use.md gives importers.

    python3 source/verify.py            check
    python3 source/verify.py --write    refresh sizes and hashes in manifest.json after a rebuild

The website takes the sounds themselves, so it has no copies to check. Python 3 only, nothing to install."""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

import whole

ROOT = Path(__file__).resolve().parents[1]
FORMS = {"master": ("masters", 48000, 24, 2), "os": ("os-format", 22050, 16, 1)}


def ends_true(b, at):
    """The chunks after the sound, such as the content credentials, fill the file to its last byte."""
    while at + 8 <= len(b) and b[at:at + 4].isalnum():
        size = struct.unpack("<I", b[at + 4:at + 8])[0]
        at += 8 + size + (size & 1)
    return at == len(b)


def facts(path):
    """What the header says and the digest, or None when it is not a plain WAV file."""
    b = path.read_bytes()
    if len(b) < 44:
        return None
    riff, whole_size, wave, fmt, rest, kind, channels, rate, per_second, frame, bits, data, size = struct.unpack("<4sI4s4sIHHIIHH4sI", b[:44])
    if (riff, whole_size, wave, fmt, rest, kind, data) != (b"RIFF", len(b) - 8, b"WAVE", b"fmt ", 16, 1, b"data") or not rate or not channels \
            or (frame, per_second) != (channels * bits // 8, rate * frame) or not frame or size % frame or not ends_true(b, 44 + size + (size & 1)):
        return None
    return {"seconds": round(size / per_second, 3), "sample_rate": rate, "bits": bits, "channels": channels,
            "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def compare(listed, write):
    """What is wrong, and the files that are named. With write the numbers in listed are renewed."""
    bad, named = [], set()
    if listed["default"] not in [s["id"] for s in listed["sets"]]:
        bad.append("the default of the manifest names no set")
    if len({s["id"] for s in listed["sets"]}) != len(listed["sets"]):
        bad.append("the manifest names a set twice")
    told = dict(re.findall(r"^\| `([a-z-]+)\.wav` \| `([A-Z_]+)` \|", (ROOT / "docs/use.md").read_text(), re.M))
    if (listed["schema"], listed["events"]) != (1, told):
        bad.append("the schema or the events of the manifest are not those of docs/use.md")
    for a_set in listed["sets"]:
        if set(a_set["sounds"]) != set(told):
            bad.append(f"{a_set['id']} does not have every event")
        for event, files in a_set["sounds"].items():
            if set(files) != set(FORMS):
                bad.append(f"{a_set['id']} {event} does not have both qualities")
            for kind, said in files.items():
                folder, *form = FORMS.get(kind, ("",))
                path = ROOT / said["path"]
                named.add(said["path"])
                if said["path"] != f"sounds/{a_set['id']}/{folder}/{event}.wav":
                    bad.append(f"{said['path']} is not the place of {a_set['id']} {event} {kind}")
                    continue
                now = facts(path) if path.is_file() else None
                if now is None:
                    bad.append(f"{said['path']} is {'not a plain WAV file' if path.is_file() else 'missing'}")
                elif [now["sample_rate"], now["bits"], now["channels"]] != form:
                    bad.append(f"{said['path']} does not have the format of its quality")
                elif write:
                    said.update(now)
                elif {k: said.get(k) for k in now} != now:
                    bad.append(f"{said['path']} differs from the manifest")
    here = {p.relative_to(ROOT).as_posix() for p in (ROOT / "sounds").rglob("*") if p.is_file()}
    return bad + [f"{path} is not in the manifest" for path in sorted(here - named)], named


def main():
    place, write = ROOT / "manifest.json", "--write" in sys.argv[1:]
    try:
        listed = json.loads(place.read_bytes())
        bad, named = compare(listed, write)
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        bad = [f"manifest.json is not whole: {type(error).__name__} {error}"]
    if bad:
        print("\n".join(bad))
        return 1
    if write:
        whole.write(place, json.dumps(listed, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(named)} sound files {'written to the manifest' if write else 'match'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
