"""The sound schemes for Windows and the script that puts them in.

The script runs with -Test: in a registry branch and a folder of its own, never in those of the person who runs the tests.
Where there is no Windows, only what is in the ZIP is tested. For real it runs on GitHub alone: tests/windows/prove.py."""
import io
import itertools
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import unittest
import uuid
import zipfile
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "source"), str(ROOT)]
import windows_scheme     # noqa: E402
from look import read     # noqa: E402
from tests.test_linux import close     # noqa: E402

LISTED, ROWS = json.loads((ROOT / "manifest.json").read_bytes()), json.loads((ROOT / "events.json").read_bytes())["events"]
SETS = {"four-notes": "ImpossibleFourNotes", "endless-rise": "ImpossibleEndlessRise", "silk": "ImpossibleSilk"}
NAME, ZIP = windows_scheme.packed()
HOME = NAME.removesuffix(".zip")
SHELLS = [shell for shell in ("powershell.exe", "pwsh.exe") if shutil.which(shell)]
BRANCH = "HKCU\\Software\\Impossible Sounds Test"


def held(content=ZIP):
    with zipfile.ZipFile(io.BytesIO(content)) as opened:
        assert len(set(opened.namelist())) == len(opened.namelist())
        return {n.removeprefix(HOME + "/"): opened.read(n) for n in opened.namelist()}


def wanted():
    """{event of Windows: its sound, "" when it is silent on purpose}, worked out from events.json alone; what is left to the system is not in it."""
    want = {}
    for row in ROWS:
        if "left" not in row and ("silent" in row or row["sound"] in LISTED["events"]):
            for name in row["windows"]:
                want[name.replace("/", "\\")] = "" if "silent" in row or row["sound"] == "click" else row["sound"]
    return want


def wrong_plan(files):
    said = json.loads(files["scheme.json"])
    have, want = {e["event"]: e["sound"] for e in said["events"]}, wanted()
    wrong = [f"{e} is missing" for e in sorted(want.keys() - have.keys())] + [f"{e} does not belong there" for e in sorted(have.keys() - want.keys())]
    return wrong + [f"{e} plays {have[e] or 'nothing'}" for e in sorted(want.keys() & have.keys()) if have[e] != want[e]]


class Scheme(unittest.TestCase):
    def test_the_zip_has_each_event_and_each_sound(self):
        files = held()
        self.assertEqual(wrong_plan(files), [])
        self.assertEqual({s["id"]: s["key"] for s in json.loads(files["scheme.json"])["sets"]}, SETS)
        self.assertEqual(files.keys(), {"LICENSE.txt", "SHA256SUMS", "install.ps1", "scheme.json"} | {f"sounds/{s}/{e}.wav" for s in SETS for e in LISTED["events"]})
        self.assertEqual({e["event"]: e["asked"] for e in json.loads(files["scheme.json"])["events"] if e["asked"]}, dict.fromkeys((".Default\\CCSelect", ".Default\\MenuCommand"), "click"))
        self.assertEqual(files["SHA256SUMS"].decode().splitlines(), [f"{sha256(files[p]).hexdigest()}  {p}" for p in sorted(files) if p != "SHA256SUMS"])
        for s, event in itertools.product(SETS, LISTED["events"]):
            self.assertTrue(close(files[f"sounds/{s}/{event}.wav"], read(str(ROOT / f"sounds/{s}/masters/{event}.wav"))[0]), (s, event))
        self.assertEqual(windows_scheme.packed(), (NAME, ZIP))
        self.assertTrue(files["install.ps1"].isascii())     # Windows PowerShell 5.1 reads a file without a mark as an old code page

    def test_a_wrong_plan_is_named(self):
        def plan(change):
            files = held()
            said = json.loads(files["scheme.json"])
            change({e["event"]: e for e in said["events"]}, said["events"])
            return wrong_plan(files | {"scheme.json": json.dumps(said)})
        self.assertEqual(plan(lambda by, all: all.remove(by[".Default\\DeviceFail"])), [".Default\\DeviceFail is missing"])
        self.assertEqual(plan(lambda by, all: all.append({"event": ".Default\\Notification.Looping.Call", "sound": ""})), [".Default\\Notification.Looping.Call does not belong there"])
        self.assertEqual(len(plan(lambda by, all: (by[".Default\\DeviceConnect"].update(sound="device-out"), by[".Default\\DeviceDisconnect"].update(sound="device-in")))), 2)
        self.assertEqual(plan(lambda by, all: by[".Default\\MenuCommand"].update(sound="click")), [".Default\\MenuCommand plays click"])


