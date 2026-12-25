"""tools/release.py with an invented GitHub: nothing becomes public that is not what was built from the tested commit."""
import datetime
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zlib
import urllib.error
import warnings
import zipfile
from pathlib import Path, PurePosixPath
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import linux_theme
import mac_sounds
import release
import windows_scheme
from common import drift
from common.shell import Refused, digest

LISTED = json.loads((ROOT / "manifest.json").read_bytes())
HERE, OTHER, ADDRESS = "a" * 40, "b" * 40, "https://github.com/rizonesoft/ImpossibleSounds/releases/tag/v1.0.0"
NOTES = "## 1.10.0 (2027-01-31)\n\nMore.\n\n## 1.9.0 (2027-01-30)\n\nLess.\n\n## 1.0.0 (2026-12-24)\n\nFirst.\n"


class Folder(unittest.TestCase):
    def setUp(self):
        there = tempfile.TemporaryDirectory()
        self.addCleanup(there.cleanup)
        self.root = Path(there.name)

    def say(self, version="1.10.0", notes=NOTES):
        (self.root / "family.json").write_text(json.dumps({"version": version, "repository": "rizonesoft/ImpossibleSounds"}))
        (self.root / "CHANGELOG.md").write_text(notes)


class Version(Folder):
    def test_version_notes_and_tag_belong_together(self):
        self.say()
        self.assertEqual(release.current(self.root), ("1.10.0", "2027-01-31", "More."))
        self.assertEqual(release.current(self.root, "v1.10.0")[0], "1.10.0")
        self.assertEqual([e[0] for e in release.entries(NOTES)], ["1.10.0", "1.9.0", "1.0.0"])

    def test_what_does_not_fit_is_named(self):
        for version in (None, 1, "1.0", "1.0.0-rc1", "01.0.0", "1.0.0\n", "../1.0.0", "1.0.0.0", "\u0661.0.0"):
            self.say(version)
            self.assertRaisesRegex(Refused, "is not three numbers", release.current, self.root)
        for tag in ("1.10.0", "v1.9.0", "v1.10.0 ", "V1.10.0", "v1.10"):
            self.say()
            self.assertRaisesRegex(Refused, "the tag .* is not v1.10.0", release.current, self.root, tag)
        cases = (("# Nothing\n", "has no entry"), (NOTES.replace("1.10.0", "1.11.0"), "the newest entry of CHANGELOG.md is 1.11.0"),
                 (NOTES.replace("First.", ""), "1.0.0 says nothing"), (NOTES.replace("2026-12-24", "2026-02-30"), "1.0.0 has no real date"),
                 (NOTES.replace("1.0.0 (", "1.0 ("), "is not of the form"), (NOTES.replace("(2026-12-24)", "2026-12-24"), "is not of the form"),
                 (NOTES.replace("## 1.0.0", "  ## 1.0.0"), "is not of the form"), (NOTES.replace("## 1.0.0", "# 1.0.0"), "is not of the form"),
                 ("# What changed\n\n ## 1.11.0 (2027-02-01)\n\nNew.\n\n" + NOTES, "is not of the form"), (NOTES.replace("## 1.9.0", "##1.9.0"), "is not of the form"),
                 (NOTES.replace("1.0.0", "1.9.0"), "1.9.0 stands below 1.9.0"), (NOTES.replace("1.0.0", "1.9.1"), "1.9.1 stands below 1.9.0"))
        for notes, what in cases:
            self.say(notes=notes)
            self.assertRaisesRegex(Refused, what, release.current, self.root)

    def test_the_command_ends_with_a_sentence(self):
        for name, content in (("family.json", "{"), ("family.json", "[]"), ("CHANGELOG.md", None)):
            self.say()
            (self.root / name).unlink() if content is None else (self.root / name).write_text(content)
            with mock.patch.object(release, "ROOT", self.root), mock.patch.object(sys, "argv", ["release.py", "--check", "v1.10.0"]), mock.patch("sys.stderr", io.StringIO()) as said:
                self.assertEqual(release.main(), 1)
            self.assertRegex(said.getvalue(), r"\Arelease: .+\n\Z")

    def test_this_repository_can_be_released(self):
        version, date, _ = release.current(ROOT)
        self.assertLessEqual(datetime.date.fromisoformat(date), datetime.date.today() + datetime.timedelta(1))
        self.assertEqual(release.current(ROOT, f"v{version}")[0], version)


