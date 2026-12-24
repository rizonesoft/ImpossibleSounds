#!/usr/bin/env python3
"""See tools/common/readme.py. Here: what this repository counts."""
import argparse
import json
import sys

from common.readme import parts, renew
from common.shell import ROOT

sys.path.insert(0, str(ROOT / "source"))
import whole     # noqa: E402


def own():
    now = json.loads((ROOT / "release.json").read_bytes())
    m = json.loads((ROOT / "manifest.json").read_bytes())
    files = [f for s in m["sets"] for sound in s["sounds"].values() for f in sound.values()]
    title = next(s["title"] for s in m["sets"] if s["id"] == m["default"])
    return {"badges": [["Sets", len(m["sets"]), "https://sounds.impossibleos.co/"], ["Sounds", len(files) // 2, "https://sounds.impossibleos.co/"], ["Masters", "48 kHz 24-bit", "docs/quality.md"]],
            "counts": f"**{len(m['sets'])} sets, {len(files) // 2} sounds, {len(files)} files.** Each sound comes as a master (48 kHz, 24-bit, stereo) and in the OS format (22,050 Hz, 16-bit, mono). The default set is {title}.",
            "release": f"**Newest release:** [{now['version']}]({now['address']}) of {now['date']}, with an archive of each set and checksums. [What changed](CHANGELOG.md)" if now else ""}


# WORKAROUND: main() of the kit writes README.md in place, so a full disk leaves half of it. The kit belongs to Impossible Icons;
# D01 T01 §15 takes the repaired one, and then this is main(own()) again.
def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--write", action="store_true")
    write, path = parser.parse_args().write, ROOT / "README.md"
    old = path.read_text(encoding="utf-8")
    new = renew(old, parts(own()))
    if new != old and not write:
        print("README.md is out of date: python3 tools/readme.py --write", file=sys.stderr)
        return 1
    if new != old:
        try:
            whole.write(path, new)
        except OSError as error:
            print(f"README.md stays as it was: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
