#!/usr/bin/env python3
"""sounds.impossibleos.co, built whole from sounds/, manifest.json, docs/ and site/: python3 tools/website.py --out build/site"""
import json
import sys
from html import escape

from common.shell import Refused, archive, digest, inside, main, slug

# in the manifest: (folder of the files, name in the ZIP, title, format)
QUALITY = {"master": ("masters", "full", "High quality", "48 kHz, 24-bit, stereo"), "os": ("os-format", "os", "OS format", "22,050 Hz, 16-bit, mono")}


def build(site):
    root, own = site.root, site.root / "site"
    listed = json.loads((root / "manifest.json").read_bytes())
    licence = (root / "LICENSE").read_bytes()
    now = json.loads((root / "release.json").read_bytes())     # {} before the first release
    whole, cards = {"LICENSE.txt": licence, "manifest.json": (root / "manifest.json").read_bytes()}, []
    if listed["default"] not in [slug(s["id"]) for s in listed["sets"]]:
        raise Refused("manifest.json: the default is not a set")
    for a_set in listed["sets"]:
        links = []
        for kind, (folder, short, name, format_) in QUALITY.items():
            taken = {}
            for event, files in a_set["sounds"].items():
                if files[kind]["path"] != f"sounds/{a_set['id']}/{folder}/{slug(event)}.wav":
                    raise Refused(f"{files[kind]['path']} is not the place of {a_set['id']} {event}")
                sound = inside(root, files[kind]["path"], f"sounds/{a_set['id']}").read_bytes()
                if digest(sound) != files[kind]["sha256"]:
                    raise Refused(f"{files[kind]['path']} is not the sound of manifest.json")
                site.add(files[kind]["path"], sound)
                taken[f"{event}.wav"] = whole[files[kind]["path"]] = sound
            path = f"download/{a_set['id']}-{short}.zip"
            site.add(path, archive(taken | {"LICENSE.txt": licence}))
            links.append(f'<a href="/{path}" download>{name}<small>{format_}, {len(site.files[path]) / 1e6:.1f} MB</small></a>')
        cards.append(f'<div data-s="{a_set["id"]}"><h3>{escape(a_set["title"])}</h3>{"".join(links)}</div>')
    site.add("download/impossible-sounds.zip", archive(whole))
    title = next(s["title"] for s in listed["sets"] if s["id"] == listed["default"])
    take = ('<section class="band" id="take" style="padding-top:0"><h2>Take the sounds</h2><p class="soft">' + ("Six" if len(listed["events"]) == 6 else str(len(listed["events"]))) + ' WAV files in each ZIP. Use them anywhere, also in a product you sell, and name Impossible Sounds as the source.</p>'
            f'<div class="take">{"".join(cards)}</div><p><a href="/download/impossible-sounds.zip" download>All {len(whole) - 2} files in one ZIP</a> ({len(site.files["download/impossible-sounds.zip"]) / 1e6:.0f} MB) '
            'and <a href="/docs/use/">how to use them</a>.</p>'
            + (f'<p id="release">To name a version that never changes, take <a href="{escape(now["address"])}">version {escape(now["version"])}</a> of <time>{escape(now["date"])}</time>, with checksums.</p>' if now else "") + '</section>')
    for name in ("sounds.css", "sounds.js", "pictures.js", "logo.svg", "silk-light.jpg", "silk-dark.jpg", "fonts/Indium-Regular.woff2", "fonts/Indium-SemiBold.woff2"):
        site.add(name, (own / name).read_bytes())
    site.add("fonts/OFL-indium.txt", (own / "fonts/OFL.txt").read_bytes())
    site.add("manifest.json", (root / "manifest.json").read_bytes())
    site.add("LICENSE.txt", licence)
    scripts = "".join(f'<script src="{site.stamp(name)}"{more}></script>\n' for name, more in (("pictures.js", ""), ("sounds.js", f' data-default="{listed["default"]}"')))
    site.page("", "Impossible Sounds: the system sounds of Impossible OS", "Hear and compare three complete sets of system sounds: startup, shutdown, notification, error, Recycle Bin and click. Free to download and to use.",
              (own / "index.html").read_text().replace("{{take}}", take).replace("{{default}}", escape(title)) + scripts, head=f'<link rel="stylesheet" href="{site.stamp("sounds.css")}">\n', here="/")


if __name__ == "__main__":
    sys.exit(main(build, __doc__))