class Archives(Folder):
    def test_each_archive_is_complete_and_the_same_every_time(self):
        with self.subTest("built twice"):
            version, _ = release.build(ROOT, self.root / "one")
            release.build(ROOT, self.root / "two")
            one, two = ({p.name: p.read_bytes() for p in (self.root / f).iterdir()} for f in ("one", "two"))
            self.assertEqual(one, two)
        sets = [s["id"] for s in LISTED["sets"]]
        zips = {f"impossible-sounds-{version}.zip": sets} | {f"impossible-sounds-{s}-{version}.zip": [s] for s in sets}
        systems = {f"impossible-sounds-linux-{version}.tar.gz", f"impossible-sounds-windows-{version}.zip", f"impossible-sounds-mac-{version}.zip"}     # what is in them: test_linux.py, test_windows.py, test_mac.py
        self.assertEqual(one.keys(), zips.keys() | systems | {"SHA256SUMS", "notes.md"})
        self.assertEqual(one["SHA256SUMS"].decode().splitlines(), [f"{digest(one[n])}  {n}" for n in sorted({*systems, *zips})])
        for name, inside in zips.items():
            with zipfile.ZipFile(io.BytesIO(one[name])) as opened:
                held = {n: opened.read(n) for n in opened.namelist()}
                self.assertEqual(len(held), len(opened.namelist()))
            for path in held:
                self.assertFalse(PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts or "\\" in path, path)
            own = json.loads(held.pop("manifest.json"))
            self.assertEqual(held.pop("LICENSE.txt"), (ROOT / "LICENSE").read_bytes())
            self.assertEqual([s["id"] for s in own["sets"]], inside)
            self.assertIn(own["default"], inside)
            files = [f for s in own["sets"] for sound in s["sounds"].values() for f in sound.values()]
            self.assertEqual({f["path"]: (f["bytes"], f["sha256"]) for f in files}, {p: (len(b), digest(b)) for p, b in held.items()})
            self.assertEqual(len(files), 2 * len(LISTED["events"]) * len(inside))
            if len(inside) > 1:
                self.assertEqual(own, LISTED)

    def test_a_linux_archive_that_is_not_right_is_not_released(self):
        called, content = linux_theme.packed()
        linux_theme.look(called, content)

        def changed(path, **change):
            out = io.BytesIO()
            with tarfile.open(fileobj=io.BytesIO(content)) as old, tarfile.open(fileobj=out, mode="w:gz", compresslevel=1) as new:
                for entry in old:
                    data = old.extractfile(entry).read() if entry.isfile() else b""
                    if entry.name.endswith("impossible-silk/stereo/" + path):
                        if not change:
                            continue
                        data = change.pop("data", data)
                        for key, value in change.items():
                            setattr(entry, key, value)
                    entry.size = len(data)
                    new.addfile(entry, io.BytesIO(data))
            return out.getvalue()
        link, file = "complete-scan.wav", "device-added.wav"
        for what, wrong in (("leads to /etc/passwd", changed(link, linkname="/etc/passwd")), ("leads to ../../impossible-four-notes", changed(link, linkname="../../impossible-four-notes/stereo/dialog-information.wav")),
                            ("does not say what is there", changed(file, data=b"x" * 60)), ("does not say what is there", changed(file)), ("does not belong there", changed(file, name="../x.wav"))):
            self.assertRaisesRegex(Refused, what, linux_theme.look, called, wrong)
        with mock.patch.object(linux_theme, "packed", lambda root: (called, changed(file))):
            self.assertRaisesRegex(Refused, "does not say what is there", release.build, ROOT, self.root / "out")
        self.assertFalse((self.root / "out").exists())

    def test_a_zip_that_is_not_right_is_not_released(self):
        for made, one in ((windows_scheme, "sounds/silk/message.wav"), (mac_sounds, "Impossible Silk Message.aiff")):
            called, content = made.packed()
            made.look(called, content)
            home = called.removesuffix(".zip") + "/"
            with zipfile.ZipFile(io.BytesIO(content)) as opened:
                files = [(n, opened.read(n)) for n in opened.namelist()]

            def told(pairs):
                out = io.BytesIO()
                with zipfile.ZipFile(out, "w") as new, warnings.catch_warnings():
                    warnings.simplefilter("ignore")     # it says itself that a name is there twice
                    for name, data in pairs:
                        new.writestr(name, data)
                return out.getvalue()
            changed = told((n, d[:-1] + bytes([d[-1] ^ 1]) if n == home + one else d) for n, d in files)
            for what, wrong in (("is not the one of this commit", changed), ("is missing", told(f for f in files if f[0] != home + one)), ("does not belong there", told([*files, ("../x.wav", b"")])),
                                ("has a file twice", told([*files, files[0]])), ("is damaged", content[:-200]), ("is damaged", b"")):
                self.assertRaisesRegex(Refused, what, made.look, called, wrong)
            self.assertRaisesRegex(Refused, "is not the name of this version", made.look, called.replace(".zip", ".1.zip"), content)
            with mock.patch.object(made, "packed", lambda root: (called, changed)):
                self.assertRaisesRegex(Refused, "is not the one of this commit", release.build, ROOT, self.root / "out")
            self.assertFalse((self.root / "out").exists())

    def test_a_folder_is_whole_or_not_there(self):
        out, usual = self.root / "out", Path.write_bytes

        def full(path, content):
            if path.name == "SHA256SUMS":
                usual(path, content[:9])
                raise OSError(28, "No space left on device")
            return usual(path, content)

        with mock.patch.object(Path, "write_bytes", full), self.assertRaisesRegex(OSError, "No space left"):
            release.build(ROOT, out)
        self.assertEqual(list(self.root.iterdir()), [])
        release.build(ROOT, out)
        before = {p: p.read_bytes() for p in out.iterdir()}
        self.assertRaisesRegex(Refused, "exists already", release.build, ROOT, out)
        (self.root / "empty").mkdir()
        self.assertRaisesRegex(Refused, "exists already", release.build, ROOT, self.root / "empty")
        self.assertEqual({p: p.read_bytes() for p in out.iterdir()}, before)

    def test_sounds_that_are_not_the_ones_of_the_manifest_are_not_packed(self):
        for name in ("source", "sounds", "docs", "manifest.json", "LICENSE", "family.json", "CHANGELOG.md"):
            (shutil.copytree if (ROOT / name).is_dir() else shutil.copy)(ROOT / name, self.root / name)
        with open(self.root / LISTED["sets"][0]["sounds"]["click"]["os"]["path"], "r+b") as sound:
            sound.seek(100)
            sound.write(b"\1\2")
        self.assertRaisesRegex(Refused, "click.wav differs from the manifest", release.build, self.root, self.root / "out")
        self.assertFalse((self.root / "out").exists())