def reg(*words, check=True):
    return subprocess.run(["reg.exe", *words], capture_output=True, check=check)


def windows_path(path):
    return str(path) if os.name == "nt" else subprocess.run(["wslpath", "-w", str(path)], capture_output=True, text=True, check=True).stdout.strip()


@unittest.skipUnless(SHELLS, "no Windows here")
class Install(unittest.TestCase):
    PERSON = ("HKCU\\AppEvents",)

    @classmethod
    def temporary(cls):
        said = subprocess.run([SHELLS[0], "-NoProfile", "-NonInteractive", "-Command", "[IO.Path]::GetTempPath(); Test-Path (Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'Impossible Sounds')"], capture_output=True, text=True, check=True).stdout.split("\n")
        path = said[0].strip()
        return Path(path) if os.name == "nt" else Path(subprocess.run(["wslpath", path], capture_output=True, text=True, check=True).stdout.strip()), said[1].strip()

    @classmethod
    def setUpClass(cls):
        cls.temp, cls.installed = cls.temporary()
        cls.sounds = cls.dump("HKCU\\AppEvents")

    @classmethod
    def tearDownClass(cls):
        assert cls.dump("HKCU\\AppEvents") == cls.sounds and cls.temporary()[1] == cls.installed, "the tests have changed the sounds of this computer"

    @classmethod
    def dump(cls, key):
        """The branch as reg.exe writes it."""
        file = cls.temp / f"{uuid.uuid4().hex}.reg"
        try:
            reg("export", key, windows_path(file.parent) + "\\" + file.name, "/y")
            return file.read_text(encoding="utf-16")
        finally:
            file.unlink(missing_ok=True)

    def setUp(self):
        self.name = uuid.uuid4().hex
        self.key, self.given, self.place = f"{BRANCH}\\{self.name}", self.temp / f"given {self.name}", self.temp / "Impossible Sounds Test" / self.name
        self.addCleanup(self.clean)
        self.given.mkdir()
        with zipfile.ZipFile(io.BytesIO(ZIP)) as opened:
            opened.extractall(self.given)
        self.script = self.given / HOME / "install.ps1"
        self.there = windows_path(self.temp).rstrip("\\") + "\\Impossible Sounds Test\\" + self.name
        self.seed()

    def clean(self):
        shutil.rmtree(self.given, ignore_errors=True)
        shutil.rmtree(self.place, ignore_errors=True)
        reg("delete", self.key, "/f", check=False)
        try:
            self.place.parent.rmdir()
        except OSError:
            pass     # another test is still at work
        if not reg("query", BRANCH, check=False).stdout.strip():     # empty: a test beside this one has its branch in it
            reg("delete", BRANCH, "/f", check=False)

    def seed(self):
        """A Windows of its own: every kind of event with a value, with an empty one, with none and with no key at all."""
        lines, text = ["Windows Registry Editor Version 5.00", "", f"[{self.key}\\Schemes]".replace("HKCU", "HKEY_CURRENT_USER"), '@="Mine"', "", f"[{self.key}\\Schemes\\Names\\Mine]".replace("HKCU", "HKEY_CURRENT_USER"), '@="My own"', ""], {}
        events = sorted(wanted()) + [f".Default\\Notification.Looping.Call{n}" for n in ("", 2, 3, 4)] + [f"sapisvr\\{n}" for n in ("HubOnSound", "HubOffSound", "MisrecoSound", "PanelSound")] + [f"Other Program\\{n}" for n in "abcd"]
        for n, event in enumerate(e for e in events if e != ".Default\\ShowBand"):     # one that this Windows does not have
            home = f"[{self.key}\\Schemes\\Apps\\{event}".replace("HKCU", "HKEY_CURRENT_USER")
            path = f"%SystemRoot%\\media\\{n}.wav"
            wide = ",".join(f"{b:02x}" for b in (path + "\0").encode("utf-16-le"))
            lines += {0: [home + "\\.Current]", f"@=hex(2):{wide}", home + "\\.Default]", '@="C:\\\\old.wav"'], 1: [home + "\\.Current]", '@=""'], 2: [home + "\\.Current]"], 3: [home + "]"]}[n % 4] + [""]
        self.load("\n".join(lines))

    def load(self, text):
        file = self.given / "seed.reg"
        file.write_text(text.replace("\n", "\r\n"), encoding="utf-16", newline="")
        reg("import", windows_path(file))

    def branch(self):
        """Without the order of the values of a key, which says when each was written and nothing else."""
        keys = [part.split("\n") for part in self.dump(self.key).replace("\\\n  ", "").strip().split("\n\n")]
        return "\n\n".join("\n".join(part[:1] + sorted(part[1:])) for part in keys)

    def tree(self):
        return self.branch(), {str(p.relative_to(self.place)): p.read_bytes() if p.is_file() else None for p in sorted(self.place.rglob("*"))} if self.place.exists() else None

    def equal(self, want):
        """The registry and the files are what they were; otherwise it says which lines differ."""
        have = self.tree()
        lines = sorted(set(have[0].split("\n")) ^ set(want[0].split("\n")))[:6]
        files = sorted(k for k in (have[1] or {}).keys() | (want[1] or {}).keys() if (have[1] or {}).get(k, 0) != (want[1] or {}).get(k, 0))[:6]
        self.assertTrue(have == want, f"the registry differs in {lines}, the files in {files}, {have[1] is None} {want[1] is None} {len(have[0])} {len(want[0])}")

    def values(self):
        """{key below the branch: its value as reg.exe writes it, None without one}"""
        parts = re.split(r"(?m)^\[HKEY_CURRENT_USER\\Software\\Impossible Sounds Test\\" + self.name + r"\\?(.*)\]$", self.dump(self.key))
        return {path.removeprefix("Schemes").lstrip("\\"): (re.search(r"(?m)^@=((?:.*\\\n)*.*)$", body) or [None, None])[1] for path, body in zip(parts[1::2], parts[2::2])}

    def run_it(self, *words, code=0, shell=SHELLS[0] if SHELLS else None, script=None):
        done = subprocess.run([shell, "-NoProfile", "-NonInteractive", "-File", windows_path(script or self.script), *words, "-Test", self.name], capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def held_apart(self, before, chosen):
        """What is wrong in the registry after the set was put in."""
        now, want, wrong = self.values(), wanted(), []
        path = lambda s, sound: '"' + f"{self.there}\\{LISTED_VERSION}\\sounds\\{s}\\{sound}.wav".replace("\\", "\\\\") + '"' if sound else '""'
        if now[""] != f'"{SETS[chosen]}"':
            wrong.append(f"the scheme is {now['']}")
        for s, key in SETS.items():
            if now.get(f"Names\\{key}") != f'"Impossible Sounds: {next(x["title"] for x in LISTED["sets"] if x["id"] == s)}"':
                wrong.append(f"{key} has no name")
        for event in {"\\".join(k.split("\\")[1:3]) for k in before if k.startswith("Apps\\") and k.count("\\") >= 2}:
            old = before.get(f"Apps\\{event}\\.Current")
            for s, key in SETS.items():
                right = path(s, want[event]) if event in want else old or '""'
                if now.get(f"Apps\\{event}\\{key}") != right:
                    wrong.append(f"{event} in {s} is {now.get(f'Apps\\{event}\\{key}')}, has to be {right}")
            right = path(chosen, want[event]) if event in want else old
            if now.get(f"Apps\\{event}\\.Current") != right:
                wrong.append(f"{event} plays {now.get(f'Apps\\{event}\\.Current')}, has to be {right}")
        if {k for k in now if k.count("\\") == 2} != {k for k in before if k.count("\\") == 2}:
            wrong.append("there are events that this Windows does not have")
        return wrong

    def test_in_and_out_again(self):
        for shell in SHELLS:
            with self.subTest(shell):
                before, values = self.tree(), self.values()
                for s in ("silk", "four-notes", "endless-rise", "silk"):
                    self.assertIn(f"Chosen: {s}", self.run_it("-Set", s, shell=shell))
                    self.assertEqual(self.held_apart(values, s), [])
                for path, content in held().items():
                    self.assertEqual((self.place / LISTED_VERSION / path).read_bytes(), content)
                self.run_it("-Remove", shell=shell)
                self.equal(before)
                self.assertIn("nothing to take out", self.run_it("-Remove", shell=shell))
                self.equal(before)

    def test_another_of_the_three_chosen_in_the_window(self):
        """Windows then takes the value of the scheme for every event that its window shows; the others keep the set from before."""
        before, values = self.dump(self.key), self.values()
        self.run_it("-Set", "silk")
        chosen = "four-notes"
        lines = ["Windows Registry Editor Version 5.00", "", f"[{self.key}\\Schemes]".replace("HKCU", "HKEY_CURRENT_USER"), f'@="{SETS[chosen]}"', ""]
        for key, value in self.values().items():
            if key.endswith("\\" + SETS[chosen]) and key.startswith("Apps\\") and key.split("\\")[2] not in HIDDEN:
                lines += [f"[{self.key}\\Schemes\\{key.rpartition(chr(92))[0]}\\.Current]".replace("HKCU", "HKEY_CURRENT_USER"), f"@={value}", ""]
        self.load("\n".join(lines))
        wrong = [w for w in self.held_apart(values, chosen) if "None" not in w]
        self.assertEqual([w for w in wrong if w.split()[0].rpartition("\\")[2] not in HIDDEN], [])
        self.assertTrue(any("Looping.Alarm" in w for w in wrong))     # the mix that a person then has
        self.run_it("-Set", "endless-rise")
        self.run_it("-Remove")
        after = self.values()
        for key, value in values.items():     # an event without a value has an empty one now: that was Windows
            self.assertIn(after.get(key), (value, '""') if value is None else (value,), key)
        self.assertNotIn(self.name + "\\\\", self.dump(self.key).replace(self.key, ""))
        self.assertIsNotNone(before)

    def test_what_is_the_person_s_own_stays(self):
        self.run_it("-Set", "silk")
        own = '"' + f"{self.there}\\{LISTED_VERSION}\\sounds\\silk\\click.wav".replace("\\", "\\\\") + '"'
        also = own.replace("click", "message")
        home = f"[{self.key}\\Schemes\\".replace("HKCU", "HKEY_CURRENT_USER")
        self.load("\n".join(["Windows Registry Editor Version 5.00", "", home + "Names\\Copy]", '@="A copy"', "", home + "Apps\\.Default\\DeviceFail\\Copy]", f"@={also}", "", home + "Apps\\Other Program\\a\\.Current]", f"@={own}", "",
                             home + "Apps\\.Default\\DeviceConnect\\.Current]", '@="C:\\\\mine.wav"', ""]))
        (self.place / "mine.txt").write_text("mine")
        said = self.run_it("-Remove")
        for name in ("click", "message"):
            self.assertIn(f"silk\\{name}.wav", said)
        now, files = self.values(), {p.relative_to(self.place).as_posix() for p in self.place.rglob("*") if p.is_file()}
        self.assertEqual([now[k] for k in ("Names\\Copy", "Apps\\.Default\\DeviceFail\\Copy", "Apps\\Other Program\\a\\.Current", "Apps\\.Default\\DeviceConnect\\.Current", "")], ['"A copy"', also, own, '"C:\\\\mine.wav"', '"Mine"'])
        home = f"{LISTED_VERSION}/"
        self.assertEqual(files, {"mine.txt", "Impossible Sounds.txt", home + "SHA256SUMS", home + "sounds/silk/click.wav", home + "sounds/silk/message.wav"})
        for name in ("click", "message"):
            self.assertEqual((self.place / home / f"sounds/silk/{name}.wav").read_bytes(), held()[f"sounds/silk/{name}.wav"])
        self.run_it("-Set", "silk")     # and in again on top of what stayed
        self.assertEqual(now[""], '"Mine"')

    def test_a_click_that_the_person_asked_for(self):
        """The person gives the event our click. It follows the set, and it is theirs when the rest goes."""
        click = lambda s: '"' + f"{self.there}\\{LISTED_VERSION}\\sounds\\{s}\\click.wav".replace("\\", "\\\\") + '"'
        self.run_it("-Set", "silk")
        self.load("\n".join(["Windows Registry Editor Version 5.00", "", f"[{self.key}\\Schemes\\Apps\\.Default\\CCSelect\\.Current]".replace("HKCU", "HKEY_CURRENT_USER"), f"@={click('silk')}", ""]))
        self.run_it("-Set", "four-notes")
        now = self.values()
        self.assertEqual([now[f"Apps\\.Default\\{e}"] for e in ("CCSelect\\.Current", "MenuCommand\\.Current", "CCSelect\\ImpossibleFourNotes")], [click("four-notes"), '""', '""'])
        self.assertIn("four-notes\\click.wav", self.run_it("-Remove"))
        self.assertEqual(self.values()["Apps\\.Default\\CCSelect\\.Current"], click("four-notes"))
        self.assertEqual([p.name for p in self.place.rglob("*.wav")], ["click.wav"])

    def test_the_guide_does_what_it_says(self):
        """The commands of docs/windows.md, one block after the other, from the ZIP, marked as Windows marks a download."""
        steps = dict(re.findall(r"<!-- run:([a-z-]+) -->\n```\n(.*?)```", (ROOT / "docs/windows.md").read_text(encoding="utf-8"), re.S))
        self.assertEqual(list(steps), ["unpack", "install", "folder", "remove"])
        self.assertTrue(steps["unpack"].startswith("cd ~\\Downloads\n"))
        self.assertIn(' "$env:LOCALAPPDATA\\Impossible Sounds\\', steps["folder"])
        down = self.given / "down"
        down.mkdir()
        (down / NAME).write_bytes(ZIP)
        before = self.tree()
        for shell in SHELLS:
            with self.subTest(shell):
                policy = "(Get-ExecutionPolicy -List | Out-String)"
                text = "\n".join(["$ErrorActionPreference = 'Stop'",
                                  "if ($PSVersionTable.PSVersion.Major -eq 5) { $env:PSModulePath = [Environment]::GetEnvironmentVariable('PSModulePath', 'Machine') }",     # as in a window of its own, not that of a PowerShell 7 around the test
                                  f"cd '{windows_path(down)}'", f"Set-Content -Path '{NAME}' -Stream Zone.Identifier -Value \"[ZoneTransfer]`r`nZoneId=3\"", f"$was = {policy}",
                                  steps["unpack"].split("\n", 1)[1], *(line + f" -Test {self.name}\nif ($LASTEXITCODE) {{ throw 'the script failed' }}" for line in steps["install"].splitlines()),
                                  steps["folder"].replace("explorer ", "$found = ").replace("$env:LOCALAPPDATA\\Impossible Sounds", self.there), "if (-not (Test-Path (Join-Path $found.FullName 'silk\\click.wav'))) { throw 'no click there' }",
                                  "'values follow'", "$null = [Console]::In.ReadLine()", *(line + f" -Test {self.name}" for line in steps["remove"].splitlines()), f"if ($was -ne {policy}) {{ throw 'the policy changed' }}", "'done'"])
                (self.given / "guide.ps1").write_text(text, encoding="ascii")
                run = subprocess.Popen([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", windows_path(self.given / "guide.ps1")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                said = []
                for line in run.stdout:
                    said.append(line)
                    if "values follow" in line:
                        break
                chosen = self.values()[""] if run.poll() is None else None
                said += run.communicate("\n", timeout=60)[0].splitlines()
                self.assertEqual((run.returncode, said[-1].strip(), chosen), (0, "done", '"ImpossibleFourNotes"'), "".join(said))
                self.equal(before)
                shutil.rmtree(down / "sounds-for-windows")

    def test_a_scheme_chosen_since_stays(self):
        self.run_it("-Set", "silk")
        home = f"[{self.key}\\Schemes".replace("HKCU", "HKEY_CURRENT_USER")
        self.load("\n".join(["Windows Registry Editor Version 5.00", "", home + "]", '@="Other"', "", home + "\\Apps\\.Default\\Open\\.Current]", '@="C:\\\\open.wav"', ""]))
        self.run_it("-Remove")
        self.assertEqual((self.values()[""], self.values()["Apps\\.Default\\Open\\.Current"]), ('"Other"', '"C:\\\\open.wav"'))

    def test_what_is_not_from_here_is_refused(self):
        self.place.mkdir(parents=True)
        (self.place / "mine.txt").write_text("mine")
        before = self.tree()
        self.assertIn("is not from here. Nothing was changed", self.run_it("-Set", "silk", code=1))
        self.equal(before)
        shutil.rmtree(self.place)
        reg("add", f"{self.key}\\Schemes\\Names\\ImpossibleSilk", "/ve", "/d", "Mine", "/f")
        before = self.tree()
        self.assertIn("is not from here. Nothing was changed", self.run_it("-Set", "four-notes", code=1))
        self.assertIn("nothing to take out", self.run_it("-Remove"))
        self.equal(before)

    def test_words_that_mean_nothing_change_nothing(self):
        before = self.tree()
        for words, what in (((), "Say which set"), (("-Set", "copper"), "There is no set copper"), (("-Set", "silk", "-Remove"), "Say which set"), (("-Set", "silk", "four-notes"), "Say which set"), (("-Set", "Silk"), "There is no set Silk")):
            self.assertIn(what, " ".join(self.run_it(*words, code=1).split()))
        self.equal(before)

    def test_a_damaged_download_is_refused(self):
        before = self.tree()
        for path in ("sounds/silk/click.wav", "scheme.json", "SHA256SUMS"):
            file = self.script.parent / path
            right = file.read_bytes()
            for change in (file.unlink, lambda: file.write_bytes(right[:-3] + b"000")):
                change()
                self.assertIn("Nothing was changed", self.run_it("-Set", "silk", code=1))
                self.equal(before)
                file.write_bytes(right)

    def broken(self, at, how):
        """A copy of the script that fails, or is killed, at a step: a copy, a move, a write into a file or the registry."""
        text = self.script.read_text()
        steps = 'function Step { $script:steps = 1 + $script:steps; [IO.File]::WriteAllText("$here\\steps", "$script:steps"); if ($script:steps -eq %d) { %s } }\n$script:steps = 0\n' % (
            at, "throw 'There is not enough space on the disk.'" if how == "full" else "[Diagnostics.Process]::GetCurrentProcess().Kill(); Start-Sleep 5")
        text = text.replace("$here = Split-Path -Parent $MyInvocation.MyCommand.Path\n", "$here = Split-Path -Parent $MyInvocation.MyCommand.Path\n" + steps)
        for place in ("    [IO.File]::Copy(", "    [IO.Directory]::Move(", "    $key = $user.CreateSubKey(", "    $new = \"$path.new\"", "function Remove-Key([string]$path) { ", "; [IO.Directory]::Move($home_", "    [IO.File]::Delete($before)", "    [IO.File]::Delete($note)", "    $stay = Clear-Files ''"):
            self.assertIn(place, text)
            text = text.replace(place, place[:len(place) - len(place.lstrip("; "))] + "Step; " + place.lstrip("; ") if not place.startswith("function") else place + "Step; ")
        script = self.script.with_name("broken.ps1")
        script.write_text(text)
        return script

    def steps(self, *words):
        self.run_it(*words, script=self.broken(0, "full"))
        return int((self.script.parent / "steps").read_text())

    def some(self, many):
        """The first and the last steps, and some between: each start costs a second."""
        return sorted({1, 2, many // 5, many // 3, many // 2, many * 2 // 3, many - 2, many - 1, many} - {0})

    def test_a_step_that_fails_changes_nothing(self):
        before = self.tree()
        many = self.steps("-Set", "silk")
        inside, out = self.tree(), self.steps("-Remove")
        self.equal(before)
        self.assertGreater(min(many, out), 100)
        for at in self.some(many):
            with self.subTest("in", at=at):
                said = self.run_it("-Set", "silk", script=self.broken(at, "full"), code=1)
                self.assertIn("not enough space", said)
                self.equal(before)
        self.run_it("-Set", "silk")
        self.equal(inside)
        for at in self.some(out - 3):     # after that the settings are right, and only files are left
            with self.subTest("out", at=at):
                self.assertIn("not enough space", self.run_it("-Remove", script=self.broken(at, "full"), code=1))
                self.equal(inside)

    def test_a_run_that_was_killed_is_put_right_by_the_next(self):
        before, values = self.tree(), self.values()
        many = self.steps("-Set", "silk")
        out = self.steps("-Remove")
        for at in self.some(many):
            for next_one in ("-Remove", "-Set"):
                with self.subTest("in", at=at, then=next_one):
                    self.run_it("-Set", "silk", script=self.broken(at, "killed"), code=KILLED)
                    if next_one == "-Set":
                        self.run_it("-Set", "four-notes")
                        self.assertEqual(self.held_apart(values, "four-notes"), [])
                    self.run_it("-Remove")
                    self.equal(before)
        for at in self.some(out):
            with self.subTest("out", at=at):
                self.run_it("-Set", "silk")
                self.run_it("-Remove", script=self.broken(at, "killed"), code=KILLED)
                self.run_it("-Remove")
                self.equal(before)

    def beside(self, command):
        """A PowerShell that does something and holds on until the test is over."""
        other = subprocess.Popen([SHELLS[0], "-NoProfile", "-NonInteractive", "-Command", command + "; 'ready'; [Console]::In.ReadLine() | Out-Null"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.assertEqual(other.stdout.readline().strip(), "ready")
        return other

    def test_a_file_that_a_program_has_open(self):
        before = self.tree()
        self.run_it("-Set", "silk")
        file = f"{self.there}\\{LISTED_VERSION}\\sounds\\silk\\click.wav"
        other = self.beside(f"$f = [IO.File]::Open('{file}', 'Open', 'Read', 'None')")
        try:
            inside = self.dump(self.key)
            self.assertIn("The sounds were not put in", self.run_it("-Set", "four-notes", code=1))
            self.assertEqual(self.dump(self.key), inside)
            self.assertIn(file, self.run_it("-Remove"))
            self.assertEqual(self.branch(), before[0])
        finally:
            other.communicate("\n", timeout=20)
        self.run_it("-Remove")
        self.equal(before)

    def test_a_file_that_the_person_changed_stays(self):
        self.run_it("-Set", "silk")
        changed = self.place / LISTED_VERSION / "sounds/silk/message.wav"
        changed.write_bytes(b"mine")
        for words in (("-Set", "silk"), ("-Remove",)):     # put in once more, and out
            self.assertIn("silk\\message.wav", self.run_it(*words))
            self.assertEqual([p.read_bytes() for p in self.place.rglob("message.wav") if p.stat().st_size == 4], [b"mine"])
        self.assertEqual([p.name for p in self.place.rglob("*.wav")], ["message.wav"])

    def test_a_second_run_changes_nothing(self):
        before = self.tree()
        other = self.beside(f"$m = New-Object Threading.Mutex $true, 'Local\\Impossible Sounds {self.name}'".replace("\\\\", "\\"))
        try:
            for words in (("-Set", "silk"), ("-Remove",)):
                self.assertIn("Another run of this script is still going", self.run_it(*words, code=1))
            self.equal(before)
        finally:
            other.communicate("\n", timeout=20)
        self.run_it("-Set", "silk")

    def test_a_key_that_may_not_be_written(self):
        deny = "$k = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('%s', 'ReadWriteSubTree', 'ChangePermissions,ReadKey'); $a = $k.GetAccessControl(); $r = New-Object Security.AccessControl.RegistryAccessRule([Security.Principal.WindowsIdentity]::GetCurrent().User, 'SetValue,CreateSubKey', 'Deny'); $a.%s($r) | Out-Null; $k.SetAccessControl($a)"
        path = f"Software\\Impossible Sounds Test\\{self.name}\\Schemes\\Apps\\.Default\\SystemHand\\.Current"
        reg("add", "HKCU\\" + path, "/f")
        before = self.tree()
        change = lambda what: subprocess.run([SHELLS[0], "-NoProfile", "-NonInteractive", "-Command", deny % (path, what)], check=True, capture_output=True)
        change("AddAccessRule")
        self.assertIn("They are as they were", self.run_it("-Set", "silk", code=1))
        self.equal(before)
        change("RemoveAccessRule")
        self.run_it("-Set", "silk")
        inside = self.tree()
        change("AddAccessRule")
        self.assertIn("They are as they were", self.run_it("-Remove", code=1))
        self.equal(inside)
        change("RemoveAccessRule")
        self.run_it("-Remove")
        self.equal(before)


HIDDEN = {"WindowsLogon", "WindowsLogoff", "SystemExit", "WindowsUnlock"} | {f"Notification.Looping.{what}{n}" for what in ("Alarm", "Call") for n in ("", *range(2, 11))}     # ExcludeFromCPL in EventLabels
LISTED_VERSION = json.loads((ROOT / "family.json").read_bytes())["version"]
KILLED = 4294967295 if os.name == "nt" else 255


class Proof(unittest.TestCase):
    def test_it_starts_on_a_computer_of_github_only(self):
        proof = runpy.run_path(str(ROOT / "tests/windows/prove.py"))
        for env, right in (({}, False), ({"GITHUB_ACTIONS": "true"}, False), ({"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "self-hosted"}, False), ({"RUNNER_ENVIRONMENT": "github-hosted"}, False), ({"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted"}, True)):
            self.assertIs(proof["nobodys"](env), right, env)
        text = (ROOT / "tests/windows/prove.py").read_text(encoding="utf-8")
        body = text[text.index("def main():"):]
        self.assertLess(body.index("if not nobodys(os.environ):"), body.index("try:"))     # before anything is done

if __name__ == "__main__":
    unittest.main()
