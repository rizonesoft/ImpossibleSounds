"""events.json: every name that Windows and freedesktop have for an event stands in it once, with a sound or a reason."""
import collections
import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import events

# Which event gets which sound, written here once more, so that a swap in events.json does not pass.
ASSIGNED = {
    "startup": "desktop-open", "shutdown": "desktop-close", "notify": "notification task-done mail update-ready window-calls",
    "error": "failure refused program-crashed network-failed sleep-failed", "recycle": "file-binned bin-emptied", "click": "control-pressed",
    "device-in": "device-connected", "device-out": "device-removed", "device-failed": "device-failed",
    "battery-low": "battery-low", "battery-critical": "battery-critical", "charging": "power-connected",
    "message": "message", "reminder": "reminder", "alarm": "alarm",
    "question": "question warning", "permission": "permission", "screenshot": "picture-taken", "volume": "volume-changed",
}
# What nobody may swap by accident: the names of others whose meaning is beyond doubt.
KNOWN = {"WindowsLogon": "startup", "WindowsLogoff": "shutdown", "SystemHand": "error", "Notification.Default": "notify", "DeviceConnect": "device-in", "DeviceDisconnect": "device-out",
         "DeviceFail": "device-failed", "LowBatteryAlarm": "battery-low", "CriticalBatteryAlarm": "battery-critical", "WindowsUAC": "permission", "Notification.Reminder": "reminder", "Notification.IM": "message",
         "Notification.Looping.Alarm": "alarm", "SystemQuestion": "question", "MenuPopup": None, "Minimize": None, "desktop-login": "startup", "desktop-logout": "shutdown", "dialog-error": "error",
         "file-trash": "recycle", "button-pressed": "click", "device-added": "device-in", "device-removed": "device-out", "power-plug": "charging", "alarm-clock-elapsed": "alarm", "screen-capture": "screenshot",
         "audio-volume-change": "volume", "message-new-instant": "message", "message-new-email": "notify", "window-new": None, "scroll-up": None}
NAMES = {"windows": ("windows-11.txt", 72, "6e1036dcf2032869cf3424f315604e7d6f75c05746cf8c20970d959db71f33c6"), "linux": ("freedesktop-0.2.txt", 125, "e12dc47293c577ac7582f5cfede38d09308b9d569177caf8d9301d0268cc9d42")}