class Hub:
    """GitHub as far as a release needs it. "fault" changes one thing."""
    def __init__(self, fault=None):
        self.all, self.tags, self.fault, self.opened, self.next = {}, [HERE], fault, 0, 1

    def releases(self, tag):
        return [r for r in self.all.values() if r["tag_name"] == tag]

    def commit(self, tag):
        return self.tags.pop(0) if len(self.tags) > 1 else self.tags[0]

    def draft(self, tag, title, notes, login=release.US):
        made = {"id": self.next, "tag_name": tag, "name": title, "body": notes.replace("\n", "\r\n"), "draft": True, "author": {"login": login}, "html_url": ADDRESS, "files": []}
        self.all[self.next], self.next = made, self.next + 1
        return made

    def add(self, made, name, content):
        if name == "SHA256SUMS" and self.fault == "upload":
            raise urllib.error.URLError("connection reset")
        if name == "SHA256SUMS" and self.fault == "missing":
            return
        made["files"].append((name, content[:-1] + b"x" if name == "SHA256SUMS" and self.fault == "changed" else content))
        if name == "SHA256SUMS" and self.fault in ("unexpected", "twice"):
            made["files"].append(("other.zip" if self.fault == "unexpected" else name, content))
        if self.fault == "text":
            made["body"] = "Something else"

    def read(self, made):
        return self.all[made["id"]], self.all[made["id"]]["files"]

    def remove(self, made):
        del self.all[made["id"]]

    def open(self, made):
        if self.fault == "refused":
            raise urllib.error.URLError("the server is busy")
        if self.fault != "ignored":
            self.all[made["id"]]["draft"] = False
            self.opened += 1
        if self.fault == "moved":
            self.tags = [OTHER]
        if self.fault == "lost":
            raise urllib.error.URLError("no answer")


