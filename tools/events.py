#!/usr/bin/env python3
"""The map of the events of a desktop: events.json, and the tables that are made from it in docs/events.md and, for the sounds of manifest.json, in docs/use.md.

    python3 tools/events.py            is the map whole, and do the pages say what it says?
    python3 tools/events.py --write    write the tables

Every name in tests/names/ stands in one row. An event is playable (its sound is in manifest.json), planned (its sound is being made) or silent (with the reason).
A silent one that is "left" belongs to somebody else, such as a call: a theme or a scheme leaves the sound of the system there and never switches it off.
A map that is not whole is never written into the page.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
import whole     # noqa: E402

NAMES = {"windows": "windows-11.txt", "linux": "freedesktop-0.2.txt"}
KEY = re.compile(r"[a-z]+(?:-[a-z]+)*")


def constant(sound):
    """The name of a sound in Impossible OS."""
    return "SOUND_" + sound.upper().replace("-", "_")


def faults(root):
    """(what is wrong with the map, the map, the sounds that exist)"""
    mapped, listed = (json.loads((root / f).read_bytes()) for f in ("events.json", "manifest.json"))
    made, planned, rows = listed["events"], mapped["planned"], mapped["events"]
    wrong = [f"{s} is in manifest.json and still planned" for s in planned if s in made]
    wrong += [f"{s} is planned twice" for s in sorted({s for s in planned if planned.count(s) > 1})]
    sounds = [*made, *(s for s in planned if s not in made)]
    wrong += [f"{s!r} is no name for a sound" for s in planned if not KEY.fullmatch(s)]
    plain = lambda text: isinstance(text, str) and text.strip() == text != "" and not set("|\r\n") & set(text)     # fits into one row of a table
    seen = {"event": set(), "windows": set(), "linux": set()}
    for row in rows:
        key, says = row.get("event"), lambda word: plain(row.get(word))
        if not isinstance(key, str) or not KEY.fullmatch(key):
            wrong.append(f"{key!r} is no key for an event")
        elif key in seen["event"]:
            wrong.append(f"{key} is there twice")
        seen["event"].add(key)
        if not says("means"):
            wrong.append(f"{key} does not say what it means")
        if ("sound" in row) == ("silent" in row) or not (says("sound") or says("silent")):
            wrong.append(f"{key} needs a sound or the reason why it is silent, and not both")
        elif "left" in row and (row["left"] is not True or "sound" in row):
            wrong.append(f"{key} is left to somebody else, so it has no sound, and it says true")
        elif "sound" in row and row["sound"] not in sounds:
            wrong.append(f"{key} gets {row['sound']}, which is neither in manifest.json nor planned")
        for system in ("windows", "linux"):
            for name in row.get(system, [None]):
                if name is None or name in seen[system]:
                    wrong.append(f"{key} has no list for {system}" if name is None else f"{name} of {system} is there twice")
                seen[system].add(name)
    for system, file in NAMES.items():
        want = set((root / "tests/names" / file).read_text(encoding="utf-8").splitlines()[1:])
        wrong += [f"{n} of {system} has no event" for n in sorted(want - seen[system])] + [f"{n} is no name of {system}" for n in sorted(seen[system] - want - {None})]
    wrong += [f"{r.get('event')} is an event that no other system has a name for" for r in rows if not r.get("windows") and not r.get("linux")]
    wrong += [f"{s} is called {n} in manifest.json, has to be {constant(s)}" for s, n in made.items() if n != constant(s)]
    wrong += [f"{s} has no use" if not mapped["uses"].get(s) else f"the use of {s} is not one plain line" for s in made if not plain(mapped["uses"].get(s))] + [f"{s} has a use and is not in manifest.json" for s in mapped["uses"] if s not in made]
    wrong += [f"no event has the sound {s}" for s in sounds if s not in {r.get("sound") for r in rows}]
    return wrong, mapped, made


def tables(mapped, made):
    """{name: Markdown} of the made parts of the page: a table where the rows are short, a list where they are long."""
    called = lambda r: "; ".join(f"{name} " + ", ".join(f"`{n.removeprefix('.Default/')}`" for n in r[key]) for name, key in (("Windows", "windows"), ("Linux", "linux")) if r[key])
    return {
        "heard": "\n".join(["| Event | When | Sound |", "| --- | --- | --- |", *(f"| `{r['event']}` | {r['means']} | `{r['sound']}`{'' if r['sound'] in made else ', not made yet'} |" for r in mapped["events"] if "sound" in r)]),
        "silent": "\n".join(f"- `{r['event']}`: {r['means']}. {r['silent']}{' Left to the system.' if r.get('left') else ''}" for r in mapped["events"] if "silent" in r),
        "names": "\n".join(f"- `{r['event']}`: {called(r)}" for r in mapped["events"]),
    }


def files(mapped, made):
    """The same for docs/use.md: each file with its name in Impossible OS and its use."""
    return {"files": "\n".join(["| File | Name in Impossible OS | Plays when |", "| --- | --- | --- |", *(f"| `{s}.wav` | `{name}` | {mapped['uses'][s]} |" for s, name in made.items())])}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    parser.add_argument("--write", action="store_true")
    write, pages = parser.parse_args().write, []
    try:
        wrong, mapped, made = faults(ROOT)
        for file, parts in () if wrong else (("docs/events.md", tables(mapped, made)), ("docs/use.md", files(mapped, made))):
            old = new = (ROOT / file).read_text(encoding="utf-8")
            for name, table in parts.items():
                new, places = re.subn(rf"(<!-- made:{name} -->\n).*?(<!-- /made:{name} -->)", lambda m: m[1] + table + "\n" + m[2], new, flags=re.S)
                if places != 1:
                    wrong.append(f"{file} has {places} places for {name}")
            if new != old:
                pages.append((file, new))
        for file, new in () if wrong else pages:     # only when every page is right
            if write:
                whole.write(ROOT / file, new)
            else:
                wrong.append(f"{file} is out of date: python3 tools/events.py --write")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        wrong = [f"events.json, manifest.json or a page is not whole: {type(error).__name__} {error}"]
    print("\n".join(wrong) or f"{len(mapped['events'])} events, {sum('sound' in r for r in mapped['events'])} with a sound")
    return int(bool(wrong))


if __name__ == "__main__":
    sys.exit(main())
