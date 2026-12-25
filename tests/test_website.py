"""The words of the sounds and the pages that are made of them: tools/website.py refuses what is not whole, and an old website stays."""
import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from html import escape, unescape
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import website
from common import shell

TOLD = (ROOT / website.WORDS).read_text(encoding="utf-8")
LISTED = json.loads((ROOT / "manifest.json").read_bytes())
EVENTS = {event: own for group in json.loads(TOLD)["groups"] for event, own in group["events"].items()}


class Words(unittest.TestCase):
    def refused(self, text):
        """What a whole run says about these words; the website that stands there has to stay as it is."""
        with tempfile.TemporaryDirectory() as place:
            root, out, said = Path(place) / "root", Path(place) / "site", io.StringIO()
            (root / "site").mkdir(parents=True)
            (root / website.WORDS).write_text(text, encoding="utf-8")
            shell.write({shell.MARK: b"{}", "index.html": b"old"}, out)
            real = website.words
            with (mock.patch.object(sys, "argv", ["website.py", "--out", str(out)]), mock.patch.object(website, "words", lambda _, listed: real(root, listed)),
                  contextlib.redirect_stderr(said), contextlib.redirect_stdout(io.StringIO())):
                self.assertEqual(shell.main(website.build, ""), 2, said.getvalue())
            self.assertEqual({p.name: p.read_bytes() for p in out.iterdir()}, {shell.MARK: b"{}", "index.html": b"old"})
            return said.getvalue()

    def changed(self, change):
        told = json.loads(TOLD)
        change(told)
        return self.refused(json.dumps(told))

    def test_words_that_are_not_whole_are_refused_by_name(self):
        def people(told):
            return next(g for g in told["groups"] if g["id"] == "people")["events"]
        cases = (
            ("alarm has no group and no words", lambda t: people(t).pop("alarm")),
            ("alarm stands in two groups", lambda t: t["groups"][1]["events"].update(alarm=people(t)["alarm"])),
            ("siren is not a sound of manifest.json", lambda t: people(t).update(siren=people(t)["alarm"])),
            ("alarm has no name", lambda t: people(t)["alarm"].pop("name")),
            ("alarm has no use", lambda t: people(t)["alarm"].pop("use")),
            ("says of alarm has no silk", lambda t: people(t)["alarm"]["says"].pop("silk")),
            ("says of alarm has wool, which nothing reads", lambda t: people(t)["alarm"]["says"].update(wool="x")),
            ("name of alarm is empty or of the wrong kind", lambda t: people(t)["alarm"].update(name=" ")),
            ("use of alarm is empty or of the wrong kind", lambda t: people(t)["alarm"].update(use=["x"])),
            ("silk of says of alarm is empty or of the wrong kind", lambda t: people(t)["alarm"]["says"].update(silk=7)),
            ("reminder has round, which nothing reads", lambda t: people(t)["reminder"].update(round=True)),
            ("sets are not", lambda t: t["sets"].pop()),
            ("sets are not", lambda t: t["sets"].append(t["sets"][0])),
            ("a set has no idea", lambda t: t["sets"][0].pop("idea")),
            ("the group devices is there twice", lambda t: t["groups"][2].update(id="devices")),
            ("the id words is there twice", lambda t: t["groups"][2].update(id="words")),
            ("the id stop is there twice", lambda t: t["groups"][2].update(id="stop")),
            ("the file has no groups", lambda t: t.pop("groups")),
            ("says of alarm has round, which nothing reads", lambda t: people(t)["alarm"]["says"].update(round=True)),
            ("a group has round, which nothing reads", lambda t: next(g for g in t["groups"] if g["id"] == "people").update(round=True)),
            ("all has not the six sounds", lambda t: t["all"].pop()),
            ("all has not the six sounds", lambda t: t["all"].__setitem__(0, "alarm")),
            ("all has not the six sounds", lambda t: t["all"].__setitem__(0, t["all"][1])),
        )
        for what, change in cases:
            with self.subTest(what):
                self.assertIn(f"refused: {website.WORDS}: {what}", self.changed(change))

    def test_a_file_that_is_no_list_or_says_a_thing_twice_is_refused(self):
        for what, text in (("Expecting", TOLD.rstrip()[:-1]), ("the file has no sets", "[]"), ("name is there twice", TOLD.replace('"name": "Alarm",', '"name": "Alarm", "name": "Siren",', 1))):
            with self.subTest(what):
                said = self.refused(text)
                self.assertIn(f"refused: {website.WORDS}: ", said)
                self.assertIn(what, said)

    def test_a_picture_of_another_sound_is_refused(self):
        listed = json.loads(json.dumps(LISTED))
        listed["sets"][0]["sounds"]["alarm"]["master"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(shell.Refused, "the picture of four-notes alarm is not that of its sound"):
            website.pictures(ROOT, listed)

    def test_a_list_of_pictures_that_is_not_whole_is_refused(self):
        with tempfile.TemporaryDirectory() as place:
            (Path(place) / "site").mkdir()
            whole = (ROOT / website.PICTURES).read_text(encoding="utf-8")
            for text in (whole[:len(whole) // 2], "", "window.PICTURES={};", "window.PICTURES={\"silk\":[]};", "window.PICTURES={\"silk\":{\"alarm\":7}};"):
                (Path(place) / website.PICTURES).write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(shell.Refused, "site/pictures.js"):
                    website.pictures(Path(place), LISTED)


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = shell.Site(commit="0" * 40)
        website.build(cls.site)
        cls.files = cls.site.files

    def test_each_page_of_a_set_says_everything_without_a_script(self):
        for a_set in LISTED["sets"]:
            text = unescape(re.sub(r"<script.*?</script>", "", self.files[f"sets/{a_set['id']}/index.html"].decode(), flags=re.S))
            for event, own in EVENTS.items():
                for words in (own["name"], own["use"], own["says"][a_set["id"]], f'href="/#{a_set["id"]}/{event}"', f'id="{event}"'):
                    self.assertIn(words, text, (a_set["id"], event))

    def test_a_picture_says_the_name_of_its_sound_where_nothing_else_does(self):
        for path, alone in (("index.html", 3), ("sets/silk/index.html", 1)):
            text = self.files[path].decode()
            self.assertEqual(text.count('<i style="font-style:normal">Startup, '), alone, path)
            self.assertNotRegex(text, r'<i style="font-style:normal">(?!Startup, )[A-Z]', path)

    def test_the_sounds_that_go_round_are_those_of_the_source(self):
        with mock.patch.object(sys, "path", [str(ROOT / "source"), *sys.path]):
            import check
        self.assertEqual(website.ROUND, check.ROUND)

    def test_a_tag_in_a_text_is_shown_and_not_taken_as_one(self):
        sly, real = "<b>x</b></script><script>alert(1)</script>", website.words

        def told(root, listed):
            sets, groups, events, all_six = real(root, listed)
            for own in events.values():
                own.update(name=sly, use=sly, says=dict.fromkeys(own["says"], sly))
            return [s | {"idea": sly} for s in sets], [g | {"name": sly} for g in groups], events, all_six
        site = shell.Site(commit="0" * 40)
        with mock.patch.object(website, "words", told):
            website.build(site)
        for path in ("index.html", *(f"sets/{s['id']}/index.html" for s in LISTED["sets"])):
            text = site.files[path].decode()
            self.assertIn(escape(sly), text)
            self.assertNotIn(sly, text)
            self.assertNotIn("<script>alert(1)", text)

    def test_the_order_of_the_first_group_is_that_of_the_page(self):
        """Another order and another name of the group, and everything that reads them goes along."""
        told = json.loads(TOLD)
        first = told["groups"][0]
        first["id"], first["events"] = "opening", dict(reversed(first["events"].items()))
        with tempfile.TemporaryDirectory() as place:
            (Path(place) / "site").mkdir()
            (Path(place) / website.WORDS).write_text(json.dumps(told), encoding="utf-8")
            read, site = website.words(Path(place), LISTED), shell.Site(commit="0" * 40)
        with mock.patch.object(website, "words", lambda *_: read):
            website.build(site)
        for path, sets in (("index.html", list(LISTED["sets"])), ("sets/silk/index.html", [{"id": "silk"}])):
            text = site.files[path].decode()
            words = json.loads(re.search(r'id="words">(.*?)</script>', text, re.S)[1])
            self.assertEqual((words["all"], words["events"][words["all"][0]]["in"]), (told["all"], "opening"))
            for s in sets:
                self.assertIn(f"pictures/{s['id']}-opening.json", site.files)
                self.assertIn("opening", words["pictures"][s["id"]])
            alone = re.findall(r'data-e="([a-z-]+)"[^>]*><canvas></canvas><span>(?:(?!</button>).)*?<i style="font-style:normal">[A-Z]', text, re.S)
            self.assertEqual(alone, ["shutdown"] * len(sets), path)

    def test_the_pictures_of_the_website_are_those_of_the_source(self):
        drawn = website.pictures(ROOT, LISTED)
        got = {s["id"]: {} for s in LISTED["sets"]}
        for path, content in self.files.items():
            if path.startswith("pictures/"):
                a_set = next(s for s in got if path.startswith(f"pictures/{s}-"))
                got[a_set] |= json.loads(content)
        self.assertEqual(got, drawn)

    def test_a_full_disk_and_a_refused_replacement_leave_the_old_website(self):
        def site(pages):     # as it is built here: only such a folder is replaced
            return pages | {shell.MARK: json.dumps({"repository": "x/y", "files": {name: shell.digest(page) for name, page in pages.items()}}).encode()}
        old, new = site({"index.html": b"old"}), site({"index.html": b"new", "sounds.js": b"new"})
        write, sent = Path.write_bytes, []

        def full(self, content):
            sent.append(self)
            if len(sent) == 2:
                raise OSError(28, "No space left on device")
            return write(self, content)
        for owner, name, fault in ((Path, "write_bytes", full), (shell, "exchange", mock.Mock(side_effect=PermissionError(13, "Permission denied")))):
            with self.subTest(name), tempfile.TemporaryDirectory() as place:
                out = Path(place) / "site"
                held = lambda: {p.name: p.read_bytes() for p in out.iterdir()}
                shell.write(old, out)
                with mock.patch.object(owner, name, fault), self.assertRaises(OSError) as told:
                    shell.write(new, out)
                self.assertIn(told.exception.errno, (28, 13))     # this fault, and no refusal before it
                self.assertEqual((held(), [p.name for p in Path(place).iterdir()]), (old, ["site"]))
                shell.write(new, out)     # and the next one goes through
                self.assertEqual(held(), new)


if __name__ == "__main__":
    unittest.main()