class Map(unittest.TestCase):
    def setUp(self):
        self.mapped = json.loads((ROOT / "events.json").read_bytes())

    def test_the_lists_are_the_ones_that_were_read(self):
        for file, many, digest in NAMES.values():
            head, *names = (ROOT / "tests/names" / file).read_text().splitlines()
            self.assertRegex(head, r"^# .+, read \d{4}-\d\d-\d\d ")
            self.assertEqual((len(names), len(set(names)), sha256("\n".join(names).encode()).hexdigest()), (many, many, digest), file)

    def test_every_name_has_one_row(self):
        for system, (file, *_) in NAMES.items():
            names = (ROOT / "tests/names" / file).read_text().splitlines()[1:]
            self.assertEqual(collections.Counter(n for row in self.mapped["events"] for n in row[system]), collections.Counter(names), system)

    def test_every_event_has_the_sound_it_is_meant_to_have(self):
        self.assertEqual({r["event"]: r["sound"] for r in self.mapped["events"] if "sound" in r}, {event: sound for sound, all_ in ASSIGNED.items() for event in all_.split()})
        gets = {n.removeprefix(".Default/"): r.get("sound") for r in self.mapped["events"] for n in r["windows"] + r["linux"]}
        self.assertEqual({n: gets[n] for n in KNOWN}, KNOWN)

    def test_a_call_is_left_to_the_system(self):
        """A theme that silences these mutes a ringing call and the test of the loudspeakers."""
        self.assertEqual({r["event"] for r in self.mapped["events"] if "left" in r}, {"call", "call-tones", "speech", "camera", "speaker-test", "game"})

    def test_a_message_is_of_a_person_and_a_notification_of_a_program(self):
        """What the two mean stands here once more, so that neither the map nor the guide can say it the other way round."""
        def wrong(uses, guide):
            return [event for event, who in (("notify", "A program or the system"), ("message", "A person"))
                    if not uses[event].startswith(who) or not re.search(rf"^\| `{event}\.wav` \|.*{who}", guide, re.M)]
        uses, guide = self.mapped["uses"], (ROOT / "docs/use.md").read_text(encoding="utf-8")
        self.assertEqual(wrong(uses, guide), [])
        swapped = uses | {"notify": uses["message"], "message": uses["notify"]}
        other = guide.replace(uses["message"], "\0").replace(uses["notify"], uses["message"]).replace("\0", uses["notify"])
        self.assertEqual((wrong(swapped, guide), wrong(uses, other)), (["notify", "message"], ["notify", "message"]))

    def test_what_is_planned_is_what_is_not_made(self):
        made = json.loads((ROOT / "manifest.json").read_bytes())["events"]
        self.assertEqual(self.mapped["planned"], [s for s in ASSIGNED if s not in made])
        self.assertEqual({s: events.constant(s) for s in made}, made)
        self.assertEqual(events.constant("device-in"), "SOUND_DEVICE_IN")

    def test_no_table_row_is_too_wide(self):
        for page in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]:
            self.assertEqual([line[:60] for line in page.read_text().splitlines() if line.startswith("|") and len(line) > 120], [], page.name)

    def test_the_example_for_a_website_says_what_happened_and_plays_only_when_it_went_well(self):
        code = (ROOT / "docs/use.md").read_text().split("<script>\n")[1].split("</script>")[0]
        for ok, want in ((True, ["All 200 pictures are sent.", "played"]), (False, ["The pictures were not sent."])):
            head = "const said = [], document = {getElementById: () => ({set textContent(t) { said.push(t); }, play() { said.push('played'); }})}, fetch = async () => ({ok: %s});\n" % json.dumps(ok)
            done = subprocess.run(["node", "-e", head + code + "\nsend().then(() => console.log(JSON.stringify(said)));"], capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(done.stdout), want)

    def test_the_examples_name_events_that_are_there(self):
        page = (ROOT / "docs/events.md").read_text()
        rows = {r["event"]: r for r in self.mapped["events"]}
        rules = re.findall(r"(?m)^(\d)\. \*\*", page)
        self.assertEqual(rules, list("123456"))
        right, wrong = ([line.split("|")[1:-1] for line in page.split(f"<!-- {name} -->\n")[1].split(f"<!-- /{name} -->")[0].splitlines()[2:]] for name in ("right", "wrong"))
        self.assertEqual((len(right), len(wrong)), (3, 3))
        for _, event in right:
            self.assertIn("sound", rows[event.split("`")[1]])
        for _, event, rule in wrong:
            self.assertIn(event.split("`")[1], rows)
            self.assertIn(rule.strip(), rules)
        self.assertEqual([("silent" in rows[e.split("`")[1]]) for _, e, r in wrong if r.strip() == "3"], [True])


