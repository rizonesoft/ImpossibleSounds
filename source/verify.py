#!/usr/bin/env python3
"""Checks that every sound still matches manifest.json. The website takes the sounds themselves, so it has no copies to check.

    python3 source/verify.py            check
    python3 source/verify.py --write    refresh sizes and hashes in manifest.json after a rebuild

Python 3 only, nothing to install."""
import hashlib, json, os, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def facts(path):
    b = open(path, "rb").read()
    fmt, ch, rate, _, _, bits = struct.unpack("<HHIIHH", b[20:36]); size = struct.unpack("<I", b[40:44])[0]
    if b[:4] != b"RIFF" or b[8:16] != b"WAVEfmt " or b[36:40] != b"data" or fmt != 1:
        raise SystemExit("not a plain WAV file: " + path)
    return {"seconds": round(size / (rate * ch * bits // 8), 3), "sample_rate": rate, "bits": bits, "channels": ch, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def main():
    path = os.path.join(ROOT, "manifest.json"); m = json.load(open(path, encoding="utf-8")); write = "--write" in sys.argv; bad = []; n = 0
    if m["default"] not in [s["id"] for s in m["sets"]]: bad.append("default names no set")
    for s in m["sets"]:
        for event, files in s["sounds"].items():
            for kind, f in files.items():
                src = os.path.join(ROOT, f["path"]); now = facts(src); n += 1
                if write:
                    f.update(now)
                elif {k: f.get(k) for k in now} != now: bad.append(f["path"] + " differs from the manifest")
    if write:
        with open(path, "w", encoding="utf-8", newline="\n") as o: json.dump(m, o, indent=2, ensure_ascii=False); o.write("\n")
    print("\n".join(bad) if bad else "%d sound files %s" % (n, "written to the manifest" if write else "match"))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
