#!/usr/bin/env python3
"""sounds.impossibleos.co, built whole from sounds/, manifest.json, docs/ and site/: python3 tools/website.py --out build/site

The words of the sounds are in site/words.json, and every page gets them from here: as text, and as a list for the player.
"""
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from html import escape

from common.shell import Refused, archive, compact, digest, embed, inside, main, slug

# in the manifest: (folder of the files, name in the ZIP, title, format)
QUALITY = {"master": ("masters", "full", "High quality", "48 kHz, 24-bit, stereo"), "os": ("os-format", "os", "OS format", "22,050 Hz, 16-bit, mono")}

WORDS, PICTURES = "site/words.json", "site/pictures.js"
PLAY = '<svg class="on" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1l10 6-10 6z"/></svg>'
ROUND = ("alarm",)     # goes on until it is stopped; the same as in source/check.py
STOP = '<svg class="off" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2h10v10H2z"/></svg>'


def once(pairs):
    names = [name for name, _ in pairs]
    if twice := {name for name in names if names.count(name) > 1}:
        raise ValueError(f"{sorted(twice)[0]} is there twice")
    return dict(pairs)


def words(root, listed):
    """site/words.json, whole and for exactly the sounds and sets of the manifest: (sets, groups, {event: its words})."""
    try:
        told = json.loads((root / WORDS).read_text(encoding="utf-8"), object_pairs_hook=once)
    except ValueError as error:
        raise Refused(f"{WORDS}: {error}") from None

    def shape(value, place, **kinds):
        for name, kind in kinds.items():
            if not isinstance(value, dict) or name not in value:
                raise Refused(f"{WORDS}: {place} has no {name}")
            if not isinstance(value[name], kind) or not value[name] or kind is str and not value[name].strip():
                raise Refused(f"{WORDS}: {name} of {place} is empty or of the wrong kind")
        if more := set(value) - set(kinds):
            raise Refused(f"{WORDS}: {place} has {sorted(more)[0]}, which nothing reads")

    shape(told, "the file", sets=list, groups=list, all=list)
    ids, events, groups = [s["id"] for s in listed["sets"]], {}, []
    for a_set in told["sets"]:
        shape(a_set, "a set", id=str, idea=str)
    if sorted(s["id"] for s in told["sets"]) != sorted(ids):
        raise Refused(f"{WORDS}: sets are not {', '.join(ids)}, each once")
    for group in told["groups"]:
        shape(group, "a group", id=str, name=str, events=dict)
        if slug(group["id"]) in groups:
            raise Refused(f"{WORDS}: the group {group['id']} is there twice")
        groups.append(group["id"])
        for event, own in group["events"].items():
            if event in events:
                raise Refused(f"{WORDS}: {event} stands in two groups")
            if event not in listed["events"]:
                raise Refused(f"{WORDS}: {event} is not a sound of manifest.json")
            shape(own, event, name=str, use=str, says=dict)
            shape(own["says"], f"says of {event}", **dict.fromkeys(ids, str))
            events[event] = own
    if missing := [e for e in listed["events"] if e not in events]:
        raise Refused(f"{WORDS}: {missing[0]} has no group and no words")
    if len(told["all"]) != 6 or sorted(map(str, told["all"])) != sorted(told["groups"][0]["events"]):
        raise Refused(f"{WORDS}: all has not the six sounds of the group {told['groups'][0]['id']}, each once, in the order in which they play in a row")
    return told["sets"], told["groups"], events, told["all"]


def pictures(root, listed):
    """{set: {event: its picture}} of site/pictures.js, each drawn from the master of the manifest."""
    found = re.search(r"window\.PICTURES=(\{.*\});?\s*$", (root / PICTURES).read_text(encoding="utf-8"), re.S)
    try:
        drawn = json.loads(found[1] if found else "")
        drawn = {a_set: {event: picture | {} for event, picture in own.items()} for a_set, own in drawn.items()}
    except (ValueError, AttributeError, TypeError):
        raise Refused(f"{PICTURES} is not a whole list of pictures; run tools/pictures.py --write") from None
    for a_set in listed["sets"]:
        for event, files in a_set["sounds"].items():
            if drawn.get(a_set["id"], {}).get(event, {}).get("of") != files["master"]["sha256"][:16]:
                raise Refused(f"{PICTURES}: the picture of {a_set['id']} {event} is not that of its sound; run tools/pictures.py --write")
    return drawn


