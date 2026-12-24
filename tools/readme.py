#!/usr/bin/env python3
"""See tools/common/readme.py. Here: what this repository counts."""
import json
import sys

from common.readme import main
from common.shell import ROOT


def own():
    now = json.loads((ROOT / "release.json").read_bytes())
    m = json.loads((ROOT / "manifest.json").read_bytes())
    files = [f for s in m["sets"] for sound in s["sounds"].values() for f in sound.values()]
    title = next(s["title"] for s in m["sets"] if s["id"] == m["default"])
    return {"badges": [["Sets", len(m["sets"]), "https://sounds.impossibleos.co/"], ["Sounds", len(files) // 2, "https://sounds.impossibleos.co/"], ["Masters", "48 kHz 24-bit", "docs/quality.md"]],
            "counts": f"**{len(m['sets'])} sets, {len(files) // 2} sounds, {len(files)} files.** Each sound comes as a master (48 kHz, 24-bit, stereo) and in the OS format (22,050 Hz, 16-bit, mono). The default set is {title}.",
            "release": f"**Newest release:** [{now['version']}]({now['address']}) of {now['date']}, with an archive of each set and checksums. [What changed](CHANGELOG.md)" if now else ""}


if __name__ == "__main__":
    sys.exit(main(own()))
