#!/usr/bin/env python3
"""Alert sounds for the Mac: AIFF files with the notification, error and message sound of each set.

    python3 tools/mac_sounds.py --out build/mac    a new folder with the ZIP of the release, and beside it what is in it
"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import system_zip     # noqa: E402
from common.shell import ROOT, Refused, inside
from linux_theme import sixteen

ALERTS = {"notify": "Notification", "error": "Error", "message": "Message"}
RATE = struct.pack(">HQ", 16383 + 15, 48000 << 48)     # 48000 as the 80 bit number that AIFF has for a rate


def aiff(wav):
    """The samples of a WAV file with 16 bits, stereo, 48 kHz, as AIFF."""
    if wav[:4] + wav[8:16] != b"RIFFWAVEfmt " or struct.unpack_from("<HHIIHH", wav, 20) != (1, 2, 48000, 192000, 4, 16) or wav[36:40] != b"data" or struct.unpack_from("<I", wav, 40)[0] != len(wav) - 44:
        raise Refused("not a WAV file of 16 bits, stereo and 48 kHz")
    swapped = bytearray(wav[44:])
    swapped[::2], swapped[1::2] = swapped[1::2], swapped[::2]
    chunks = b"COMM" + struct.pack(">IHIH", 18, 2, len(swapped) // 4, 16) + RATE + b"SSND" + struct.pack(">III", len(swapped) + 8, 0, 0) + swapped
    return b"FORM" + struct.pack(">I", len(chunks) + 4) + b"AIFF" + chunks


def files(root=ROOT):
    """{path: bytes} of everything in the ZIP, below its first folder."""
    listed = json.loads((root / "manifest.json").read_bytes())
    found = {"LICENSE.txt": (root / "LICENSE").read_bytes()}
    for made in listed["sets"]:
        title = made["title"].removeprefix("The ").title()
        for sound, called in ALERTS.items():
            found[f"Impossible {title} {called}.aiff"] = aiff(sixteen(inside(root, made["sounds"][sound]["master"]["path"], "sounds").read_bytes()))
    return found


def packed(root=ROOT):
    return system_zip.packed("mac", files, root)


def look(called, content, root=ROOT):
    system_zip.look("mac", files, called, content, root)


if __name__ == "__main__":
    sys.exit(system_zip.main("mac_sounds", __doc__, packed))