class Publish(Folder):
    @classmethod
    def setUpClass(cls):
        there = tempfile.TemporaryDirectory()
        cls.addClassCleanup(there.cleanup)
        cls.built = Path(there.name) / "built"
        cls.version, _ = cls.made = release.build(ROOT, cls.built)
        cls.tag = f"v{cls.version}"

    def go(self, hub, folder=None, made=None):
        with mock.patch.object(release, "contents", return_value=made or self.made):     # made once for all of these tests
            return release.publish(ROOT, self.tag, folder or self.built, hub, HERE)

    def public(self, hub):
        return [r for r in hub.all.values() if not r["draft"]]

    def test_what_was_built_becomes_public_once(self):
        hub = Hub()
        self.assertIn("is public: ", self.go(hub))
        self.assertIn("is public already", self.go(hub))
        self.assertEqual((len(hub.all), hub.opened), (1, 1))
        self.assertEqual(dict(self.public(hub)[0]["files"]), {p.name: p.read_bytes() for p in self.built.iterdir() if p.name != "notes.md"})

    def test_nothing_becomes_public_after_a_fault_and_the_next_run_repairs_it(self):
        for fault, what in (("upload", "connection reset"), ("missing", "SHA256SUMS is missing"), ("unexpected", "other.zip is not a file"), ("twice", "SHA256SUMS is there twice"),
                            ("changed", "SHA256SUMS came back changed"), ("text", "the text came back changed"), ("refused", "the server is busy"), ("ignored", "is still a draft")):
            hub = Hub(fault)
            with self.assertRaisesRegex((Refused, OSError), what):
                self.go(hub)
            self.assertEqual((self.public(hub), hub.opened, len(hub.all)), ([], 0, 1), fault)
            hub.fault = None
            self.go(hub)
            self.assertEqual((len(self.public(hub)), hub.opened, len(hub.all)), (1, 1, 1), fault)

    def test_a_lost_answer_leaves_one_release(self):
        hub = Hub("lost")
        self.assertRaises(OSError, self.go, hub)
        hub.fault = None
        self.assertIn("is public already", self.go(hub))
        self.assertEqual((len(hub.all), hub.opened), (1, 1))

    def test_a_tag_that_moved_or_went_away_publishes_nothing(self):
        for tags in ([OTHER], [None], [HERE, OTHER], [HERE, None]):
            hub = Hub()
            hub.tags = tags
            self.assertRaisesRegex(Refused, f"names ({OTHER}|nothing)", self.go, hub)
            self.assertEqual(self.public(hub), [])

    def test_a_tag_that_moves_in_the_last_moment_is_not_reported_as_success(self):
        self.assertRaisesRegex(Refused, f"names {OTHER}", self.go, Hub("moved"))

    def test_a_good_folder_of_another_commit_is_refused(self):
        """Its checksums fit its archives, and its names, notes and version are the same."""
        folder, name = self.root / "folder", f"impossible-sounds-silk-{self.version}.zip"
        shutil.copytree(self.built, folder)
        with zipfile.ZipFile(folder / name, "a") as more:
            more.writestr("sounds/silk/masters/other.wav", b"other")
        sums = (folder / "SHA256SUMS").read_text().replace(digest((self.built / name).read_bytes()), digest((folder / name).read_bytes()))
        (folder / "SHA256SUMS").write_text(sums)
        hub = Hub()
        self.assertRaisesRegex(Refused, "is not what --out makes of this commit", self.go, hub, folder)
        self.assertRaisesRegex(Refused, "is not what --out makes of this commit", release.publish, ROOT, self.tag, folder, hub, HERE)     # made anew
        self.assertEqual(hub.all, {})

    def test_changed_files_are_not_the_commit(self):
        git = lambda *words: subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", *words], cwd=self.root, check=True, capture_output=True, text=True).stdout.strip()
        (self.root / "sound").write_text("one")
        git("init", "-q")
        git("add", "sound")
        git("commit", "-qm", "one")
        (self.root / "build").mkdir()
        self.assertEqual(release.here(self.root), git("rev-parse", "HEAD"))
        (self.root / "sound").write_text("two")
        self.assertRaisesRegex(Refused, "M sound", release.here, self.root)

    def test_the_draft_of_a_person_stays(self):
        hub = Hub()
        hub.draft(self.tag, "Mine", "Mine", "somebody")
        hub.draft(self.tag, "Old", "Old")
        self.assertRaisesRegex(Refused, "somebody has a draft", self.go, hub)
        self.assertEqual(len(hub.all), 2)
        other = Hub()
        other.draft("v0.9.0", "Another", "Another", "somebody")
        self.go(other)
        self.assertEqual(len(other.all), 2)

    def test_a_public_release_that_differs_is_named_and_left(self):
        hub = Hub()
        self.go(hub)
        hub.all[1]["files"][0] = (hub.all[1]["files"][0][0], b"other")
        before = json.dumps(hub.all, default=repr)
        self.assertRaisesRegex(Refused, "came back changed", self.go, hub)
        self.assertEqual(json.dumps(hub.all, default=repr), before)

    def test_a_folder_that_is_not_the_build_is_refused(self):
        for name, change in (("SHA256SUMS", bytes.upper), ("notes.md", lambda b: b + b"x"), (f"impossible-sounds-silk-{self.version}.zip", lambda b: b[:-1]), ("SHA256SUMS", None), ("extra.zip", lambda b: b"")):
            folder = self.root / "folder"
            shutil.copytree(self.built, folder)
            (folder / name).unlink() if change is None else (folder / name).write_bytes(change((folder / name).read_bytes() if (folder / name).exists() else b""))
            hub = Hub()
            self.assertRaisesRegex(Refused, "is not what --out makes", self.go, hub, folder)
            self.assertEqual(hub.all, {})
            shutil.rmtree(folder)