class Names(unittest.TestCase):
    """tests/names/read.py with invented answers."""
    KEYS = "HKEY_CURRENT_USER\\AppEvents\\Schemes\\Apps\\"

    def setUp(self):
        there = tempfile.TemporaryDirectory()
        self.addCleanup(there.cleanup)
        self.here = Path(there.name)
        sys.path.insert(0, str(ROOT / "tests/names"))
        self.addCleanup(sys.path.remove, str(ROOT / "tests/names"))
        import read
        self.read = read
        lists = [(ROOT / "tests/names" / file).read_text().splitlines()[1:] for file, *_ in NAMES.values()]
        self.registry = "".join(f"{self.KEYS}{n.replace('/', chr(92))}\r\n    (Default)    REG_SZ    x\r\n{self.KEYS}{n.replace('/', chr(92))}\\.Current\r\n" for n in lists[0]).replace("\r", "")
        self.page = "<p>Version 0.2</p><p>1 Overview</p>" + "".join(f"<tr><td>{n}</td><td>x</td></tr>" for n in lists[1])

    def go(self, registry, page):
        for file, *_ in NAMES.values():
            (self.here / file).write_text("old\n")
        with mock.patch.object(self.read, "HERE", self.here), mock.patch.object(self.read, "run", lambda words: registry if "/s" in words else "CurrentBuild    REG_SZ    26300"), \
                mock.patch.object(self.read, "fetch", lambda address: page), mock.patch("builtins.print"):
            return self.read.main(), [(self.here / file).read_text().splitlines()[1:] for file, *_ in NAMES.values()]

    def test_whole_answers_give_the_lists(self):
        status, lists = self.go(self.registry, self.page)
        self.assertEqual((status, [len(names) for names in lists]), (0, [72, 125]))
        self.assertEqual(lists, [(ROOT / "tests/names" / file).read_text().splitlines()[1:] for file, *_ in NAMES.values()])

    def test_a_broken_answer_writes_nothing(self):
        half = len(self.page) // 2
        few = "<p>Version 0.2</p>" + "".join(f"<tr><td>{n}</td><td>x</td></tr>" for n in ("network-connectivity-lost", "desktop-login", "window-close", "game-computer-move"))
        for registry, page in ((self.registry, few), (self.registry, self.page.replace("<tr><td>window-close</td><td>x</td></tr>", "")), (self.registry, "<html>Version 0.2</html>"), ("", self.page), (self.registry, self.page[:half]), (self.registry, self.page[half:]), (self.registry[:2000], self.page),
                               (self.registry, self.page.replace("Version 0.2", "")), (self.registry, self.page.replace("window-close", "&lt;b&gt;"))):
            self.assertEqual(self.go(registry, page), (1, [[], []]))

    def test_a_full_disk_leaves_the_old_list(self):
        with mock.patch("os.fsync", side_effect=OSError(28, "No space left on device")), self.assertRaises(OSError):
            self.go(self.registry, self.page)
        self.assertEqual([p.read_text() for p in sorted(self.here.iterdir())], ["old\n", "old\n"])


