"""The themes for Linux and the script that puts them in. What the desktops play is proven in containers: tests/linux/prove.py."""
import base64
import hashlib
import io
import json
import os
import shutil
import signal
import struct
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from pathlib import Path, PurePosixPath
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "source")]
import linux_theme     # noqa: E402
from look import read     # noqa: E402

LISTED, ROWS = json.loads((ROOT / "manifest.json").read_bytes()), json.loads((ROOT / "events.json").read_bytes())["events"]
SETS = [s["id"] for s in LISTED["sets"]]
NAME, ARCHIVE = linux_theme.packed()


def frames(wav):
    """(left and right of a 16-bit WAV, as whole numbers), read here and not by the tool."""
    assert wav[:4] == b"RIFF" and struct.unpack_from("<I", wav, 4)[0] == len(wav) - 8 and wav[8:16] == b"WAVEfmt " and wav[36:40] == b"data"
    assert struct.unpack_from("<IHHIIHHxxxxI", wav, 16) == (16, 1, 2, 48000, 192000, 4, 16, len(wav) - 44)
    return np.frombuffer(wav, "<i2", offset=44).reshape(-1, 2).T.astype(int)


def held(archive=ARCHIVE):
    """{path in the archive: bytes, or the name a link has}"""
    with tarfile.open(fileobj=io.BytesIO(archive)) as opened:
        members = opened.getmembers()
        assert len({m.name for m in members}) == len(members) and all(m.isfile() or m.issym() for m in members)
        return {m.name.partition("/")[2]: m.linkname if m.issym() else opened.extractfile(m).read() for m in members}


def wrong_names(files):
    """What is wrong with the names of the themes, worked out from events.json alone."""
    wrong = []
    for s in SETS:
        home, want = f"sounds/impossible-{s}/stereo/", {}
        for row in ROWS:
            for name in row["linux"]:
                if "left" in row:
                    continue
                if "silent" in row:
                    want[f"{name}.disabled"] = None
                elif row["sound"] in LISTED["events"]:
                    want[f"{name}.wav"] = row["sound"]
        have = {p.removeprefix(home): c for p, c in files.items() if p.startswith(home)}
        wrong += [f"{s}: {n} is missing" for n in sorted(want.keys() - have.keys())] + [f"{s}: {n} belongs to nothing" for n in sorted(have.keys() - want.keys())]
        for name in sorted(want.keys() & have.keys()):
            content = have[name]
            if isinstance(content, str):
                content = have.get(content) if "/" not in content else None
                if not isinstance(content, bytes):
                    wrong.append(f"{s}: {name} leads nowhere")
                    continue
            if want[name] is None:
                wrong += [f"{s}: {name} is not empty"] * bool(content)
                continue
            master, _ = read(str(ROOT / f"sounds/{s}/masters/{want[name]}.wav"))
            wrong += [f"{s}: {name} is not {want[name]}"] * (not close(content, master))
    return wrong


def close(content, master):
    """Is it the master, frame for frame, side for side, and never more than half a step of 16 bits away?"""
    if len(content) < 44:
        return False
    got, want = frames(content), np.rint(master * 2 ** 23).astype(int)
    return got.shape == want.shape and np.abs(got * 256 - want).max() <= 128