class Calls(unittest.TestCase):
    """What is really sent to GitHub."""
    def hub(self, answers):
        self.sent = []

        def ask(call, timeout):
            self.sent.append((call.method, call.full_url, call.data))
            answer = answers[len(self.sent) - 1]
            if isinstance(answer, int):
                raise urllib.error.HTTPError(call.full_url, answer, "", {}, io.BytesIO())
            return io.BytesIO(answer if isinstance(answer, bytes) else json.dumps(answer).encode())
        patch = mock.patch("urllib.request.urlopen", ask)
        patch.start()
        self.addCleanup(patch.stop)
        return release.GitHub("some/where", "token")

    def test_a_tag_is_followed_to_its_commit(self):
        self.assertEqual(self.hub([{"object": {"type": "commit", "sha": HERE}}]).commit("v1.0.0"), HERE)
        self.assertEqual(self.hub([{"object": {"type": "tag", "sha": OTHER}}, {"object": {"type": "commit", "sha": HERE}}]).commit("v1.0.0"), HERE)
        self.assertEqual(self.sent[1][1], f"https://api.github.com/repos/some/where/git/tags/{OTHER}")
        self.assertIsNone(self.hub([404]).commit("v1.0.0"))
        with self.assertRaises(urllib.error.HTTPError) as failed:
            self.hub([500]).commit("v1.0.0")
        failed.exception.close()

    def test_long_lists_are_read_to_their_end(self):
        page = [{"tag_name": f"v0.0.{n}"} for n in range(100)]
        self.assertEqual(self.hub([page, [{"tag_name": "v1.0.0"}]]).releases("v1.0.0"), [{"tag_name": "v1.0.0"}])

    def test_files_go_up_and_come_back_as_bytes(self):
        hub = self.hub([{}, {"id": 7}, [{"name": "a.zip", "url": "https://api.github.com/x"}], b"{}", b""])
        hub.add({"upload_url": "https://uploads.github.com/repos/some/where/releases/7/assets{?name,label}"}, "a.zip", b"PK")
        self.assertEqual(self.sent[0], ("POST", "https://uploads.github.com/repos/some/where/releases/7/assets?name=a.zip", b"PK"))
        self.assertEqual(hub.read({"id": 7}), ({"id": 7}, [("a.zip", b"{}")]))
        hub.open({"id": 7})
        self.assertEqual((self.sent[-1][0], json.loads(self.sent[-1][2])), ("PATCH", {"draft": False, "make_latest": "legacy"}))

    def test_the_token_goes_to_no_other_host(self):
        call = []
        with mock.patch("urllib.request.urlopen", lambda c, timeout: call.append(c) or io.BytesIO(b"")):
            release.GitHub("some/where", "token").ask("/x")
        self.assertNotIn("Authorization", call[0].headers)
        self.assertEqual(call[0].unredirected_hdrs["Authorization"], "Bearer token")
        for strange in ("https://api.github.com.example.org/x", "https://example.org/x", "http://api.github.com/x", "https://uploads.github.com@example.org/", "file:///etc/hosts", "example"):
            hub = self.hub([{}, {"id": 7}, [{"name": "a.zip", "url": strange}]])
            self.assertRaisesRegex(Refused, "does not get the token", hub.add, {"upload_url": strange + "{?name}"}, "a.zip", b"PK")
            self.assertEqual(self.sent, [])
            hub.ask("/x")
            self.assertRaisesRegex(Refused, "does not get the token", hub.read, {"id": 7})
            self.assertEqual(len(self.sent), 3)     # the two lists, and nothing to the strange place


def said(tag, date="2026-12-24T10:00:00Z", **more):
    return {"id": zlib.crc32(repr(tag).encode()), "tag_name": tag, "draft": False, "prerelease": False, "published_at": date} | more