class Page:
    """The pieces that the first page and the pages of the sets are put together from."""

    def __init__(self, listed, told, drawn):
        self.sets, self.groups, self.events, self.all = told
        self.default, self.drawn = listed["default"], drawn
        self.title = {s["id"]: s["title"] for s in listed["sets"]}
        self.idea = {s["id"]: s["idea"] for s in self.sets}

    def long(self, a_set, event):
        return f"{Decimal(str(self.drawn[a_set][event]['d'])).quantize(Decimal('0.1'), ROUND_HALF_UP)} s"

    def key(self, a_set, event, kind):
        return f'<button class="{kind}" data-s="{a_set}" data-e="{event}" aria-pressed="false" aria-label="Play {escape(self.events[event]["name"])}, {escape(self.title[a_set])}">'

    def picture(self, a_set, event, alone=False):
        """The picture that plays the sound. One that stands alone, without the name of the sound beside it, says it."""
        name = f'{escape(self.events[event]["name"])}, ' if alone else ""
        return f'{self.key(a_set, event, "pic")}<canvas></canvas><span>{PLAY}{STOP}<i style="font-style:normal">{name}{self.long(a_set, event)}</i></span></button>'

    def row(self, a_set, event):
        return (f'{self.key(a_set, event, "row")}{PLAY}{STOP}'
                f'<span>{escape(self.events[event]["name"])}</span><small>{self.long(a_set, event)}</small></button>')

    def head(self, a_set, tag):
        return f'<{tag}>{escape(self.title[a_set])}{"<i>Default</i>" if a_set == self.default else ""}</{tag}>'

    def all_six(self, a_set):
        return f'<button class="big" data-all="{a_set}" aria-label="Play all six in a row: {escape(self.title[a_set])}">Play all six in a row</button>'

    def card(self, a_set):
        six = list(self.groups[0]["events"])
        rows = "".join(f"<li>{self.row(a_set, event)}</li>" for event in six[1:])
        return (f'<article class="set" id="{a_set}/{six[0]}" data-s="{a_set}">{self.picture(a_set, six[0], alone=True)}{self.head(a_set, "h2")}<p>{escape(self.idea[a_set])}</p>{self.all_six(a_set)}'
                f'<ul class="more" aria-label="The other five sounds of {escape(self.title[a_set])}">{rows}</ul></article>')

    def compare(self, event, title=None):
        own = self.events[event]
        return (f'<div><div><h3>{escape(title or own["name"])}</h3><p class="soft">{escape(own["use"])}</p></div>'
                f'<button class="line" data-row="{event}" aria-label="Compare all three: {escape(own["name"])}">Compare all three</button></div>')

    def over_three(self, event):
        cells = "".join(f'<div class="cell" id="{s["id"]}/{event}" data-s="{s["id"]}">{self.picture(s["id"], event)}<p><b>{escape(self.title[s["id"]])}</b>{escape(self.events[event]["says"][s["id"]])}</p></div>' for s in self.sets)
        return f'<div class="ev">{self.compare(event)}{cells}</div>'

    def six_over_three(self):
        first, *more = self.groups[0]["events"]
        return "".join(map(self.over_three, more)) + f'<div class="ev" style="border:0;padding-bottom:0">{self.compare(first, self.events[first]["name"] + ", side by side")}</div>'

    def more_groups(self):
        """The other groups, closed: a line with the names of its sounds, and behind it the rows that the six have."""
        keys = '<p class="soft keys">On a sound, the keys 1, 2 and 3 play it in the first, second and third set.</p>'
        count = sum(len(g["events"]) for g in self.groups[1:])
        return f'<h2>{count} more sounds in every set</h2>' + "".join(f'<details class="group" id="{g["id"]}"><summary><h3>{escape(g["name"])}</h3><span class="soft">{escape(", ".join(own["name"] for own in g["events"].values()))}</span></summary>{keys}{"".join(map(self.over_three, g["events"]))}</details>'
                       for g in self.groups[1:])

    def of_one(self, a_set):
        """All sounds of one set in their groups, each with its use, its picture and its sentence."""
        out = []
        for g in self.groups:
            cells = "".join(f'<div class="cell one" id="{event}" data-s="{a_set}">{self.picture(a_set, event)}<div><h3>{escape(own["name"])}</h3><p>{escape(own["use"])}</p><p class="says">{escape(own["says"][a_set])}</p>'
                            f'<a href="/#{a_set}/{event}" aria-label="Beside the other two: {escape(own["name"])}">Beside the other two</a></div></div>' for event, own in g["events"].items())
            out.append(f'<section class="ones" aria-labelledby="g-{g["id"]}"><h2 id="g-{g["id"]}">{escape(g["name"])}</h2><div class="cells">{cells}</div></section>')
        return "".join(out)

    def player(self, site, one=None):
        """The list that site/sounds.js reads, and the script."""
        names = {event: {"name": own["name"], "in": g["id"]} | ({"round": True} if event in ROUND else {}) for g in self.groups for event, own in g["events"].items()}
        files = {s["id"]: {g["id"]: site.stamp(f"pictures/{s['id']}-{g['id']}.json") for g in self.groups} for s in self.sets if one in (None, s["id"])}
        told = {"sets": {s["id"]: self.title[s["id"]] for s in self.sets if one in (None, s["id"])}, "events": names, "all": self.all, "pictures": files, "one": one}
        return f'<script type="application/json" id="words">{embed(told)}</script>\n<script src="{site.stamp("sounds.js")}"></script>\n'


