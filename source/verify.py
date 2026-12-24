#!/usr/bin/env python3
"""Checks that the sounds and manifest.json name each other, that every sound is the one the manifest describes and stands
in the place of its set, quality and event, and that the events have the names that docs/use.md gives importers.

    python3 source/verify.py            check
    python3 source/verify.py --write    refresh sizes and hashes in manifest.json after a rebuild, and add the files of a new event
    python3 source/verify.py --remake   make every sound again and compare each sample; --remake silk/click for that one alone

The website takes the sounds themselves, so it has no copies to check. Only --remake needs numpy, for the generator."""
import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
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


def form(b):
    """(samples in a second, bits, channels, bytes of sound) as the header says, or None when it is not a plain WAV file."""
    if len(b) < 44:
        return None
    riff, whole_size, wave, fmt, rest, kind, channels, rate, per_second, frame, bits, data, size = struct.unpack("<4sI4s4sIHHIIHH4sI", b[:44])
    if (riff, whole_size, wave, fmt, rest, kind, data) != (b"RIFF", len(b) - 8, b"WAVE", b"fmt ", 16, 1, b"data") or not rate or not channels \
            or (frame, per_second) != (channels * bits // 8, rate * frame) or not frame or size % frame or not ends_true(b, 44 + size + (size & 1)):
        return None
    return rate, bits, channels, size


def facts(path):
    """What manifest.json says of a sound, or None when it is not a plain WAV file."""
    b = path.read_bytes()
    now = form(b)
    if now is None:
        return None
    rate, bits, channels, size = now
    return {"seconds": round(size / (rate * channels * bits // 8), 3), "sample_rate": rate, "bits": bits, "channels": channels,
            "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def files_in(folder):
    """The path of every file in the folder. A folder that cannot be read is an error and not an empty one."""
    def stop(error):
        raise error
    return {(Path(place) / name).relative_to(folder).as_posix() for place, _, names in os.walk(folder, onerror=stop) for name in names}


def compare(listed, write):
    """What is wrong, and the files that are named. With write the numbers in listed are renewed."""
    bad, named = [], set()
    if listed["default"] not in [s["id"] for s in listed["sets"]]:
        bad.append("the default of the manifest names no set")
    if len({s["id"] for s in listed["sets"]}) != len(listed["sets"]):
        bad.append("the manifest names a set twice")
    told = dict(re.findall(r"^\| `([a-z-]+)\.wav` \| `([A-Z_]+)` \|", (ROOT / "docs/use.md").read_text(encoding="utf-8"), re.M))
    if (listed["schema"], listed["events"]) != (1, told):
        bad.append("the schema or the events of the manifest are not those of docs/use.md")
    for a_set in listed["sets"]:
        for event in listed["events"] if write else ():
            a_set["sounds"].setdefault(event, {kind: {"path": f"sounds/{a_set['id']}/{form[0]}/{event}.wav"} for kind, form in FORMS.items()})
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
    here = {f"sounds/{path}" for path in files_in(ROOT / "sounds")}
    return bad + [f"{path} is not in the manifest" for path in sorted(here - named)], named


def differs(path, folder):
    """What is wrong with a sound that was made again, or None when each sample is the published one."""
    a, b = (ROOT / "sounds" / path).read_bytes(), (folder / path).read_bytes()
    old, new = form(a), form(b)
    if new is None:
        return "is not a plain WAV file"
    if old[:3] != new[:3]:
        return "has another format"
    if old != new:
        return "has another length"
    rate, bits, channels, size = old
    if a[44:44 + size] != b[44:44 + size]:
        width = bits // 8
        others = [i for i in range(0, size, width) if a[44 + i:44 + i + width] != b[44 + i:44 + i + width]]
        return f"has {len(others)} other samples of {size // width}, the first at {others[0] // width // channels / rate:.3f} s"


def remade(wanted, folder):
    """What is wrong in a folder with the sounds that the generator made again. What follows a sound, such as the content credentials, is not made there."""
    here = files_in(folder)
    bad = [f"made again, {path} is not in the manifest" for path in sorted(here - wanted)]
    for path in sorted(wanted):
        wrong = differs(path, folder) if path in here else "is missing"
        if wrong:
            bad.append(f"made again, {path} {wrong}")
    return bad


def remake(listed, only):
    """Makes the sounds again in a new folder, so that no older file hides a missing one, and compares them."""
    wanted = {f["path"].removeprefix("sounds/") for s in listed["sets"] for e, files in s["sounds"].items() if not only or f"{s['id']}/{e}" in only for f in files.values()}
    with tempfile.TemporaryDirectory() as folder:
        made = subprocess.run([sys.executable, str(ROOT / "source/impossible_sounds.py"), folder, *only], capture_output=True, text=True)
        if made.returncode:
            return [f"the generator ended early: {(made.stderr.strip().splitlines() or ['it says nothing'])[-1]}"], wanted
        return remade(wanted, Path(folder)), wanted


def words():
    parser = argparse.ArgumentParser(description="The sounds and manifest.json against each other.", allow_abbrev=False)
    one = parser.add_mutually_exclusive_group()
    one.add_argument("--write", action="store_true", help="refresh sizes and hashes in manifest.json after a rebuild, and add the files of a new event")
    one.add_argument("--remake", nargs="*", action="append", metavar="SET/EVENT", help="make every sound again, or those, and compare each sample")
    return parser


def main():
    place = ROOT / "manifest.json"
    parser = words()
    asked = parser.parse_args()
    write = asked.write
    try:
        listed = json.loads(place.read_bytes())
        unknown = {sound for more in asked.remake or () for sound in more} - {f"{s['id']}/{e}" for s in listed["sets"] for e in s["sounds"]}
        if unknown:
            parser.error(f"no such sound: {', '.join(sorted(unknown))}")
        bad, named = compare(listed, write)
        if not bad and asked.remake:
            only = [] if [] in asked.remake else sorted({sound for more in asked.remake for sound in more})     # --remake alone is all of them
            print("Making them again takes a minute or two." if not only else "Making them again.", flush=True)
            bad, named = remake(listed, only)
    except OSError as error:
        bad = [f"{error.filename or 'this computer'}: {error.strerror}"]
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        bad = [f"manifest.json is not whole: {type(error).__name__} {error}"]
    if bad:
        print("\n".join(bad))
        return 1
    if write:
        try:
            whole.write(place, json.dumps(listed, indent=2, ensure_ascii=False) + "\n")
        except OSError as error:
            print(f"manifest.json stays as it was: {error.strerror}")
            return 1
    print(f"{len(named)} sound files {'written to the manifest' if write else 'match' if asked.remake is None else 'made again, and every sample is the published one'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