class Page(unittest.TestCase):
    def setUp(self):
        there = tempfile.TemporaryDirectory()
        self.addCleanup(there.cleanup)
        self.root = Path(there.name)
        for name in ("tools", "source", "docs", "tests/names", "manifest.json", "family.json", "events.json", ".gitignore"):
            (shutil.copytree if (ROOT / name).is_dir() else shutil.copy)(ROOT / name, self.root / name)
        family = json.loads((self.root / "family.json").read_text())
        family["rows"] = [r for r in family["rows"] if r["name"] == "events"]
        self.assertEqual(len(family["rows"]), 1)
        (self.root / "family.json").write_text(json.dumps(family))
        self.page, self.map = self.root / "docs/events.md", self.root / "events.json"
        self.good = json.loads(self.map.read_text())
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)

    def look(self, *words):
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)     # only what git has as it is may be made again
        done = subprocess.run([sys.executable, "tools/drift.py", "--report", "report", *words], cwd=self.root, capture_output=True, text=True)
        [row] = json.loads((self.root / "report").read_text())
        return done.returncode, row["state"], row["repaired"], " ".join(row["faults"])

    def put(self, mapped):
        self.map.write_text(json.dumps(mapped))

    def test_a_changed_meaning_is_found_and_repaired(self):
        self.assertEqual(self.look()[:3], (0, "in step", []))
        self.good["events"][3]["means"] = "Another meaning"
        self.put(self.good)
        self.assertEqual(self.look()[:3], (1, "changed", []))
        self.assertEqual(self.look("--repair")[:3], (0, "changed", ["docs/events.md", "docs/use.md"]))
        self.assertIn("| Another meaning |", self.page.read_text())
        self.assertEqual(self.look()[:3], (0, "in step", []))

    def test_a_map_that_is_not_whole_is_named_and_not_written(self):
        old = self.page.read_bytes()
        first, silent = self.good["events"][0], next(i for i, r in enumerate(self.good["events"]) if "silent" in r)
        cases = [
            (lambda m: m["events"][0].pop("sound"), "desktop-open needs a sound or the reason"), (lambda m: m["events"][0].update(silent="Because."), "desktop-open needs a sound or the reason"),
            (lambda m: m["events"][0].update(left=True), "desktop-open is left to somebody else"), (lambda m: m["events"][silent].update(left=False), "is left to somebody else"),
            (lambda m: m["events"][silent].update(silent=" "), "needs a sound or the reason"), (lambda m: m["events"][silent].pop("silent"), "needs a sound or the reason"),
            (lambda m: m["events"][0].update(means=""), "desktop-open does not say what it means"), (lambda m: m["events"][0].pop("means"), "desktop-open does not say what it means"),
            (lambda m: m["events"][0].update(means="a | b"), "desktop-open does not say what it means"),
            (lambda m: m["events"][0].update(sound="chime"), "desktop-open gets chime, which is neither"), (lambda m: m["events"][0].update(sound="notify"), "no event has the sound startup"),
            (lambda m: m["events"][1].update(event=first["event"]), "desktop-open is there twice"), (lambda m: m["events"][0].update(event="Desktop Open"), "'Desktop Open' is no key"), (lambda m: m["events"][0].pop("event"), "None is no key"),
            (lambda m: m["events"][1]["linux"].append("desktop-login"), "desktop-login of linux is there twice"), (lambda m: m["events"][0].pop("windows"), "desktop-open has no list for windows"),
            (lambda m: m["events"][0].update(linux=[]), "desktop-login of linux has no event"), (lambda m: m["events"][0].update(linux=["desktop-logon"]), "desktop-logon is no name of linux"),
            (lambda m: m["events"].append({"event": "nothing", "means": "Nothing", "windows": [], "linux": [], "silent": "Nobody has it."}), "nothing is an event that no other system"),
            (lambda m: m["planned"].append("notify"), "notify is in manifest.json and still planned"), (lambda m: m["planned"].extend(["gong", "gong"]), "gong is planned twice"), (lambda m: m["planned"].append("gong"), "no event has the sound gong"),
            (lambda m: m["planned"].append("device_in"), "'device_in' is no name for a sound"), (lambda m: m.pop("planned"), "is not whole: KeyError"), (lambda m: m.update(events=[1]), "is not whole: AttributeError"),
        ]
        for change, what in cases:
            broken = copy.deepcopy(self.good)
            change(broken)
            self.put(broken)
            done = subprocess.run([sys.executable, "tools/events.py", "--write"], cwd=self.root, capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stderr), (1, ""), what)
            self.assertIn(what, done.stdout)
            self.assertEqual(self.page.read_bytes(), old, what)
        self.map.write_text("{")
        self.assertEqual(self.look("--repair")[:3], (1, "changed", []))
        self.assertEqual(self.page.read_bytes(), old)

    def test_a_sound_that_is_made_is_no_longer_planned(self):
        listed = json.loads((self.root / "manifest.json").read_text())
        listed["events"].pop("alarm", None)     # as before §7, whatever is made by now
        (self.root / "manifest.json").write_text(json.dumps(listed))
        self.good["uses"].pop("alarm", None)
        self.good["planned"] = [s for s in self.good["planned"] if s != "alarm"] + ["alarm"]
        self.put(self.good)
        self.look("--repair")
        self.assertIn("| `alarm`, not made yet |", self.page.read_text())
        listed["events"]["alarm"] = "SOUND_ALARM"
        (self.root / "manifest.json").write_text(json.dumps(listed))
        self.assertIn("alarm is in manifest.json and still planned", self.look("--repair")[3])
        self.good["planned"].remove("alarm")
        self.good["uses"]["alarm"] = "An alarm is due"
        self.put(self.good)
        self.assertEqual(self.look("--repair")[:3], (0, "changed", ["docs/events.md", "docs/use.md"]))
        self.assertIn("| `alarm` |\n", self.page.read_text())
        del listed["events"]["alarm"]
        (self.root / "manifest.json").write_text(json.dumps(listed))
        self.assertIn("alarm gets alarm, which is neither in manifest.json nor planned", self.look("--repair")[3])

    def test_a_full_disk_leaves_the_old_page(self):
        old = self.page.read_bytes()
        self.good["events"][0]["means"] = "Another meaning"
        self.put(self.good)
        with mock.patch.object(events, "ROOT", self.root), mock.patch.object(sys, "argv", ["events.py", "--write"]), mock.patch("os.fsync", side_effect=OSError(28, "No space left on device")), mock.patch("builtins.print") as said:
            self.assertEqual(events.main(), 1)
        self.assertIn("No space left on device", said.call_args[0][0])
        self.assertEqual(self.page.read_bytes(), old)
        self.assertEqual([p.name for p in self.page.parent.glob("*.part")], [])


if __name__ == "__main__":
    unittest.main()
