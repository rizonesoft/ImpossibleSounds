#!/usr/bin/env python3
"""The three sets as sound themes for Linux desktops, with the script that puts them in.

    python3 tools/linux_theme.py --out build/linux    a new folder with what the archive of the release holds

A theme has the names of the freedesktop sound naming specification, as events.json maps them. A name that has no sound on
purpose is an empty <name>.disabled, so that no other theme answers for it; one that is left to somebody else, such as a
call, is not there at all, and the desktop goes on as before. libcanberra, which plays the sounds of GNOME
and KDE, reads no WAV of 24 bits: the files are the masters, rounded to 16. Names that share a sound are links to one file.
"""
import argparse
import array
import functools
import gzip
import io
import json
import os
import shutil
import struct
import sys
import tarfile
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.shell import ROOT, Refused, digest, facts, inside, slug

MARK = "X-Impossible-Sounds"     # install.sh touches only folders whose index.theme has it, and there only the files of its SHA256SUMS


class Link(str):
    """A name in the same folder that stands for the file."""


@functools.lru_cache(maxsize=128)     # the archives of Windows and of the Mac take the same files
def sixteen(wav):
    """A master, 24-bit, as the same sound in 16 bits: each sample is rounded to the nearest step."""
    if wav[:4] != b"RIFF" or wav[8:12] != b"WAVE":
        raise Refused("a master is not a WAV")
    form, sound, at = None, None, 12
    while at + 8 <= len(wav):
        kind, size = struct.unpack_from("<4sI", wav, at)
        if kind == b"fmt ":
            form = struct.unpack_from("<HHIIHH", wav, at + 8)
        elif kind == b"data":
            sound = wav[at + 8:at + 8 + size]
            if len(sound) != size:
                raise Refused("a master ends too early")
        at += 8 + size + size % 2
    if form != (1, 2, 48000, 288000, 6, 24) or not sound or len(sound) % 6:
        raise Refused(f"a master is not 48 kHz, 24-bit, stereo PCM: {form}")
    high = array.array("h", bytes(b for pair in zip(sound[1::3], sound[2::3]) for b in pair))
    if sys.byteorder == "big":
        high.byteswap()
    steps = array.array("h", (min(h + (low >> 7), 32767) for h, low in zip(high, sound[0::3])))
    if sys.byteorder == "big":
        steps.byteswap()
    raw = steps.tobytes()
    return struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(raw), b"WAVE", b"fmt ", 16, 1, 2, 48000, 192000, 4, 16, b"data", len(raw)) + raw


def files(root=ROOT):
    """{path: bytes, or a Link} of everything in the archive, below its first folder."""
    listed, rows = (json.loads((root / f).read_bytes()) for f in ("manifest.json", "events.json"))
    version, found = facts(root)["version"], {"LICENSE.txt": (root / "LICENSE").read_bytes(), "install.sh": (root / "install/linux.sh").read_bytes()}
    for made in listed["sets"]:
        home, first = f"sounds/impossible-{slug(made['id'])}", {}
        found[f"{home}/index.theme"] = (f"[Sound Theme]\nName=Impossible Sounds: {made['title']}\nInherits=freedesktop\nDirectories=stereo\nExample=desktop-login\n"
                                       f"{MARK}={version}\n\n[stereo]\nOutputProfile=stereo\n").encode()
        for row in rows["events"]:
            for name in row["linux"]:
                sound = row.get("sound")
                if row.get("left"):
                    continue
                if sound is None:
                    found[f"{home}/stereo/{slug(name)}.disabled"] = b""
                elif sound in first:
                    found[f"{home}/stereo/{slug(name)}.wav"] = Link(first[sound])
                elif sound in made["sounds"]:
                    first[sound] = f"{slug(name)}.wav"
                    found[f"{home}/stereo/{first[sound]}"] = sixteen(inside(root, made["sounds"][sound]["master"]["path"], "sounds").read_bytes())
    read = lambda path: found[str(Path(path).parent.as_posix()) + "/" + found[path]] if isinstance(found[path], Link) else found[path]
    sums = lambda below: "".join(f"{digest(read(path))}  {path.removeprefix(below)}\n" for path in sorted(found) if path.startswith(below)).encode()
    for made in listed["sets"]:
        home = f"sounds/impossible-{slug(made['id'])}/"
        found[home + "SHA256SUMS"] = sums(home)
    found["SHA256SUMS"] = sums("")
    return found


def name(version):
    return f"impossible-sounds-linux-{version}"


def packed(root=ROOT):
    """(the name of the archive, its bytes): the same on every day."""
    called, out = name(facts(root)["version"]), io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as made:
        for path, content in sorted(files(root).items()):
            entry = tarfile.TarInfo(f"{called}/{path}")
            entry.mode = 0o755 if path == "install.sh" else 0o644
            if isinstance(content, Link):
                entry.type, entry.linkname = tarfile.SYMTYPE, str(content)
                made.addfile(entry)
            else:
                entry.size = len(content)
                made.addfile(entry, io.BytesIO(content))
    return called + ".tar.gz", gzip.compress(out.getvalue(), 9, mtime=0)


def look(called, content):
    """Refuses an archive whose files are not those of its SHA256SUMS, or that would write outside its own folder."""
    home, held = called.removesuffix(".tar.gz") + "/", {}
    with tarfile.open(fileobj=io.BytesIO(content)) as opened:
        for entry in opened:
            path = entry.name.removeprefix(home)
            if path == entry.name or path in held or ".." in path.split("/") or not (entry.isfile() or entry.issym()):
                raise Refused(f"{called}: {entry.name} does not belong there")
            held[path] = opened.extractfile(entry).read() if entry.isfile() else Link(entry.linkname)
    sums = held.pop("SHA256SUMS", b"").decode().splitlines()
    real = {path: held.get(f"{Path(path).parent.as_posix()}/{there}") if isinstance(there, Link) else there for path, there in held.items()}
    away = [path for path, there in real.items() if not isinstance(there, bytes)]
    if away:
        raise Refused(f"{called}: {away[0]} leads to {held[away[0]]}, which is no file beside it")
    if sums != [f"{digest(real[path])}  {path}" for path in sorted(real)]:
        raise Refused(f"{called}: SHA256SUMS does not say what is there")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    try:
        if os.path.lexists(out):
            raise Refused(f"{out} exists already; it is made as a new folder")
        out.parent.mkdir(parents=True, exist_ok=True)
        made = Path(tempfile.mkdtemp(prefix=".linux-", dir=out.parent))
        try:
            called, content = packed()
            with tarfile.open(fileobj=io.BytesIO(content)) as opened:
                opened.extractall(made, filter="data")
            (made / called).write_bytes(content)
            made.chmod(0o755)
            made.rename(out)
        except BaseException:
            shutil.rmtree(made, ignore_errors=True)
            raise
        print(f"{called}: {len(content) / 1e6:.1f} MB in {out}")
        return 0
    except (Refused, OSError, ValueError, KeyError) as error:
        print(f"linux_theme: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