class Newest(Folder):
    ONE = {"version": "1.0.0", "date": "2026-12-24", "address": ADDRESS}

    def test_the_highest_public_version_is_the_newest(self):
        many = [said("v1.0.0"), said("v0.9.0", "2027-01-01T00:00:00Z"), said("v2.0.0", None, draft=True), said("v3.0.0", prerelease=True), said("nightly")]
        for answer, want in ((many, self.ONE), ([], {}), ([said("v1.9.0"), said("v1.10.0")], None)):
            with mock.patch.object(drift, "get", return_value=json.dumps(answer).encode()):
                got = release.newest("rizonesoft/ImpossibleSounds")
            self.assertEqual(got if want is not None else got["version"], want if want is not None else "1.10.0")

    def test_a_long_list_is_read_to_its_end(self):
        pages = [[said(f"v2.0.{n}", prerelease=True) for n in range(100)], [said("v1.0.0")]]
        with mock.patch.object(drift, "get", side_effect=lambda url: json.dumps(pages[int(url.rpartition("=")[2]) - 1]).encode()):
            self.assertEqual(release.newest("rizonesoft/ImpossibleSounds"), self.ONE)
        with mock.patch.object(drift, "get", side_effect=[json.dumps(pages[0]).encode(), None]):
            self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")

        with mock.patch.object(drift, "get", side_effect=lambda url: json.dumps(pages[0]).encode()) as asked:     # the same page for ever
            self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")
        self.assertEqual(asked.call_count, 2)
        with mock.patch.object(drift, "get", side_effect=lambda url: json.dumps(pages[0][1:] + [said("v3" + url.rpartition("=")[2], prerelease=True)]).encode()) as asked:     # always another one
            self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")
        self.assertEqual(asked.call_count, 100)

    def test_a_broken_entry_is_no_answer(self):
        with mock.patch.object(drift, "get", return_value=b"[" * 100000 + b"]" * 100000):
            self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")
        for date in ([], 7, True, "", "2026-12-24"):     # a draft has no time, or the one it had when it was public
            with mock.patch.object(drift, "get", return_value=json.dumps([said("v1.0.0"), said("v2.0.0", date, draft=True, id=9)]).encode()):
                self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")
        for date in (None, "2026-12-24T10:00:00Z"):
            with mock.patch.object(drift, "get", return_value=json.dumps([said("v1.0.0"), said("v2.0.0", date, draft=True, id=9)]).encode()):
                self.assertEqual(release.newest("rizonesoft/ImpossibleSounds"), self.ONE)
        for more in ({"draft": None}, {"draft": "false"}, {"prerelease": 0}, {"date": "2026-12-24garbage"}, {"date": "2026-12-24"}, {"date": "2026-1-2T1:2:3Z"}, {"id": None}, {"id": "7"}, {"date": None}, {"tag": None}, {"tag": []}, {"tag": 1}, {"tag": ""}):
            tag, date = more.pop("tag", "v8.0.0"), more.pop("date", "2026-12-24T10:00:00Z")
            for other in ("v1.0.0", "v9.0.0"):     # the broken one is the newest, or an older one
                with mock.patch.object(drift, "get", return_value=json.dumps([said(other), said(tag, date, **more)]).encode()):
                    self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")

    def test_an_entry_that_says_two_things_is_no_answer(self):
        twice = json.dumps([said("v1.0.0")]).replace('"published_at"', '"published_at": "2025-01-01T00:00:00Z", "published_at"')
        with mock.patch.object(drift, "get", return_value=twice.encode()):
            self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")
        for word in (float("nan"), float("inf"), float("-inf")):     # Python reads these, and JSON has none
            with mock.patch.object(drift, "get", return_value=json.dumps([said("v1.0.0", id=word)]).encode()):
                self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")

    def test_a_tag_that_is_a_trial_and_is_none_is_no_answer(self):
        many = [said("v1.0.0"), said("v2.0.0"), said("v2.0.0", prerelease=True)]
        many[2]["id"] = 8
        two = [said("v2.0.0", id=101), said("v1.9.0", prerelease=True, id=101)]     # one release that is two
        for order in (many, many[::-1], two, two[::-1]):
            with mock.patch.object(drift, "get", return_value=json.dumps(order).encode()):
                self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")
        with mock.patch.object(drift, "get", return_value=json.dumps([said("v1.0.0", None, draft=True, id=7), said("v1.0.0")]).encode()):     # a draft of it is nobody's business
            self.assertEqual(release.newest("rizonesoft/ImpossibleSounds"), self.ONE)

    def test_a_version_that_is_there_twice(self):
        for other, right in (("2026-12-24T10:00:00Z", True), ("2025-11-25T10:00:00Z", False)):     # the pages moved while they were read, or the list contradicts itself
            for many in ([said("v1.0.0"), said("v1.0.0", other)], [said("v1.0.0", other), said("v1.0.0")]):
                with mock.patch.object(drift, "get", return_value=json.dumps(many).encode()):
                    if right:
                        self.assertEqual(release.newest("rizonesoft/ImpossibleSounds"), self.ONE)
                    else:
                        self.assertRaises(drift.Unreachable, release.newest, "rizonesoft/ImpossibleSounds")

    def test_a_link_is_not_written_through(self):
        self.say()
        (self.root / "other").write_text("mine")
        (self.root / "release.json.part").symlink_to(self.root / "other")
        with mock.patch.object(drift, "get", return_value=json.dumps([said("v1.0.0")]).encode()):
            self.assertEqual(release.renew(self.root, True), 0)
        self.assertEqual((json.loads((self.root / "release.json").read_text()), (self.root / "other").read_text()), (self.ONE, "mine"))

    def test_a_damaged_file_is_written_anew(self):
        self.say()
        for damaged in (b'{"version": "1.0', b"\xff\xfe", b"[]", b"", b'{"version": "x"}'):
            (self.root / "release.json").write_bytes(damaged)
            with mock.patch.object(drift, "get", return_value=json.dumps([said("v1.0.0")]).encode()):
                self.assertEqual((release.renew(self.root, False), release.renew(self.root, True)), (1, 0))
            self.assertEqual(json.loads((self.root / "release.json").read_text()), self.ONE)

    def test_the_row_of_family_json(self):
        """The real tools/drift.py on a copy, with an answer of GitHub that stands in a file."""
        for name in ("tools", "source", "manifest.json", "family.json", "README.md", "release.json", ".gitignore"):
            (shutil.copytree if (ROOT / name).is_dir() else shutil.copy)(ROOT / name, self.root / name)
        family = json.loads((self.root / "family.json").read_text())
        family["rows"] = [r for r in family["rows"] if r["name"] in ("release", "readme")]
        self.assertEqual([r["name"] for r in family["rows"]], ["release", "readme"])     # the README is made from release.json
        (self.root / "family.json").write_text(json.dumps(family))
        with open(self.root / "tools/common/drift.py", "r+") as code:
            text = code.read().replace("class Unreachable(Exception):\n    pass\n", "class Unreachable(Exception):\n    pass\n\n\ndef given(url, *more, **other):\n    from pathlib import Path\n    if not Path('answer').exists():\n        raise Unreachable(url + ': no answer')\n    return Path('answer').read_bytes()\n")
            code.seek(0)
            code.write(text.replace("\ndef blob(data):", "\nget = given\n\n\ndef blob(data):"))
        (self.root / "release.json").write_text("{}\n")
        subprocess.run([sys.executable, "tools/readme.py", "--write"], cwd=self.root, check=True)
        for words in (("init", "-q"), ("add", "-A")):     # only what git has as it is may be made again
            subprocess.run(["git", *words], cwd=self.root, check=True)

        def look(*words):
            (self.root / "report").unlink(missing_ok=True)
            done = subprocess.run([sys.executable, "tools/drift.py", "--report", "report", *words], cwd=self.root, capture_output=True, text=True)
            return done.returncode, {r["name"]: r["state"] for r in json.loads((self.root / "report").read_text())}
        still = {"release": "in step", "readme": "in step"}
        silent = {"release": "unreachable", "readme": "in step"}
        broken = (None, "<html>", "{}", '{"message": "rate limit"}', '[{"tag_name": 1}]', json.dumps([said("v1.0.0") | {"tag_name": []}]), json.dumps([said("v1.0.0"), said("v2.0.0", [], draft=True, id=9)]))
        for answer in ("[]", *broken):     # an empty list is an answer: no release yet
            (self.root / "answer").unlink(missing_ok=True) if answer is None else (self.root / "answer").write_text(answer)
            self.assertEqual(look("--repair"), (0, still if answer == "[]" else silent), answer)
            self.assertEqual((self.root / "release.json").read_text(), "{}\n", answer)
        self.assertNotIn("Newest release", (self.root / "README.md").read_text())
        (self.root / "answer").write_text(json.dumps([said("v1.0.0")]))
        self.assertEqual(look(), (1, {"release": "changed", "readme": "in step"}))
        self.assertEqual(look("--repair"), (0, {"release": "changed", "readme": "changed"}))
        self.assertEqual(json.loads((self.root / "release.json").read_text()), self.ONE)
        self.assertIn(f"**Newest release:** [1.0.0]({ADDRESS}) of 2026-12-24", (self.root / "README.md").read_text())
        self.assertEqual(look(), (0, still))
        for answer in ("[]", json.dumps([said("nightly")]), json.dumps([said("v0.9.0")]), *broken):     # what was known stays, also when the list has it no more
            (self.root / "answer").unlink(missing_ok=True) if answer is None else (self.root / "answer").write_text(answer)
            self.assertEqual(look("--repair"), (0, silent), answer)
            self.assertEqual(json.loads((self.root / "release.json").read_text()), self.ONE, answer)