class Theme(unittest.TestCase):
    def test_every_name_has_its_sound_and_nothing_else_is_there(self):
        files = held()
        self.assertEqual(wrong_names(files), [])
        self.assertEqual({p for p in files if not p.startswith("sounds/")}, {"install.sh", "LICENSE.txt", "SHA256SUMS"})
        self.assertEqual({p for p in files if p.startswith("sounds/") and "/stereo/" not in p}, {f"sounds/impossible-{s}/{n}" for s in SETS for n in ("index.theme", "SHA256SUMS")})
        self.assertFalse([p for p in files if PurePosixPath(p).is_absolute() or ".." in PurePosixPath(p).parts])
        for s in LISTED["sets"]:
            page = files[f"sounds/impossible-{s['id']}/index.theme"].decode()
            for line in ("[Sound Theme]", f"Name=Impossible Sounds: {s['title']}", "Inherits=freedesktop", "Directories=stereo", "[stereo]", "OutputProfile=stereo"):
                self.assertIn(line, page.splitlines())
            sounds = [c for p, c in files.items() if p.startswith(f"sounds/impossible-{s['id']}/stereo/") and p.endswith(".wav") and isinstance(c, bytes)]
            self.assertEqual(len(sounds), len(set(sounds)))     # nothing is there twice

    def test_a_wrong_name_is_named(self):
        home = "sounds/impossible-silk/stereo/"
        for change, what in ((lambda f: f.pop(home + "trash-empty.wav"), "trash-empty.wav is missing"), (lambda f: f.update({home + "trash-empty.wav": "gone.wav"}), "trash-empty.wav leads nowhere"),
                             (lambda f: f.update({home + "trash-empty.wav": "../../impossible-four-notes/stereo/trash-empty.wav"}), "trash-empty.wav leads nowhere"), (lambda f: f.pop(home + "window-new.disabled"), "window-new.disabled is missing"),
                             (lambda f: f.update({home + "door-chime.wav": b""}), "door-chime.wav belongs to nothing"),
                             (lambda f: f.update({home + "device-added.wav": f[home + "device-removed.wav"], home + "device-removed.wav": f[home + "device-added.wav"]}), "device-added.wav is not device-in")):
            files = held()
            change(files)
            self.assertTrue(any(what in w for w in wrong_names(files)), what)

    def test_a_planned_sound_has_no_name(self):
        with tempfile.TemporaryDirectory() as place:
            root = Path(place)
            for name in ("LICENSE", "family.json", "manifest.json", "install", "sounds"):
                (shutil.copytree if (ROOT / name).is_dir() else shutil.copy)(ROOT / name, root / name)
            rows = json.loads((ROOT / "events.json").read_bytes())
            next(r for r in rows["events"] if r["event"] == "alarm")["sound"] = "door-chime"
            (root / "events.json").write_text(json.dumps(rows))
            self.assertFalse([p for p in linux_theme.files(root) if "alarm-clock-elapsed" in p])

    def test_a_file_is_its_master_in_sixteen_bits(self):
        name = "sounds/impossible-silk/stereo/message-new-instant.wav"
        right, (master, _) = held()[name], read(str(ROOT / "sounds/silk/masters/message.wav"))
        self.assertTrue(close(right, master))
        short = right[:4] + struct.pack("<I", len(right) - 12) + right[8:40] + struct.pack("<I", len(right) - 48) + right[44:-4]
        turned = right[:44] + frames(right)[::-1].T.astype("<i2").tobytes()
        louder = right[:44] + (frames(right).T + 1).astype("<i2").tobytes()
        for what, wav in (("a frame less", short), ("the sides changed", turned), ("a step too loud", louder)):
            self.assertFalse(close(wav, master), what)

    def test_the_rounding_has_no_exception(self):
        steps = [-2 ** 23, -2 ** 23 + 127, -2 ** 23 + 128, -385, -384, -129, -128, -127, -1, 0, 1, 127, 128, 383, 384, 2 ** 23 - 129, 2 ** 23 - 128, 2 ** 23 - 1]
        raw = b"".join(struct.pack("<i", v)[:3] for v in steps)
        head = lambda size: b"RIFF" + struct.pack("<I", 36 + size) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 2, 48000, 288000, 6, 24) + b"data" + struct.pack("<I", size)
        self.assertEqual(frames(linux_theme.sixteen(head(len(raw)) + raw)).T.ravel().tolist(), [min((v + 128) // 256, 32767) for v in steps])
        for wav in (b"", raw, head(len(raw)) + raw[:-1], head(len(raw)).replace(struct.pack("<H", 24), struct.pack("<H", 16)) + raw):
            self.assertRaises((linux_theme.Refused, struct.error), linux_theme.sixteen, wav)

    def test_the_archive_is_the_same_every_time(self):
        self.assertEqual(linux_theme.packed(), (NAME, ARCHIVE))


FAKE = {     # the settings of the desktops, each in a file of its own
    "gsettings": '''case "$1 $3" in
"get theme-name")     # what the person chose, what the administrator chose, or the default of the list that is asked
    case $2 in org.gnome.desktop.sound) none="'Yaru'" ;; *) [ -s "$GSETTINGS_SCHEMA_DIR/gschemas.compiled" ] || exit 1; none="'nobody chose'" ;; esac
    if [ -f "$HOME/.gnome" ]; then cat "$HOME/.gnome"; elif [ -f "$HOME/.admin" ]; then cat "$HOME/.admin"; else echo "$none"; fi ;;
"get event-sounds") echo true ;;
"set theme-name") [ ! -e "$HOME/.stuck" ] || exit 0; case $4 in "'"*) echo "$4" ;; *) echo "'$4'" ;; esac >"$HOME/.gnome" ;;
"reset theme-name") rm -f "$HOME/.gnome" ;;
*) exit 1 ;; esac''',
    "kwriteconfig6": '''f=$HOME/.config/kdeglobals; mkdir -p "$HOME/.config"; touch "$f"; grep -v "^Theme=\\|^\\[Sounds\\]" "$f" >"$f.new" || true
[ "$7" = --delete ] || printf '[Sounds]\\nTheme=%s\\n' "$7" >>"$f.new"; mv "$f.new" "$f"''',
    "kreadconfig6": "echo true",
}


@unittest.skipIf(os.name == "nt", "the script is for Linux")
class Install(unittest.TestCase):
    """install.sh in a home of its own, with settings of its own: never those of the person who runs the tests."""

    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root = Path(place.name)
        self.home, self.tools = self.root / "home", self.root / "tools"
        self.home.mkdir()
        self.tools.mkdir()
        for name in ("sh", "env", "cp", "mv", "rm", "rmdir", "mkdir", "mktemp", "dirname", "sed", "grep", "awk", "cat", "ls", "touch", "sha256sum", "sleep", "kill", "find", "sort", "tr", "flock", "base64"):
            (self.tools / name).symlink_to(shutil.which(name))
        for name, script in FAKE.items():
            self.tool(name, script)
        with tarfile.open(fileobj=io.BytesIO(ARCHIVE)) as opened:
            opened.extractall(self.root, filter="data")
        self.given = self.root / NAME.removesuffix(".tar.gz")
        self.place = self.home / ".local/share/sounds"

    def tool(self, name, script):
        (self.tools / name).unlink(missing_ok=True)
        (self.tools / name).write_text("#!/bin/sh\n" + script + "\n")
        (self.tools / name).chmod(0o755)

    def run_it(self, *words, code=0, before=""):
        done = subprocess.run(["/bin/sh", "-c", f'{before}\nexec sh "$@"', "x", self.given / "install.sh", *words], env={"HOME": str(self.home), "PATH": str(self.tools)}, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def tree(self):
        return {str(p.relative_to(self.home)): os.readlink(p) if p.is_symlink() else p.read_bytes() if p.is_file() else None for p in sorted(self.home.rglob("*"))}

    def kde(self):
        """{(group, key): value} of kdeglobals, or None."""
        file, group, found = self.home / ".config/kdeglobals", "", {}
        if not file.exists():
            return None
        for line in file.read_text().splitlines():
            if line.startswith("["):
                group = line
            elif line:
                key, _, value = line.partition("=")
                self.assertNotIn((group, key), found)
                found[group, key] = value
        return found

    def chosen(self):
        gnome, kde = self.home / ".gnome", self.home / ".config/kdeglobals"
        return gnome.read_text().strip() if gnome.exists() else None, kde.read_text() if kde.exists() else None

    def whole(self, chosen="silk"):
        """Everything of the archive is there, nothing is left lying about, and this set is chosen."""
        there = {str(p.relative_to(self.place)) for p in self.place.rglob("*") if not p.is_dir()}
        self.assertEqual(there, {p.removeprefix("sounds/") for p in held() if p.startswith("sounds/")} | {".impossible-before"})
        self.assertEqual((self.chosen()[0], f"Theme=impossible-{chosen}\n" in self.chosen()[1]), (f"'impossible-{chosen}'", True))

    def test_in_and_out_again(self):
        for gnome, kde in ((None, None), ("'Ocean one'", "[General]\nName=x\n\n[Sounds]\nTheme=ocean\n")):
            with self.subTest(gnome=gnome):
                if gnome:
                    (self.home / ".gnome").write_text(gnome + "\n")
                    (self.home / ".config").mkdir(exist_ok=True)
                    (self.home / ".config/kdeglobals").write_text(kde)
                    (self.place / "mine/stereo").mkdir(parents=True)
                    (self.place / "mine/index.theme").write_text("[Sound Theme]\nName=mine\n")
                before, asked = self.tree(), self.kde()
                for name in ("silk", "four-notes", "silk"):     # what was chosen before stays known
                    self.assertIn(f"Chosen: {name}", self.run_it(name))
                    if not gnome:
                        self.whole(name)
                self.run_it("--remove")
                after = self.tree()
                self.assertEqual(self.kde(), asked)
                after.pop(".config/kdeglobals", None), before.pop(".config/kdeglobals", None)     # KDE writes its file anew; its values are compared above
                self.assertEqual(after, before)
                self.assertIn("nothing to take out", self.run_it("--remove"))

    def test_what_the_person_chose_since_stays(self):
        self.run_it("silk")
        (self.home / ".gnome").write_text("'other'\n")
        (self.home / ".config/kdeglobals").write_text("[Sounds]\nTheme=other\n")
        self.run_it("--remove")
        self.assertEqual(self.chosen(), ("'other'", "[Sounds]\nTheme=other\n"))
        self.run_it("silk")
        self.run_it("--remove")
        self.assertEqual((self.chosen()[0], "Theme=other" in self.chosen()[1]), ("'other'", True))

    def test_a_folder_that_is_not_ours_is_kept(self):
        theme = self.place / "impossible-silk"
        for make in (lambda: (theme.mkdir(parents=True), (theme / "index.theme").write_text("[Sound Theme]\nName=mine\n")), lambda: theme.write_text("mine"), lambda: theme.symlink_to(self.given / "sounds/impossible-silk")):
            make()
            before = self.tree()
            self.assertIn("is not from here. Nothing was changed", self.run_it("four-notes", code=1))
            self.assertEqual(self.tree(), before)
            shutil.rmtree(theme) if theme.is_dir() and not theme.is_symlink() else theme.unlink()

    def older(self):
        """The three themes as another version of ours would have them: a sound that is gone since, and another text."""
        self.run_it("four-notes")
        for s in SETS:
            theme = self.place / f"impossible-{s}"
            (theme / "stereo/old.wav").write_text("old")
            (theme / "index.theme").write_text("[Sound Theme]\nX-Impossible-Sounds=1.0.0\n")
            sums = [line for line in (theme / "SHA256SUMS").read_text().splitlines() if not line.endswith("index.theme")]
            sums += [f"{hashlib.sha256((theme / n).read_bytes()).hexdigest()}  {n}" for n in ("index.theme", "stereo/old.wav")]
            (theme / "SHA256SUMS").write_text("\n".join(sums) + "\n")

    def test_an_older_version_is_replaced(self):
        self.older()
        self.run_it("silk")
        self.whole()
        self.run_it("--remove")
        self.assertEqual(self.tree(), {})

    def test_files_of_the_person_are_never_lost(self):
        """One beside ours, one in place of ours, and a theme of their own that began as a copy of ours."""
        self.run_it("silk")
        theme = self.place / "impossible-silk"
        shutil.copytree(theme, self.place / "impossible-personal", symlinks=True)
        own = {"stereo/trash-empty.wav": b"mine", "stereo/my-own.wav": b"my own", "notes.txt": b"notes"}
        for name, content in own.items():
            (theme / name).unlink(missing_ok=True)
            (theme / name).write_bytes(content)
        before = self.tree()
        said = self.run_it("silk", code=1)
        self.assertIn("files of your own", said)
        for name in own:
            self.assertIn(name, said)
        self.assertEqual(self.tree(), before)
        (self.home / ".gnome").write_text("'impossible-personal'\n")
        self.assertIn("Files of your own stay in", self.run_it("--remove"))
        self.assertEqual({str(p.relative_to(theme)): p.read_bytes() for p in theme.rglob("*") if p.is_file()}, own)
        self.assertEqual(self.chosen()[0], "'impossible-personal'")
        copy = lambda tree: {p: c for p, c in tree.items() if "/impossible-personal" in p}
        self.assertEqual(copy(self.tree()), copy(before))
        self.assertEqual({p.name for p in self.place.iterdir()}, {"impossible-personal", "impossible-silk"})

    def test_a_download_with_more_in_it_is_refused(self):
        for name in ("sounds/impossible-silk/stereo/phone-incoming-call.disabled", "sounds/impossible-more/index.theme"):
            extra = self.given / name
            extra.parent.mkdir(exist_ok=True)
            extra.write_text("")
            self.assertIn("does not belong to it", self.run_it("silk", code=1))
            self.assertEqual(self.tree(), {})
            extra.unlink()

    def test_a_folder_of_the_name_that_we_work_in_is_kept(self):
        for name in (".impossible-work", ".impossible-old.backup"):
            mine = self.place / name / "mine"
            mine.parent.mkdir(parents=True)
            mine.write_text("mine")
            ours = name == ".impossible-work"
            for word in ("silk", "--remove"):
                self.assertEqual("is not from here" in self.run_it(word, code=int(ours)), ours)
                self.assertEqual(mine.read_text(), "mine")
            self.assertEqual({p.name for p in self.place.iterdir()}, {name})
            shutil.rmtree(self.place)

    def test_a_second_run_waits_for_nothing_and_breaks_nothing(self):
        """While one run stands in the middle of the change, another one ends at once and touches nothing."""
        self.older()
        usual = os.readlink(self.tools / "mv")
        self.tool("mv", f'echo x >>"$HOME/../moves"; if [ "$(grep -c x "$HOME/../moves")" = 3 ]; then while [ ! -e "$HOME/../go" ]; do sleep .05; done; exit 1; fi; exec {usual} "$@"')
        before = self.tree()
        first = subprocess.Popen(["/bin/sh", self.given / "install.sh", "silk"], env={"HOME": str(self.home), "PATH": str(self.tools)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            for _ in range(400):
                if (self.root / "moves").exists() and (self.root / "moves").read_text().count("x") >= 3:
                    break
                time.sleep(.05)
            between = self.tree()
            for word in ("four-notes", "--remove"):
                self.assertIn("another run of this script is still going", self.run_it(word, code=1))
            self.assertEqual(self.tree(), between)
            (self.root / "go").touch()
            self.assertEqual(first.wait(30), 1)
        finally:
            if first.poll() is None:
                os.killpg(first.pid, signal.SIGKILL)
                first.wait()
        self.assertEqual(self.tree(), before)     # its own way back was not taken from it

    def test_a_desktop_that_does_not_answer_gets_its_choice_later(self):
        (self.home / ".gnome").write_text("'Ocean one'\n")
        before = self.tree()
        for again in (False, True):
            self.run_it("silk")
            hidden = self.tools / "away"
            (self.tools / "gsettings").rename(hidden)
            if again:
                self.run_it("four-notes")     # what GNOME had is not forgotten by an install from elsewhere
            self.assertIn("The settings of gnome do not answer here", self.run_it("--remove"))
            self.assertFalse(list(self.place.glob("impossible-*")))
            self.run_it("--remove")     # nor by a second removal
            hidden.rename(self.tools / "gsettings")
            self.run_it("--remove")
            self.assertEqual(self.tree(), before)

    def test_a_default_that_was_chosen_by_hand_stays_chosen(self):
        (self.home / ".gnome").write_text("'Yaru'\n")
        self.run_it("silk")
        self.run_it("--remove")
        self.assertEqual(self.chosen()[0], "'Yaru'")

    def test_gnome_gets_back_exactly_what_it_had(self):
        """With gsettings alone, and with a library of GNOME that answers or fails: a theme that was chosen, the default chosen by hand, one of the administrator, or nothing."""
        library = """if [ -f "$HOME/.gnome" ]; then echo "GLib.Variant('s', 'x')"; else echo None; fi"""
        for python in (None, "exit 1", library):
            for chosen in (None, "'Yaru'", "'Ocean one'"):
                for admin in (None, "'Office'"):
                    with self.subTest(python=python, chosen=chosen, admin=admin):
                        self.tool("python3", python) if python else (self.tools / "python3").unlink(missing_ok=True)
                        for name, value in ((".gnome", chosen), (".admin", admin)):
                            (self.home / name).unlink(missing_ok=True)
                            if value:
                                (self.home / name).write_text(value + "\n")
                        before = self.tree()
                        for s in ("silk", "four-notes"):
                            self.assertIn(f"Chosen: {s}", self.run_it(s))
                            self.whole(s)
                        (self.tools / "python3").unlink(missing_ok=True)     # nobody has to know it any more on the way out
                        self.run_it("--remove")
                        after = self.tree()
                        if admin and not chosen and python != library:     # gsettings does not say whose it is: the same theme plays
                            self.assertEqual(after.pop(".gnome"), after[".admin"])
                        self.assertEqual(after, before)

    @unittest.skipUnless(shutil.which("gsettings") and not subprocess.run(["gsettings", "get", "org.gnome.desktop.sound", "theme-name"], env=os.environ | {"GSETTINGS_BACKEND": "memory"}, capture_output=True).returncode, "no GNOME here; the containers have it")
    def test_the_real_gsettings_knows_whether_somebody_chose(self):
        """Its settings are in a file of this home, so that nobody's own are asked or changed."""
        (self.tools / "gsettings").unlink()
        (self.tools / "gsettings").symlink_to(shutil.which("gsettings"))
        ours, at = 'export GSETTINGS_BACKEND=keyfile XDG_CONFIG_HOME="$HOME/set"', self.home / "set/glib-2.0/settings/keyfile"
        ask = lambda *words: subprocess.run(["gsettings", *words], env=os.environ | {"GSETTINGS_BACKEND": "keyfile", "XDG_CONFIG_HOME": str(self.home / "set")}, capture_output=True, text=True, check=True).stdout.strip()
        name, default = ("org.gnome.desktop.sound", "theme-name"), ask("get", "org.gnome.desktop.sound", "theme-name")
        for chosen in (None, default, "'Ocean one'"):
            with self.subTest(chosen):
                ask("set", *name, chosen) if chosen else None
                had = at.read_text() if at.exists() else ""
                self.assertIn("Chosen: silk", self.run_it("silk", before=ours))
                self.assertEqual(ask("get", *name), "'impossible-silk'")
                self.run_it("--remove", before=ours)
                self.assertEqual((at.read_text().strip() if chosen else "theme-name" in at.read_text(), ask("get", *name)), (had.strip() if chosen else False, chosen or default))
                ask("reset", *name)

    @unittest.skipUnless(shutil.which("glib-compile-schemas"), "the program that makes the list is not here")
    def test_the_list_in_the_script_is_the_one_beside_it(self):
        with tempfile.TemporaryDirectory() as place:
            shutil.copy(ROOT / "install/asked.gschema.xml", place)
            subprocess.run(["glib-compile-schemas", "--strict", place], check=True, capture_output=True)
            made = base64.b64encode((Path(place) / "gschemas.compiled").read_bytes()).decode()
        self.assertIn(f"echo {made} | base64 -d", (ROOT / "install/linux.sh").read_text())

    def test_a_path_that_is_not_absolute_does_not_count(self):
        for word in ("silk", "--remove"):
            self.run_it(word, before=f'cd "{self.given}"; export XDG_DATA_HOME=. XDG_CONFIG_HOME=.')
            if word == "silk":
                self.whole()
        self.assertEqual(self.tree(), {})

    def test_a_fault_leaves_what_worked(self):
        """Damaged, not writable, full, ended: the theme from before and its setting stay, and the next run succeeds."""
        file = self.given / "sounds/impossible-silk/stereo/device-added.wav"
        right = file.read_bytes()
        full = f'case "$*" in *sounds*) {shutil.which("cp")} "$2" "${{@}}" 2>/dev/null; exit 1 ;; esac; exec {shutil.which("cp")} "$@"'
        moves = lambda n, then: f'echo x >>"$HOME/../moves"; [ "$(grep -c x "$HOME/../moves")" -ne {n} ] || {{ {then}; }}; exec {shutil.which("mv")} "$@"'
        usual = {name: os.readlink(self.tools / name) for name in ("cp", "mv")}
        faults = [("damaged", lambda: file.write_bytes(right[:-1] + b"\7"), 1), ("missing", file.unlink, 1), ("not writable", lambda: self.place.parent.joinpath("sounds").chmod(0o555) if self.place.exists() else self.home.chmod(0o555), 1),
                  ("full", lambda: self.tool("cp", full), 1), *((f"the move {n} fails", lambda n=n: self.tool("mv", moves(n, "exit 1")), 1) for n in (1, 2, 3, 4)),
                  *((f"ended at the move {n}", lambda n=n: self.tool("mv", moves(n, "kill -TERM $PPID; sleep .2")), 143) for n in (1, 2, 4))]
        for old in (False, True):
            if old:
                self.older()
            before = self.tree()
            for what, make, code in faults:
                if os.geteuid() == 0 and what == "not writable":
                    continue
                with self.subTest(what, old=old):
                    make()
                    try:
                        self.run_it("silk", code=code)
                    finally:
                        file.write_bytes(right)
                        self.home.chmod(0o755)
                        self.place.exists() and self.place.chmod(0o755)
                        for name, path in usual.items():
                            (self.tools / name).unlink()
                            (self.tools / name).symlink_to(path)
                        (self.root / "moves").unlink(missing_ok=True)
                    self.assertEqual(self.tree(), before)
                    shutil.copytree(self.home, self.root / "kept", symlinks=True)
                    self.run_it("silk")     # the same command, now that the fault is gone
                    self.whole()
                    shutil.rmtree(self.home)
                    (self.root / "kept").rename(self.home)

    def test_a_run_that_was_killed_is_put_right_by_the_next(self):
        for n in (1, 2, 3, 4, 5, 6, 7):
            with self.subTest(n):
                self.run_it("four-notes")
                usual = os.readlink(self.tools / "mv")
                self.tool("mv", f'echo x >>"$HOME/../moves"; [ "$(grep -c x "$HOME/../moves")" -ne {n} ] || {{ kill -KILL $PPID; exit 1; }}; exec {usual} "$@"')
                self.run_it("silk", code=-signal.SIGKILL)
                (self.tools / "mv").unlink()
                (self.tools / "mv").symlink_to(usual)
                (self.root / "moves").unlink()
                self.run_it("silk")
                self.whole()
                self.run_it("--remove")
                self.assertEqual(self.tree(), {})

    def test_settings_that_do_not_take_it_are_said(self):
        (self.home / ".stuck").touch()
        said = self.run_it("silk")
        self.assertIn("The settings of gnome did not take it", said)
        self.assertIn("Chosen: silk", said)     # KDE did

    def test_without_a_desktop_the_files_are_there(self):
        for name in FAKE:
            (self.tools / name).unlink()
        self.assertIn("Choose a set in the sound settings", self.run_it("silk"))
        self.run_it("--remove")
        self.assertEqual(self.tree(), {})

    def test_words_that_mean_nothing_change_nothing(self):
        for words in ((), ("copper",), ("../silk",), ("-x",), ("",), ("silk", "four-notes")):
            self.run_it(*words, code=1)
        self.assertEqual(self.tree(), {})


if __name__ == "__main__":
    unittest.main()