def build(site):
    root, own = site.root, site.root / "site"
    listed = json.loads((root / "manifest.json").read_bytes())
    licence = (root / "LICENSE").read_bytes()
    now = json.loads((root / "release.json").read_bytes())     # {} before the first release
    page = Page(listed, words(root, listed), pictures(root, listed))
    whole, cards = {"LICENSE.txt": licence, "manifest.json": (root / "manifest.json").read_bytes()}, []
    taking = {}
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
        cards.append(f'<div data-s="{a_set["id"]}"><h3>{escape(a_set["title"])}</h3>{"".join(links)}<a href="/sets/{a_set["id"]}/">Every sound of {escape(a_set["title"])}</a></div>')
        taking[a_set["id"]] = "".join(links)
    site.add("download/impossible-sounds.zip", archive(whole))
    title = next(s["title"] for s in listed["sets"] if s["id"] == listed["default"])
    take = ('<section class="band" id="take" style="padding-top:0"><h2>Take the sounds</h2><p class="soft">' + ("Six" if len(listed["events"]) == 6 else str(len(listed["events"]))) + ' WAV files in each ZIP. Use them anywhere, also in a product you sell, and name Impossible Sounds as the source.</p>'
            f'<div class="take">{"".join(cards)}</div><p><a href="/download/impossible-sounds.zip" download>All {len(whole) - 2} files in one ZIP</a> ({len(site.files["download/impossible-sounds.zip"]) / 1e6:.0f} MB) '
            'and <a href="/docs/use/">how to use them</a>.</p>'
            + (f'<p id="release">To name a version that never changes, take <a href="{escape(now["address"])}">version {escape(now["version"])}</a> of <time>{escape(now["date"])}</time>, with checksums.</p>' if now else "") + '</section>')
    for name in ("sounds.css", "sounds.js", "logo.svg", "silk-light.jpg", "silk-dark.jpg", "fonts/Indium-Regular.woff2", "fonts/Indium-SemiBold.woff2"):
        site.add(name, (own / name).read_bytes())
    for a_set in page.title:
        for group in page.groups:
            site.add(f"pictures/{a_set}-{group['id']}.json", compact({event: page.drawn[a_set][event] for event in group["events"]}))
    site.add("fonts/OFL-indium.txt", (own / "fonts/OFL.txt").read_bytes())
    site.add("manifest.json", (root / "manifest.json").read_bytes())
    site.add("LICENSE.txt", licence)
    look, count = f'<link rel="stylesheet" href="{site.stamp("sounds.css")}">\n', len(page.events)

    def fill(source, **parts):
        """A page of site/ with its places filled, and none left over."""
        text = (own / source).read_text()
        if set(re.findall(r"\{\{(\w+)\}\}", text)) != set(parts):
            raise Refused(f"site/{source}: its places are not {', '.join(sorted(parts))}")
        text = re.sub(r"\{\{(\w+)\}\}", lambda m: parts[m[1]], text)
        ids = [*re.findall(r'(?<=\sid=")[^"]+', text), "words"]     # and that of the list for the player, which follows
        if twice := next((i for i in ids if ids.count(i) > 1), None):
            raise Refused(f"{WORDS}: the id {twice} is there twice on the page of site/{source}")
        return text

    hear = "Tap any picture to hear it."
    site.page("", "Impossible Sounds: the system sounds of Impossible OS", "Hear and compare three complete sets of system sounds: startup, shutdown, notification, error, Recycle Bin and click. Free to download and to use.",
              fill("index.html", default=escape(title), sets="".join(page.card(s["id"]) for s in page.sets), bar=fill("bar.html", say=f"{hear} The picture is the sound itself, low notes at the bottom."), events=page.six_over_three(), groups=page.more_groups(), take=take) + page.player(site), head=look, here="/")
    for a_set in page.title:
        name, others = page.title[a_set], [s["id"] for s in page.sets if s["id"] != a_set]
        site.page(f"sets/{a_set}/", f"{name}: {count} system sounds, free to use", f"Hear and download the {count} sounds of {name}, a set of Impossible Sounds: startup, messages, devices, battery, alarm and more. Free to use.",
                  fill("set.html", id=a_set, head=page.head(a_set, "h1"), name=escape(name), idea=escape(page.idea[a_set]), picture=page.picture(a_set, next(iter(page.groups[0]["events"])), alone=True), six=page.all_six(a_set), bar=fill("bar.html", say=f"{hear} Then you can take it as a WAV, or all {count} below."), sounds=page.of_one(a_set), count=str(count), take=taking[a_set],
                       others="".join(f'<li><a href="/sets/{other}/">{escape(page.title[other])}</a><span>{escape(page.idea[other])}</span></li>' for other in others)) + page.player(site, a_set), head=look)


if __name__ == "__main__":
    sys.exit(main(build, __doc__))