class Workflow(unittest.TestCase):
    def test_order_rights_and_commit_of_each_job(self):
        text = (ROOT / ".github/workflows/release.yml").read_text()
        head, jobs = text.split("\njobs:\n")
        self.assertIn('tags: ["v*"]', head)
        self.assertNotIn("workflow_dispatch", head)
        self.assertIn("permissions:\n  contents: read\n", head)
        jobs = dict(re.findall(r"(?ms)^  ([a-z]+):\n(.*?)(?=^  [a-z]+:\n|^  # |\Z)", jobs))
        self.assertEqual(list(jobs), ["check", "tests", "linux", "windows", "mac", "publish", "publiclinux", "publicwindows", "publicmac"])
        needs = {name: re.findall(r"(?m)^    needs: (.+)$", job) for name, job in jobs.items()}
        self.assertEqual(needs, {"check": [], **dict.fromkeys(("tests", "linux", "windows", "mac"), ["check"]), "publish": ["[tests, linux, windows, mac]"], **dict.fromkeys(("publiclinux", "publicwindows", "publicmac"), ["publish"])})
        rights = {name: re.findall(r"(?m)^      ([a-z-]+: write)$", job) for name, job in jobs.items()}
        self.assertEqual(rights, {name: ["contents: write"] if name == "publish" else [] for name in jobs})
        for job in jobs.values():
            self.assertNotIn("\n    if:", "\n" + job)     # a job runs only when the one before it succeeded
            self.assertNotIn("continue-on-error", job)
            self.assertEqual(job.count("actions/checkout@"), job.count("ref: ${{ github.sha }}"))
        for name in ("tests", "linux", "windows", "mac"):
            self.assertIn(f"    uses: ./.github/workflows/{name}.yml\n    with:\n      commit: ${{{{ github.sha }}}}\n", jobs[name])
            called = (ROOT / f".github/workflows/{name}.yml").read_text()
            self.assertRegex(called, r"\n  workflow_call:[^\n]*\n    inputs:\n      commit:\n")
            self.assertEqual(called.count("actions/checkout@"), called.count("ref: ${{ inputs.commit }}"))
            self.assertNotIn("continue-on-error", called)
        for name in ("linux", "windows", "mac"):
            self.assertIn(f"    uses: ./.github/workflows/{name}.yml\n    with:\n      commit: ${{{{ github.sha }}}}\n      release: ${{{{ github.ref_name }}}}\n", jobs["public" + name])
            taken = (ROOT / f".github/workflows/{name}.yml").read_text()
            self.assertRegex(taken, r'grep "  \$called\\\$" SHA256SUMS \| (sha256sum|shasum -a 256) --check --strict -\)\n +set -- --archive "\$RUNNER_TEMP/taken/\$called"\n')     # held against the checksums of the release before it is used
        self.assertIn("merge-base --is-ancestor HEAD origin/main", jobs["check"])
        self.assertIn('--check "$TAG"', jobs["check"])
        self.assertLess(jobs["publish"].index("--out build/release"), jobs["publish"].index('--publish "$TAG" --from build/release'))
        others = {name: (ROOT / f".github/workflows/{name}.yml").read_text() for name in ("drift", "tests", "pages")}
        self.assertIn("  workflow_run:     # a release: release.json, the README and the page name it\n    workflows: [Release]\n    types: [completed]\n", others["drift"])
        self.assertIn("(inputs.commit || github.event_name != 'workflow_run' ||", others["pages"])     # what drift.yml tested is published after any release
        self.assertIn('  push:\n    branches: ["**"]', others["tests"])     # a tag starts no tests before it was checked


if __name__ == "__main__":
    unittest.main()
