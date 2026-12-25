#!/usr/bin/env python3
"""A release: the version, the archives, the draft that is read back, and what the page says of the newest one.

    python3 tools/release.py --check [v1.0.0]                  the version, the notes and the tag belong together
    python3 tools/release.py --out build/release               the archives, SHA256SUMS and notes.md, in a new folder
    python3 tools/release.py --publish v1.0.0 --from <folder>  release.yml only: a draft, read back, then public
    python3 tools/release.py --newest [--write]                is release.json the newest public release?

The version stands in family.json and the notes in CHANGELOG.md, newest first. docs/making.md says how a release is made.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source"))
import whole     # noqa: E402
import strict     # noqa: E402
import linux_theme     # noqa: E402
import mac_sounds     # noqa: E402
import windows_scheme     # noqa: E402
from common import drift
from common.shell import ROOT, Refused, archive, commit_of, digest, facts, inside, slug

NUMBER = r"(?:0|[1-9]\d{0,5})"
VERSION = re.compile(rf"{NUMBER}\.{NUMBER}\.{NUMBER}", re.ASCII)
SUMS, NOTES = "SHA256SUMS", "notes.md"
HOSTS = ("https://api.github.com/", "https://uploads.github.com/")     # nobody else gets the token
US = "github-actions[bot]"     # who makes the drafts of release.yml


def order(version):
    return tuple(int(n) for n in version.split("."))


def entries(text):
    """[(version, date, text)] of CHANGELOG.md, newest first."""
    title, *parts = re.split(r"(?m)^## ", text)
    for line in "\n".join([title.partition("\n")[2], *(p.partition("\n")[2] for p in parts)]).splitlines():
        if re.match(r"\s*#{1,2}(?!#)", line):
            raise Refused(f"CHANGELOG.md: {line!r} is not of the form '## 1.0.0 (2026-12-24)'")
    if not parts:
        raise Refused("CHANGELOG.md has no entry")
    found = []
    for part in parts:
        head, _, body = part.partition("\n")
        said = re.fullmatch(rf"({VERSION.pattern}) \((\d{{4}}-\d\d-\d\d)\)", head, re.ASCII)
        if not said:
            raise Refused(f"CHANGELOG.md: '## {head}' is not of the form '## 1.0.0 (2026-12-24)'")
        version, date = said.groups()
        try:
            datetime.date.fromisoformat(date)
        except ValueError:
            raise Refused(f"CHANGELOG.md: {version} has no real date: {date}") from None
        if not body.strip():
            raise Refused(f"CHANGELOG.md: {version} says nothing")
        if found and order(version) >= order(found[-1][0]):
            raise Refused(f"CHANGELOG.md: {version} stands below {found[-1][0]} and is not older")
        found.append((version, date, body.strip()))
    return found


def current(root, tag=None):
    """(version, date, notes) of this commit."""
    said = facts(root)
    version = said.get("version") if isinstance(said, dict) else None
    if not isinstance(version, str) or not VERSION.fullmatch(version):
        raise Refused(f"family.json: the version {version!r} is not three numbers such as 1.0.0")
    newest = entries((root / "CHANGELOG.md").read_text(encoding="utf-8"))[0]
    if newest[0] != version:
        raise Refused(f"the newest entry of CHANGELOG.md is {newest[0]}, and family.json says {version}")
    if tag is not None and tag != f"v{version}":
        raise Refused(f"the tag {tag} is not v{version}, the version of family.json")
    return newest


def names(version, listed):
    """The archives a release has: {name: the sets in it}."""
    return {f"impossible-sounds-{version}.zip": listed["sets"]} | {f"impossible-sounds-{slug(s['id'])}-{version}.zip": [s] for s in listed["sets"]}


def contents(root):
    """(version, {name: bytes}) of every file of the release of this commit."""
    version, _, notes = current(root)
    looked = subprocess.run([sys.executable, root / "source/verify.py"], cwd=root, capture_output=True, text=True)
    if looked.returncode:
        raise Refused((looked.stdout + looked.stderr).strip()[-400:])
    systems = {}
    for made in (linux_theme, windows_scheme, mac_sounds):
        called, content = made.packed(root)
        made.look(called, content)
        systems[called] = content
    every = (root / "manifest.json").read_bytes()
    listed, files = json.loads(every), systems
    for name, sets in names(version, listed).items():
        inner = every if sets is listed["sets"] else (json.dumps(listed | {"default": sets[0]["id"], "sets": sets}, indent=2, ensure_ascii=False) + "\n").encode()
        paths = [f["path"] for s in sets for sound in s["sounds"].values() for f in sound.values()]
        files[name] = archive({"LICENSE.txt": (root / "LICENSE").read_bytes(), "manifest.json": inner} | {p: inside(root, p, "sounds").read_bytes() for p in paths})
    files[SUMS] = "".join(f"{digest(files[name])}  {name}\n" for name in sorted(files)).encode()
    files[NOTES] = (notes + "\n").encode()
    return version, files


def build(root, out):
    if os.path.lexists(out):
        raise Refused(f"{out} exists already; a release is built into a new folder")
    version, files = contents(root)
    out.parent.mkdir(parents=True, exist_ok=True)
    made = Path(tempfile.mkdtemp(prefix=".release-", dir=out.parent))
    try:
        for name, content in files.items():
            (made / name).write_bytes(content)
        made.chmod(0o755)
        made.rename(out)
    except BaseException:
        shutil.rmtree(made, ignore_errors=True)
        raise
    return version, files


class GitHub:
    """What a release needs of GitHub, each call once: a run that breaks off is started again as a whole."""

    def __init__(self, repository, token):
        self.home, self.token = f"https://api.github.com/repos/{repository}", token

    def ask(self, address, method="GET", data=None, kind="application/json", take="application/vnd.github+json"):
        address = self.home + address if address.startswith("/") else address
        if not address.startswith(HOSTS):
            raise Refused(f"GitHub sends to {address}, which does not get the token")
        call = urllib.request.Request(address, data=data, method=method,
                                      headers={"User-Agent": "impossible-release", "Accept": take, "Content-Type": kind})
        call.add_unredirected_header("Authorization", "Bearer " + self.token)     # a file comes from another host, which must not see it
        with urllib.request.urlopen(call, timeout=120) as answer:
            content = answer.read()
        return json.loads(content) if content and take != "application/octet-stream" else content

    def releases(self, tag):
        found, page = [], 1
        while True:
            some = self.ask(f"/releases?per_page=100&page={page}")
            found += [r for r in some if r["tag_name"] == tag]
            if len(some) < 100:
                return found
            page += 1

    def commit(self, tag):
        """The commit that the tag names now, or None."""
        try:
            there = self.ask(f"/git/ref/tags/{tag}")["object"]
            while there["type"] == "tag":
                there = self.ask(f"/git/tags/{there['sha']}")["object"]
        except urllib.error.HTTPError as error:
            if error.code == 404:
                error.close()
                return None
            raise
        return there["sha"]

    def draft(self, tag, title, notes):
        return self.ask("/releases", "POST", json.dumps({"tag_name": tag, "name": title, "body": notes, "draft": True}).encode())

    def add(self, release, name, content):
        self.ask(release["upload_url"].partition("{")[0] + f"?name={name}", "POST", content, "application/octet-stream")

    def read(self, release):
        """The release as GitHub has it now, and [(name, content)] of its files."""
        now = self.ask(f"/releases/{release['id']}")
        files, page = [], 1
        while True:
            some = self.ask(f"/releases/{release['id']}/assets?per_page=100&page={page}")
            files += [(a["name"], self.ask(a["url"], take="application/octet-stream")) for a in some]
            if len(some) < 100:
                return now, files
            page += 1

    def remove(self, release):
        self.ask(f"/releases/{release['id']}", "DELETE")

    def open(self, release):
        # "legacy": GitHub calls the highest version the latest, so a release of an older one never becomes it
        self.ask(f"/releases/{release['id']}", "PATCH", json.dumps({"draft": False, "make_latest": "legacy"}).encode())


def same(hub, release, title, notes, wanted):
    """Refuses unless GitHub gives back what was built; the release as GitHub has it."""
    now, files = hub.read(release)
    got = dict(files)
    faults = [f"{n} is missing" for n in sorted(wanted.keys() - got.keys())] + [f"{n} is not a file of this release" for n in sorted(got.keys() - wanted.keys())]
    faults += [f"{n} is there twice" for n in sorted(got) if sum(name == n for name, _ in files) > 1]
    faults += [f"{n} came back changed" for n in sorted(wanted.keys() & got.keys()) if got[n] != wanted[n]]
    faults += [f"the {what} came back changed" for what, a, b in (("title", now["name"], title), ("text", (now["body"] or "").replace("\r\n", "\n").strip(), notes.strip())) if a != b]
    if faults:
        raise Refused("; ".join(faults))
    return now


def publish(root, tag, folder, hub, commit):
    version, _, notes = current(root, tag)
    title = f"Impossible Sounds {version}"
    built = {p.name: p.read_bytes() for p in folder.iterdir()}
    if built != contents(root)[1]:
        raise Refused(f"{folder} is not what --out makes of this commit")
    del built[NOTES]     # it is the text of the release

    def still():
        there = hub.commit(tag)
        if there != commit:
            raise Refused(f"the tag {tag} names {there or 'nothing'}, and {commit} was tested and built")

    still()
    there = hub.releases(tag)
    public, drafts = [r for r in there if not r["draft"]], [r for r in there if r["draft"]]
    if public:
        same(hub, public[0], title, notes, built)
        return f"{title} is public already, and is what was built: {public[0]['html_url']}"
    strange = [r["author"]["login"] for r in drafts if r["author"]["login"] != US]
    if strange:
        raise Refused(f"{', '.join(strange)} has a draft of {tag}; look at it and take it away first")
    for old in drafts:
        hub.remove(old)
    new = hub.draft(tag, title, notes)
    for name in sorted(built):
        hub.add(new, name, built[name])
    same(hub, new, title, notes, built)
    still()
    hub.open(new)
    now = same(hub, new, title, notes, built)
    if now["draft"]:
        raise Refused(f"{title} is still a draft")
    still()     # moved in this very moment: the release is public, and the run says so in red
    return f"{title} is public: {now['html_url']}"


def here(root):
    """The commit of this folder, when its files are the ones of that commit."""
    changed = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=root, capture_output=True, text=True, check=True).stdout
    if changed:
        raise Refused(f"these files are not the ones of the commit: {changed.strip()[:200]}")
    return commit_of(root)


def one(release):
    """(number, tag, is it a trial, when) of a release; a draft has no time. Raises when it is not whole."""
    number, tag, date = release["id"], release["tag_name"], release["published_at"]
    if type(number) is not int or type(release["draft"]) is not bool or type(release["prerelease"]) is not bool or type(tag) is not str or not tag:
        raise ValueError
    if release["draft"] and date is None:
        return number, tag, release["prerelease"], None
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", date, re.ASCII):
        raise ValueError
    day = datetime.datetime.strptime(date, "%Y-%m-%dT%H:%M:%SZ").date().isoformat()
    return number, tag, release["prerelease"], None if release["draft"] else day     # one that was public and is a draft again may keep its time


def newest(repository):
    """What release.json has to say: {} before the first release. Raises Unreachable when nobody can say, also when one entry is not whole."""
    found, last = [], None
    try:
        for page in range(1, 101):
            address = f"https://api.github.com/repos/{repository}/releases?per_page=100&page={page}"
            said = strict.read(drift.get(address) or b"")
            if not isinstance(said, list) or said and said == last:     # the same page again: the list has no end
                raise ValueError
            found, last = found + [one(release) for release in said], said
            if len(said) < 100:
                break
        else:
            raise ValueError
        found = set(found)     # the pages move while they are read, so the same one may come twice
        out = [(tag, trial, date) for _, tag, trial, date in found if date]
        if len({number for number, *_ in found}) != len(found) or len({tag for tag, *_ in out}) != len(out):     # one release or one tag that is two things
            raise ValueError
    except (ValueError, TypeError, KeyError, IndexError) as error:
        raise drift.Unreachable(f"{address}: a broken answer ({type(error).__name__})") from None
    versions = [(tag[1:], date) for tag, trial, date in out if not trial and tag[0] == "v" and VERSION.fullmatch(tag[1:])]
    if not versions:
        return {}
    version, date = max(versions, key=lambda version: order(version[0]))
    return {"version": version, "date": date, "address": f"https://github.com/{repository}/releases/tag/v{version}"}


def known_of(place):
    """What release.json says: {} when it is not there, says nothing or is damaged, and is then written anew."""
    try:
        said = json.loads(place.read_bytes())
        return said if VERSION.fullmatch(said["version"]) else {}
    except (FileNotFoundError, ValueError, TypeError, KeyError):
        return {}


def renew(root, write):
    place = root / "release.json"
    try:
        known = known_of(place)
        want = newest(facts(root)["repository"])
        if known and (not want or order(want["version"]) < order(known["version"])):     # a public release does not go away by itself, so such a list is not whole
            raise drift.Unreachable(f"GitHub lists {want.get('version', 'no release')} as the newest, and {known['version']} was public already")
    except drift.Unreachable as error:
        print(f"nobody can say now which release is the newest: {error}")
        return os.EX_TEMPFAIL     # the row is unreachable then, and release.json stays
    text = json.dumps(want, indent=2) + "\n"
    if place.exists() and place.read_bytes() == text.encode():
        return 0
    if not write:
        print(f"release.json is not the newest release, {want.get('version', 'none')}: python3 tools/release.py --newest --write")
        return 1
    whole.write(place, text)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    one = parser.add_mutually_exclusive_group(required=True)
    one.add_argument("--check", nargs="?", const="", metavar="TAG")
    one.add_argument("--out", type=Path)
    one.add_argument("--publish", metavar="TAG")
    one.add_argument("--newest", action="store_true")
    parser.add_argument("--from", type=Path, dest="folder")
    parser.add_argument("--write", action="store_true")
    asked = parser.parse_args()
    if (asked.folder is None) != (asked.publish is None) or asked.write and not asked.newest:
        parser.error("--publish goes with --from, and --write with --newest")
    try:
        if asked.newest:
            return renew(ROOT, asked.write)
        if asked.out:
            version, files = build(ROOT, asked.out)
            print(f"{version}: {len(files)} files in {asked.out}")
        elif asked.publish:
            if not os.environ.get("GH_TOKEN"):
                raise Refused("GH_TOKEN is not set; release.yml publishes, not a computer")
            print(publish(ROOT, asked.publish, asked.folder, GitHub(facts()["repository"], os.environ["GH_TOKEN"]), here(ROOT)))
        else:
            print(current(ROOT, asked.check or None)[0])
    except (Refused, OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        print(f"release: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
