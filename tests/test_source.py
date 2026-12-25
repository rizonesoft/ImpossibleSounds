"""The programs of source/ and tools/pictures.py: they write whole files or none, and name what is wrong with a sound."""
import hashlib
import io
import itertools
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "source"))
import numpy as np
from PIL import Image

import check
import impossible_sounds
import verify
import whole
from check import STROKES, TUNES, header, loudness, note, pops, sound, strokes, table, told
from dsp import master as finish, true_peak
from impossible_sounds import to_os, write_master, write_os
from look import read

CLICK = "sounds/silk/masters/click.wav"
# A disk that is full after ten bytes of a new file; the same for a program that runs on its own.
FULL = """
import builtins, io
class FullDisk(io.FileIO):
    def write(self, data):
        super().write(data[:10])
        raise OSError(28, 'No space left on device')
usual = builtins.open
builtins.open = lambda path, *how, **more: FullDisk(path, *how) if str(path).endswith('.part') else usual(path, *how, **more)
"""


class FullDisk(io.FileIO):
    def write(self, data):
        super().write(data[:10])
        raise OSError(28, "No space left on device")


class Copy(unittest.TestCase):
    """A copy of what the programs read, so that a test may break it."""
    def setUp(self):
        place = tempfile.TemporaryDirectory()
        self.addCleanup(place.cleanup)
        self.root = Path(place.name)
        for name in ("source", "sounds", "tools", "docs"):
            shutil.copytree(ROOT / name, self.root / name, ignore=shutil.ignore_patterns("node_modules", "__pycache__", "images", "reviews"))
        (self.root / "site").mkdir()
        for name in ("manifest.json", "family.json", "site/pictures.js"):
            shutil.copy(ROOT / name, self.root / name)

    def run_here(self, *words, before=""):
        """A program of the copy; before is Python that runs first in the same process."""
        start = f"import runpy, sys; sys.argv = {list(words)!r}; sys.path.insert(0, {str(Path(words[0]).parent)!r}); {before}\nrunpy.run_path({words[0]!r}, run_name='__main__')"
        return subprocess.run([sys.executable, "-c", start], cwd=self.root, capture_output=True, text=True)


class WholeFiles(Copy):
    def test_a_write_that_fails_leaves_the_old_file_and_nothing_beside_it(self):
        path = self.root / "a.txt"
        path.write_text("old")
        for name in ("fsync", "replace"):
            with mock.patch.object(whole.os, name, side_effect=OSError(28, "No space left on device")), self.assertRaises(OSError):
                whole.write(path, "new")
            self.assertEqual((path.read_text(), list(self.root.glob("a.txt?*"))), ("old", []), name)
        other = self.root / "other.txt"
        other.write_text("not ours")
        (self.root / "a.txt.part").symlink_to(other)     # left behind, and not a file of its own
        path.chmod(0o755)
        whole.write(path, "new")
        self.assertEqual((path.read_text(), path.stat().st_mode & 0o777, list(self.root.glob("a.txt?*"))), ("new", 0o755, []))
        self.assertEqual(other.read_text(), "not ours")
        (self.root / "a.txt.part").hardlink_to(other)
        whole.write(path, "newer")
        self.assertEqual((path.read_text(), other.read_text()), ("newer", "not ours"))
        (self.root / "a.txt.part").symlink_to(other)     # one that comes between the look and the writing is refused
        with mock.patch.object(whole.os.path, "lexists", return_value=False), self.assertRaises(FileExistsError):
            whole.write(path, "newest")
        self.assertEqual((path.read_text(), other.read_text()), ("newer", "not ours"))

    def test_every_program_writes_that_way(self):
        Image.new("RGB", (320, 200), (40, 90, 200)).save(self.root / "cloth.png")
        shutil.copy(self.root / "sounds/silk/masters/error.wav", self.root / CLICK)     # so that the manifest and the picture are old ones
        cases = (("manifest.json", ["source/verify.py", "--write"]), ("site/pictures.js", ["tools/pictures.py", "--write"]),
                 ("source/silk_score.json", ["source/read_cloth.py", "cloth.png", "source/silk_score.json", "a test"]))
        for file, words in cases:
            old = (self.root / file).read_bytes()
            for fault in (FULL, "import os\ndef no(*_): raise OSError(28, 'No space left on device')\nos.replace = no"):
                done = self.run_here(*words, before=fault)
                self.assertIn("No space left on device", done.stdout + done.stderr, words)
                self.assertEqual((self.root / file).read_bytes(), old, words)
                self.assertEqual([p.name for p in self.root.rglob("*.part")], [], words)
            self.assertEqual(self.run_here(*words).returncode, 0, words)
            self.assertNotEqual((self.root / file).read_bytes(), old, words)
        self.assertEqual(json.loads((self.root / "source/silk_score.json").read_bytes())["source"], "a test")

    def test_a_sound_is_written_that_way(self):
        path, sound = self.root / CLICK, np.zeros((2, 480))
        old = path.read_bytes()
        for write, data in ((write_master, sound), (write_os, to_os(sound))):
            for fault in (mock.patch.object(whole.os, "replace", side_effect=OSError(28, "No space left on device")), mock.patch.object(whole, "open", FullDisk, create=True)):
                with fault, self.assertRaises(OSError):
                    write(str(path), data)
                self.assertEqual((path.read_bytes(), list(path.parent.glob("*.part"))), (old, []))

    def test_a_picture_without_a_score_leaves_the_old_one(self):
        old = (self.root / "source/silk_score.json").read_bytes()
        for colour in ((0, 0, 0), (0, 0, 200), (0, 200, 0)):     # nothing, no ribbon, no cloth
            Image.new("RGB", (320, 200), colour).save(self.root / "cloth.png")
            done = self.run_here("source/read_cloth.py", "cloth.png", "source/silk_score.json", "a test")
            self.assertEqual((done.returncode, done.stderr), (1, "cloth.png shows no lit ribbon or no indigo cloth: nothing is written\n"), colour)
            self.assertEqual((self.root / "source/silk_score.json").read_bytes(), old, colour)


class Named(Copy):
    def test_an_unknown_a_missing_and_a_broken_sound_are_named(self):
        shutil.copy(self.root / CLICK, self.root / "sounds/silk/masters/extra.wav")
        (self.root / CLICK).unlink()
        (self.root / "sounds/silk/masters/error.wav").write_bytes(b"RIFF")
        for words in ((), ("--write",)):
            old = (self.root / "manifest.json").read_bytes()
            done = self.run_here("source/verify.py", *words)
            self.assertEqual((done.returncode, done.stderr), (1, ""))
            self.assertEqual(sorted(done.stdout.splitlines()), [f"{CLICK} is missing", "sounds/silk/masters/error.wav is not a plain WAV file", "sounds/silk/masters/extra.wav is not in the manifest"])
            self.assertEqual((self.root / "manifest.json").read_bytes(), old)

    def test_a_manifest_that_says_something_else_is_named(self):
        def swap(m):
            sounds = m["sets"][0]["sounds"]
            sounds["notify"]["os"], sounds["error"]["os"] = sounds["error"]["os"], sounds["notify"]["os"]
        cases = ((swap, "sounds/four-notes/os-format/error.wav is not the place of four-notes notify os"),
                 (lambda m: m["sets"][0]["sounds"].update(click=m["sets"][1]["sounds"]["click"]), "sounds/endless-rise/masters/click.wav is not the place of four-notes click master"),
                 (lambda m: m["sets"].append(m["sets"][0]), "the manifest names a set twice"),
                 (lambda m: m["sets"][0].pop("sounds"), "manifest.json is not whole: KeyError 'sounds'"),
                 (lambda m: m["sets"][0]["sounds"].update(click=None), "manifest.json is not whole: TypeError 'NoneType' object is not iterable"),
                 (lambda m: m["events"].update(notify="SOUND_NOTIFICATION"), "the schema or the events of the manifest are not those of docs/use.md"),
                 (lambda m: m.update(schema=2), "the schema or the events of the manifest are not those of docs/use.md"),
                 (lambda m: m["sets"][2]["sounds"]["click"].pop("os"), "silk click does not have both qualities"),
                 (lambda m: m.update(default="none"), "the default of the manifest names no set"))
        whole_one = (self.root / "manifest.json").read_bytes()
        for change, what in cases:
            manifest = json.loads(whole_one)
            change(manifest)
            (self.root / "manifest.json").write_text(json.dumps(manifest))
            for words in ((), ("--write",)):
                done = self.run_here("source/verify.py", *words)
                self.assertEqual((done.returncode, done.stderr), (1, ""), what)
                self.assertIn(what, done.stdout.splitlines())
        manifest = json.loads(whole_one)
        manifest["sets"][2]["sounds"].pop("click")
        (self.root / "manifest.json").write_text(json.dumps(manifest))
        self.assertIn("silk does not have every event", self.run_here("source/verify.py").stdout.splitlines())
        self.assertEqual(self.run_here("source/verify.py", "--write").returncode, 0)     # its files are there, so it is added
        self.assertEqual(json.loads((self.root / "manifest.json").read_text()), json.loads(whole_one))

    def test_a_header_that_is_not_true_is_named(self):
        good = (self.root / CLICK).read_bytes()
        cut = good[:-1]
        slow = good[:28] + struct.pack("<I", 1) + good[32:]
        half = good[:40] + struct.pack("<I", struct.unpack("<I", good[40:44])[0] - 1) + good[44:]
        short = good[:40] + struct.pack("<I", struct.unpack("<I", good[40:44])[0] - 6) + good[44:]     # one frame less than there is
        whole_size = good[:4] + struct.pack("<I", len(good)) + good[8:]
        for bad in (cut, slow, half, short, whole_size):
            (self.root / CLICK).write_bytes(bad)
            for words in ((), ("--write",)):
                done = self.run_here("source/verify.py", *words)
                self.assertEqual((done.returncode, done.stdout), (1, f"{CLICK} is not a plain WAV file\n"))
            self.assertFalse(header(self.root / CLICK, 2, 48000, 24))

    def test_a_sound_in_the_format_of_another_quality_is_named(self):
        good = (self.root / CLICK).read_bytes()
        (self.root / CLICK).write_bytes(good[:24] + struct.pack("<II", 44100, 44100 * 6) + good[32:])
        for words in ((), ("--write",)):
            done = self.run_here("source/verify.py", *words)
            self.assertEqual((done.returncode, done.stdout), (1, f"{CLICK} does not have the format of its quality\n"))

    def test_missing_cut_off_and_broken_pictures_are_named_and_drawn_again(self):
        path = self.root / "site/pictures.js"
        good = path.read_text()
        head, _, rows = good.partition("window.PICTURES=")
        rows = json.loads(rows.rstrip().rstrip(";"))
        rows["silk"]["click"].pop("p")
        rows["silk"]["error"] = rows["four-notes"] = None
        for bad in (None, good[:5000], good.replace('"p":"', '"p":"!!!!', 1), f"{head}window.PICTURES={json.dumps(rows)};\n"):
            path.unlink() if bad is None else path.write_text(bad)
            done = self.run_here("tools/pictures.py")
            self.assertEqual((done.returncode, done.stderr.partition(":")[0]), (1, "pictures that are not those of the sounds"))
        self.assertEqual(self.run_here("tools/pictures.py", "--write").returncode, 0)
        self.assertEqual(self.run_here("tools/pictures.py").returncode, 0)

    def test_a_missing_or_changed_sound_is_named_and_its_picture_stays(self):
        old = (self.root / "site/pictures.js").read_bytes()
        shutil.copy(self.root / "sounds/silk/masters/error.wav", self.root / CLICK)
        self.no_picture(old)
        (self.root / CLICK).unlink()
        self.no_picture(old)

    def no_picture(self, old):
        for words in ((), ("--write",)):
            done = self.run_here("tools/pictures.py", *words)
            self.assertEqual((done.returncode, done.stderr), (1, f"no picture without the sound of the manifest: {CLICK}\n"))
        self.assertEqual((self.root / "site/pictures.js").read_bytes(), old)

    def test_the_drift_check_leaves_an_unknown_and_a_missing_sound_for_a_person(self):
        extra = self.root / "sounds/silk/masters/extra.wav"
        shutil.copy(self.root / CLICK, extra)
        (self.root / CLICK).unlink()
        look = "import json, sys; sys.path.insert(0, 'tools'); from common import drift; row = next(r for r in drift.facts()['rows'] if r['name'] == 'sound files'); print(json.dumps(drift.made(row, True)))"
        faults, repaired, left = json.loads(subprocess.run([sys.executable, "-c", look], cwd=self.root, capture_output=True, text=True, check=True).stdout)
        self.assertEqual((repaired, left), ([], faults))
        for said in ("extra.wav is not in the manifest", "click.wav is missing"):     # each a fault of its own
            self.assertEqual(len([fault for fault in faults if said in fault]), 1, faults)
        self.assertTrue(extra.exists())


class Remade(Copy):
    """source/verify.py --remake: the published sounds are what the generators make."""
    def setUp(self):
        super().setUp()
        self.made = self.root / "made"
        for path in self.click:
            (self.made / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / "sounds" / path, self.made / path)

    click = {"four-notes/masters/click.wav", "four-notes/os-format/click.wav"}

    def look(self):
        return verify.remade(self.click, self.made)

    def remake(self):
        done = self.run_here("source/verify.py", "--remake", "four-notes/click")
        self.assertEqual(done.stderr, "")
        return done.returncode, done.stdout.splitlines()[1:]

    def test_one_other_bit_is_named_wherever_it_is(self):
        self.assertEqual(self.look(), [])
        for path, width, sides, rate in (("four-notes/masters/click.wav", 3, 2, 48000), ("four-notes/os-format/click.wav", 2, 1, 22050)):
            good = (self.made / path).read_bytes()
            many = struct.unpack("<I", good[40:44])[0] // width
            for at in (0, sides - 1, many // 2, many // 2 + 1, many - sides, many - 1):
                data = bytearray(good)
                data[44 + at * width] ^= 1
                (self.made / path).write_bytes(data)
                self.assertEqual(self.look(), [f"made again, {path} has 1 other samples of {many}, the first at {at // sides / rate:.3f} s"])
            (self.made / path).write_bytes(good)

    def test_what_follows_the_sound_is_not_compared(self):
        for path in self.click:
            good = (self.made / path).read_bytes()
            end = 44 + struct.unpack("<I", good[40:44])[0]
            for tag in (b"", b"note" + struct.pack("<I", 2) + b"ab"):
                data = good[:end] + tag
                (self.made / path).write_bytes(data[:4] + struct.pack("<I", len(data) - 8) + data[8:])
                self.assertEqual(self.look(), [])

    def test_a_sound_of_another_kind_is_named(self):
        path = "four-notes/masters/click.wav"
        sound, _ = read(str(self.made / path))
        rate = (self.made / path).read_bytes()
        cases = ((lambda p: write_master(str(p), sound[:, :-1]), "has another length"), (lambda p: p.write_bytes(rate[:24] + struct.pack("<II", 44100, 44100 * 6) + rate[32:]), "has another format"),
                 (lambda p: p.write_bytes(b"RIFF"), "is not a plain WAV file"), (lambda p: p.unlink(), "is missing"))
        for change, what in cases:
            change(self.made / path)
            self.assertEqual(self.look(), [f"made again, {path} {what}"])
        shutil.copy(ROOT / "sounds" / path, self.made / path)
        shutil.copy(self.made / path, self.made / "four-notes/masters/extra.wav")
        self.assertEqual(self.look(), ["made again, four-notes/masters/extra.wav is not in the manifest"])

    def test_another_constant_in_a_generator_is_named(self):
        self.assertEqual(self.remake(), (0, ["2 sound files made again, and every sample is the published one"]))
        path = self.root / "source/four.py"
        old = path.read_text()
        self.assertEqual(old.count("m.add(felt(IM + 24, rng, .42,"), 1)
        path.write_text(old.replace("m.add(felt(IM + 24, rng, .42,", "m.add(felt(IM + 24, rng, .43,"))
        status, named = self.remake()
        self.assertEqual((status, [re.sub(r"has \d+ other samples .*", "has other samples", line) for line in named]), (1, [f"made again, {p} has other samples" for p in sorted(self.click)]))

    def test_a_failure_of_the_computer_is_named_and_changes_nothing(self):
        before = {p: p.read_bytes() for p in [self.root / "manifest.json", *(self.root / "sounds").rglob("*.wav")]}
        for file, change, what in (("source/whole.py", ("    path = os.path.realpath(path)\n", "    raise OSError(28, 'No space left on device')\n"), "the generator ended early: OSError: [Errno 28] No space left on device"),
                                   ("source/four.py", ("def click():\n", "def click():\n    import os; os._exit(9)\n"), "the generator ended early: concurrent.futures.process.BrokenProcessPool")):
            good = (self.root / file).read_text()
            self.assertIn(change[0], good)
            (self.root / file).write_text(good.replace(*change))
            status, named = self.remake()
            self.assertEqual(status, 1)
            self.assertTrue(named[0].startswith(what), named)
            (self.root / file).write_text(good)
        # refused by the program's own calls, because not every system and user takes a right away from itself
        for call, place in (("os.scandir", "silk/masters"), ("pathlib.Path.read_bytes", CLICK)):
            refuse = f"import os, pathlib\nusual = {call}\ndef no(path, *more):\n    if pathlib.Path(path).as_posix().endswith('{place}'): raise PermissionError(13, 'Permission denied', '{place}')\n    return usual(path, *more)\n{call} = no"
            for words in (("--remake", "four-notes/click"), ("--write",), ()):
                done = self.run_here("source/verify.py", *words, before=refuse)
                self.assertEqual((done.returncode, done.stdout, done.stderr), (1, f"{place}: Permission denied\n", ""))
        self.assertEqual({p: p.read_bytes() for p in before}, before)
        self.assertEqual(self.remake()[0], 0)

    def test_only_whole_words_are_taken_and_before_anything_is_written(self):
        manifest = self.root / "manifest.json"
        manifest.write_text(manifest.read_text().replace('"bytes": ', '"bytes": 1'))     # out of date, so --write would change it
        old = manifest.read_bytes()
        for words in (("--remake", "four-notes/clack"), ("--remake", "four-notes/clack", "--remake", "silk/click"), ("--remake", "silk/click", "--remake", "clack")):
            done = self.run_here("source/verify.py", *words)
            self.assertEqual((done.returncode, manifest.read_bytes()), (2, old), words)
            self.assertIn("no such sound: ", done.stderr)
        for words in (("--write", "--wrote"), ("--writ",), ("--write", "all"), ("--write", "--remake"), ("--remake", "--write"), ("--remak",)):
            done = self.run_here("source/verify.py", *words)
            self.assertEqual((done.returncode, manifest.read_bytes()), (2, old), words)
        self.assertEqual(self.run_here("source/verify.py", "--write").returncode, 0)
        self.assertNotEqual(manifest.read_bytes(), old)
        done = self.run_here("source/verify.py", "--remake", "four-notes/click", "--remake", "silk/click", "four-notes/click")
        self.assertEqual((done.returncode, done.stdout.splitlines()[1:]), (0, ["4 sound files made again, and every sample is the published one"]))

    def test_github_makes_them_with_the_same_versions_at_the_asked_commit(self):
        pins = (ROOT / "requirements.txt").read_text()
        for name in ("numpy", "pillow"):
            self.assertRegex(pins, rf"(?m)^{name}==\d+\.\d+\.\d+$")
        text = (ROOT / ".github/workflows/tests.yml").read_text()
        steps = re.split(r"(?m)^      - ", text)
        looks = [step for step in steps if "actions/checkout@" in step]
        self.assertEqual(len(looks), 2)
        for step in looks:
            self.assertIn("ref: ${{ inputs.commit }}", step)


class Measured(Copy):
    def check(self):
        done = self.run_here("source/check.py", "sounds")
        self.assertEqual(done.stderr, "")
        return done.returncode, done.stdout.partition("PROBLEMS:\n")[2].splitlines()

    def test_the_sounds_pass_and_what_is_wrong_with_one_is_named(self):
        self.assertEqual(self.check(), (0, []))
        place = self.root / "sounds/four-notes"
        sound, _ = read(str(place / "masters/recycle.wav"))
        write_master(str(place / "masters/recycle.wav"), sound * 10 ** (1 / 20))                                    # louder, and no longer its other quality
        sound, _ = read(str(place / "masters/notify.wav"))
        slow = np.stack([np.interp(np.arange(0, sound.shape[1] * 1.03) / 1.03, np.arange(sound.shape[1]), c) for c in sound])
        write_master(str(place / "masters/notify.wav"), slow)                                                        # too long, and half a semitone too low
        write_os(str(place / "os-format/notify.wav"), to_os(slow))
        sound, _ = read(str(self.root / "sounds/endless-rise/masters/error.wav"))
        sound[:, 9600:] = sound[:, :-9600].copy()                                                                    # the first step twice in place of half an octave
        write_master(str(self.root / "sounds/endless-rise/masters/error.wav"), sound)
        (self.root / "sounds/silk/os-format/click.wav").unlink()
        status, named = self.check()
        self.assertEqual(status, 1)
        text = "\n".join(named)
        for what in ("four-notes/masters/recycle.wav: -23.0 LUFS, has to be -24", "four-notes/os-format/recycle.wav: 0.00 ms and -1.00 dB away", "four-notes/masters/notify.wav: 1.96 s long, may be 1.9",
                     "four-notes/masters/notify.wav: the note at 0 s is -5", "silk/os-format/click.wav: missing",
                     "endless-rise/masters/error.wav: the note at 0.235 s is -59"):
            self.assertIn(what, text)

    def one(self, name, event):
        """What the check says of one sound of the copy."""
        return "\n".join(sound(self.root / "sounds" / name, event, *table()[event])[0])

    def test_a_pop_at_the_very_end_is_named(self):
        for kind, frame, loud in (("masters", 6, b"\0\0\x10"), ("os-format", 2, b"\0\x10")):
            path = self.root / f"sounds/silk/{kind}/startup.wav"
            good = path.read_bytes()
            for before in (10, 2):
                data, at = bytearray(good), 44 + struct.unpack("<I", good[40:44])[0] - before * frame
                data[at:at + len(loud)] = loud
                path.write_bytes(data)
                self.assertIn(f"silk/{kind}/startup.wav: a pop near its end", self.one("silk", "startup"), (kind, before))
            path.write_bytes(good)

    def test_an_os_file_that_is_another_sound_is_named(self):
        path = self.root / "sounds/four-notes/os-format/recycle.wav"
        self.assertEqual(self.one("four-notes", "recycle"), "")
        write_os(str(path), np.roll(read(str(path))[0][0], 100))     # the same length and loudness, a two-hundredth of a second late
        self.assertRegex(self.one("four-notes", "recycle"), "^four-notes/os-format/recycle.wav: not the sound of its master [^\n]*$")

    def test_each_limit_of_the_guide_is_measured(self):
        path = self.root / "sounds/silk/masters/click.wav"
        good, _ = read(str(path))
        cases = ((good * .4 / np.abs(good).max(), "peak -8.0 dB, may be -9"), (good + .001, "has a steady offset"),
                 (good * 0, "silent"), (np.stack([good[0], good[0] * -.6]), "dB when left and right are added up, may be 2"))
        for data, what in cases:
            write_master(str(path), data)
            self.assertRegex(self.one("silk", "click"), f"silk/masters/click.wav: .*{what}")
        write_master(str(path), good)
        data = bytearray(path.read_bytes())
        data[45] = 1
        path.write_bytes(data)
        self.assertIn("silk/masters/click.wav: does not begin and end at zero", self.one("silk", "click"))

    def test_a_sound_with_a_high_peak_is_held_at_9_dB(self):
        sharp = np.zeros((2, 48000))
        sharp[:, 24000:24010] = 1
        self.assertLessEqual(true_peak(finish(sharp, -19.0)), -8.99)

    def test_a_table_without_a_sound_is_named(self):
        path = self.root / "docs/quality.md"
        path.write_text(path.read_text().replace("| `click` |", "| `tick` |"))
        self.assertEqual(self.check(), (1, ["docs/quality.md has no row for click"]))

    def test_the_generator_and_the_check_read_the_same_numbers(self):
        self.assertEqual(table(), impossible_sounds.plan())
        self.assertEqual(table()["startup"], (-19.0, 7.2))

    def test_a_sound_3_dB_too_loud_is_named_for_that(self):
        path = self.root / "sounds/silk/masters/device-in.wav"
        write_master(str(path), read(str(path))[0] * 10 ** (3 / 20))
        self.assertIn("silk/masters/device-in.wav: -20.0 LUFS, has to be -23", self.one("silk", "device-in"))

    def test_a_removed_device_is_softer_than_a_connected_one(self):
        for name in impossible_sounds.SETS:
            loud = [loudness(read(str(ROOT / f"sounds/{name}/masters/device-{e}.wav"))[0]) for e in ("in", "out")]
            self.assertGreater(loud[0] - loud[1], .5, name)
        self.assertGreater(table()["device-in"][0], table()["device-out"][0])


class Strokes(Copy):
    """A device is told by how many strokes it has, and where they go."""
    def named(self, name, event, sound):
        folder = self.root / "sounds" / name
        write_master(str(folder / f"masters/{event}.wav"), sound)
        write_os(str(folder / f"os-format/{event}.wav"), to_os(sound))
        return told(self.root / "sounds", name, event, impossible_sounds.plan())

    def test_no_two_sounds_of_a_set_have_the_same_shape(self):
        for name in impossible_sounds.SETS:
            shapes = {e: (len(STROKES[name, e]), tuple(n for s, k, *_, notes in TUNES if (s, k) == (name, e) for _, n in notes)) for e in ("device-in", "device-out", "device-failed", "notify", "error")}
            self.assertEqual(len(set(shapes.values())), 5, shapes)

    def test_each_step_goes_where_its_sound_says(self):
        """In The endless rise a note sounds in every octave, and the ear takes the shorter way: only a step below half an octave is heard as it is meant."""
        ways = {"device-in": 1, "device-out": -1, "battery-low": -1, "battery-critical": -1, "charging": 1}
        for name, event, *_, notes in TUNES:
            way = ways.get(event)
            for i, ((_, a), (_, b)) in enumerate(zip(notes, notes[1:])) if way else ():
                if event == "battery-critical" and i == 2:     # its second half begins at the top again
                    continue
                step = b - a
                if name == "endless-rise":
                    step = (b - a + 6) % 12 - 6
                    self.assertNotEqual(abs(step), 6)
                self.assertGreater(step * way, 0, (name, event, a, b))

    def test_each_newer_sound_is_held_by_its_numbers_and_its_strokes(self):
        newer, wanted = list(json.loads((ROOT / "manifest.json").read_bytes())["events"])[6:], table()
        path = self.root / "docs/quality.md"
        path.write_text("".join(line for line in path.read_text().splitlines(True) if not any(line.startswith(f"| `{e}` |") for e in newer)))
        said = self.run_here("source/check.py", "sounds").stdout
        self.assertEqual([e for e in newer if f"docs/quality.md has no row for {e}\n" not in said], [])
        for i, event in enumerate(newer):
            name = list(impossible_sounds.SETS)[i % 3]
            good, _ = read(str(ROOT / f"sounds/{name}/masters/{event}.wav"))
            write_master(str(self.root / f"sounds/{name}/masters/{event}.wav"), good * 10 ** (-3 / 20))     # softer: a loud sound would be named for its peak first
            lufs = wanted[event][0]
            self.assertTrue([line for line in sound(self.root / "sounds" / name, event, *wanted[event])[0] if f"LUFS, has to be {lufs:.0f}" in line], event)
            begins, late = int(STROKES[name, event][-1] * 48000), good.shape[1]
            more = np.pad(good, ((0, 0), (0, 9600)))
            more[:, late:late + 4800] = good[:, begins:begins + 4800]
            other, _ = read(str(ROOT / f"sounds/{name}/masters/{newer[i - 1]}.wav"))     # its neighbour, and the last for the first
            for what, wrong in (("one more", more), ("another", other)):
                lines = self.named(name, event, wrong)
                for quality in ("masters", "os-format"):
                    self.assertTrue([line for line in lines if line.startswith(f"{name}/{quality}/") and ("strokes at" in line or "the note at" in line)], (name, event, what, quality))

    def test_a_stroke_that_is_missing_or_too_many_is_named(self):
        sound, _ = read(str(ROOT / "sounds/four-notes/masters/device-failed.wav"))
        two, four = sound.copy(), np.pad(sound, ((0, 0), (0, 9600)))
        two[:, 14000:] = 0
        four[:, 21600:21600 + 7000] += sound[:, :7000]
        t = np.arange(sound.shape[1]) / 48000
        held = np.stack([np.sin(2 * np.pi * 466.16 * t) * np.minimum(1, t / .003) * .1] * 2) * np.maximum(0, 1 - t)
        for other, count in ((two, 2), (four, 4), (held, 1)):
            lines = [line for line in self.named("four-notes", "device-failed", other) if "strokes at" in line]
            self.assertEqual([len(line.split("strokes at ")[1].split(" s,")[0].split(", ")) for line in lines], [count, count])

    def test_a_stroke_at_the_wrong_time_is_named(self):
        sound, _ = read(str(ROOT / "sounds/four-notes/masters/device-failed.wav"))
        start = int(STROKES["four-notes", "device-failed"][2] * 48000) - 480
        late = np.concatenate([sound[:, :start], sound[:, start - 2400:start], sound[:, start:]], axis=1)     # the third stroke 50 ms late
        lines = [line for line in self.named("four-notes", "device-failed", late) if "strokes at" in line]
        self.assertEqual([len(line.split("strokes at ")[1].split(" s,")[0].split(", ")) for line in lines], [3, 3])

    def test_one_sound_in_the_place_of_another_is_named(self):
        for old, new in (("device-in", "device-out"), ("device-out", "device-in"), ("device-in", "error"), ("notify", "device-in")):
            lines = self.named("endless-rise", new, read(str(ROOT / f"sounds/endless-rise/masters/{old}.wav"))[0])
            self.assertTrue([line for line in lines if "the note at" in line or "strokes at" in line], (old, new))
            for q in ("masters", "os-format"):
                shutil.copy(ROOT / f"sounds/endless-rise/{q}/{new}.wav", self.root / f"sounds/endless-rise/{q}/{new}.wav")

    def test_a_tune_without_its_event_is_named(self):
        place = self.root / "manifest.json"
        listed = json.loads(place.read_text())
        del listed["events"]["device-in"]
        place.write_text(json.dumps(listed))
        shutil.rmtree(self.root / "sounds/silk")
        self.assertIn("silk/masters/device-in.wav: missing, and it has a tune", self.run_here("source/check.py", "sounds").stdout)
        listed["sets"] = [s for s in listed["sets"] if s["id"] != "silk"]     # the set is gone, its events are not
        place.write_text(json.dumps(listed))
        self.assertIn("silk/os-format/device-out.wav: missing, and it has a tune", self.run_here("source/check.py", "sounds").stdout)


HELD = "import os; os.replace = lambda a, b: (_ for _ in ()).throw(PermissionError(13, 'The process cannot access the file', str(b)))"
FAULTS = (FULL, "No space left on device"), (HELD, "cannot access the file")


class Heard(Copy):
    """What the sounds say, measured in the finished files and not read in the lists of source/check.py."""
    RANGE = {"four-notes": (400, 1000), "endless-rise": (240, 480), "silk": (300, 800)}
    known = {}

    def heard(self, name, quality, event):
        """The strokes of a sound, the steps between their notes in semitones, and its loudness. The same file is measured once."""
        path = self.root / f"sounds/{name}/{quality}/{event}.wav"
        key = name, hashlib.sha256(path.read_bytes()).digest()
        if key not in self.known:
            self.known[key] = self.measured(name, path)
        return self.known[key]

    def measured(self, name, path):
        x, rate = read(str(path))
        at = strokes(x, rate)
        notes = [note(x, rate, a, *self.RANGE[name], .09) for a in at]
        steps = [b - a for a, b in zip(notes, notes[1:])]
        if name == "endless-rise":     # a note sounds there in every octave, and the ear takes the shorter way
            steps = [(s + 6) % 12 - 6 for s in steps]
        if rate != 48000:
            n = round(x.shape[1] * 48000 / rate)
            x = np.repeat(np.fft.irfft(np.fft.rfft(x[0]), n)[None] * n / x.shape[1], 2, 0)
        return at, steps, loudness(x)

    def power(self, name, quality):
        """What is wrong with the three sounds of the battery and the cable in one set."""
        (low, sinks, _), (critical, hurry, loud), (_, climbs, _) = (self.heard(name, quality, e) for e in ("battery-low", "battery-critical", "charging"))
        others = {e: self.heard(name, quality, e)[2] for e in json.loads((ROOT / "manifest.json").read_bytes())["events"] if e not in ("startup", "battery-critical")}
        took, half = low[-1] - low[0], len(critical) // 2
        return [what for what, wrong in (
            ("critical has not the strokes of low twice", len(low) != 3 or len(critical) != 6),
            ("a half of critical is slow", max(critical[half - 1] - critical[0], critical[-1] - critical[half]) >= took / 2),
            ("critical is not louder than " + max(others, key=others.get), loud <= max(others.values()) + .2),
            ("low does not go down", max(sinks, default=0) > -1), ("critical does not go down", max((s for i, s in enumerate(hurry) if i != half - 1), default=0) > -1),
            ("charging does not go up", min(climbs, default=0) < 1)) if wrong]

    def put(self, name, event, sound):
        write_master(str(self.root / f"sounds/{name}/masters/{event}.wav"), sound)
        write_os(str(self.root / f"sounds/{name}/os-format/{event}.wav"), to_os(sound))

    def back(self, name):
        shutil.copytree(ROOT / "sounds" / name, self.root / "sounds" / name, dirs_exist_ok=True)

    def test_low_critical_and_charging_are_told_apart(self):
        for name in self.RANGE:
            for quality in ("masters", "os-format"):
                self.assertEqual(self.power(name, quality), [], (name, quality))

    def test_a_power_sound_that_says_something_else_is_named(self):
        sounds = {e: read(str(ROOT / f"sounds/silk/masters/{e}.wav"))[0] for e in ("battery-low", "battery-critical", "charging")}
        critical, second = sounds["battery-critical"], int(.51 * 48000)
        late = critical[:, second:]
        slow = np.concatenate([critical[:, :second], late[:, :6000], np.zeros((2, 9600)), late[:, 6000:12200], np.zeros((2, 9600)), late[:, 12200:]], axis=1)
        for event, sound, what in (("battery-critical", slow, "a half of critical is slow"), ("battery-critical", critical * 10 ** (-1.5 / 20), "critical is not louder than"),
                                   ("battery-low", sounds["charging"], "low does not go down"), ("battery-low", critical, "critical has not the strokes of low twice"),
                                   ("battery-critical", sounds["battery-low"], "critical has not the strokes of low twice"), ("battery-critical", sounds["charging"], "critical does not go down"),
                                   ("charging", sounds["battery-low"], "charging does not go up"), ("charging", critical, "charging does not go up")):
            self.put("silk", event, sound)
            for quality in ("masters", "os-format"):
                self.assertTrue([line for line in self.power("silk", quality) if line.startswith(what)], (event, what, quality))
            self.back("silk")
        one = sounds["charging"][:, :6240] * np.linspace(1, 0, 6240) ** 2     # one stroke has no way to go
        for event, what in (("battery-low", "low does not go down"), ("battery-critical", "critical does not go down"), ("charging", "charging does not go up")):
            self.put("silk", event, np.pad(one, ((0, 0), (0, 48000))))
            self.assertIn(what, self.power("silk", "masters"))
            self.back("silk")


    def people(self, name, quality):
        """What is wrong with the message, the reminder and the alarm in one set."""
        (said, turn, _), (rang, same, _), (beats, _, _) = (self.heard(name, quality, e) for e in ("message", "reminder", "alarm"))
        return [what for what, wrong in (
            ("the message is no turn up and back", len(said) != 3 or not (turn[0] > 1 and abs(sum(turn)) < .3)),
            ("the reminder is not one note twice", len(rang) != 2 or abs(same[0]) > .3),
            ("the reminder has not half a second", abs(rang[-1] - rang[0] - .5) > .02),
            ("the alarm is not on its beat", len(beats) != 8 or max(abs(a - b - .3 * k) for a, b, k in zip(beats, beats[:1] * 8, (0, 1, 2, 3, 6, 7, 8, 9))) > .02)) if wrong]

    def test_message_reminder_and_alarm_say_what_they_are(self):
        for name in self.RANGE:
            for quality in ("masters", "os-format"):
                self.assertEqual(self.people(name, quality), [], (name, quality))

    def test_a_sound_for_people_that_says_something_else_is_named(self):
        def cut(sound, *parts):
            return np.concatenate([sound[:, int(a * 48000):int(b * 48000)] for a, b in parts], axis=1)
        message, reminder, alarm = (read(str(ROOT / f"sounds/silk/masters/{e}.wav"))[0] for e in ("message", "reminder", "alarm"))
        for event, sound, what in (("message", cut(message, (.10, .21), (0, .10), (.10, 1.6)), "the message is no turn"), ("message", reminder, "the message is no turn"),
                                   ("reminder", cut(reminder, (0, .28), (.48, 2.4)), "the reminder has not half a second"), ("reminder", cut(message, (0, .10), (.10, .20)), "the reminder is not one note"),
                                   ("alarm", cut(alarm, (0, 1.5), (1.6, 3.6)), "the alarm is not on its beat")):
            self.put("silk", event, sound)
            for quality in ("masters", "os-format"):
                self.assertTrue([line for line in self.people("silk", quality) if line.startswith(what)], (event, what, quality))
            self.back("silk")

    def test_what_a_sound_says_is_held_apart_from_its_lists(self):
        """A message upside down and a reminder in a hurry, with TUNES and STROKES changed along with them: the lists find nothing, and people() does."""
        message, reminder = (read(str(ROOT / f"sounds/silk/masters/{e}.wav"))[0] for e in ("message", "reminder"))
        cut = lambda sound, *parts: np.concatenate([sound[:, int(a * 48000):int(b * 48000)] for a, b in parts], axis=1)
        for event, sound, notes, what in (("message", np.pad(cut(message, (.11, .22), (0, .11), (.11, .22)) * np.minimum(1, np.linspace(.33 / .03, 0, 15840)), ((0, 0), (0, 48000))), ((0, 74), (.11, 72), (.22, 74)), "the message is no turn up and back"),
                                          ("reminder", cut(reminder, (0, .28), (.48, 2.4)), ((0, 69), (.3, 69)), "the reminder has not half a second")):
            self.put("silk", event, sound)
            self.assertNotEqual(told(self.root / "sounds", "silk", event, (event,)), [], event)     # the lists as they are name it
            tunes = [t[:5] + (notes,) if t[:2] == ("silk", event) else t for t in check.TUNES]
            with mock.patch.object(check, "TUNES", tunes), mock.patch.dict(check.STROKES, {("silk", event): tuple(at for at, _ in notes)}):
                self.assertEqual(told(self.root / "sounds", "silk", event, (event,)), [], event)
                for quality in ("masters", "os-format"):     # with the lists as they are changed
                    self.assertEqual(self.people("silk", quality), [what], (event, quality))
            with mock.patch.object(check, "TUNES", []), mock.patch.dict(check.STROKES, clear=True):     # and without any list
                for quality in ("masters", "os-format"):
                    self.assertEqual(self.people("silk", quality), [what], (event, quality))
            self.back("silk")

    def climbs(self, quality):
        """The eight steps of one turn of the staircase; the last leads from its end to its beginning."""
        x, rate = read(str(self.root / f"sounds/endless-rise/{quality}/alarm.wav"))
        notes = [note(x, rate, a, 240, 480, .09) for a in strokes(x, rate)]
        return [(b - a + 6) % 12 - 6 for a, b in zip(notes, notes[1:] + notes[:1])]

    def test_the_staircase_of_the_alarm_never_ends(self):
        right = lambda steps: len(steps) == 8 and min(steps) > .5 and max(steps) < 5.5 and abs(sum(steps) - 24) < .5
        for quality in ("masters", "os-format"):
            self.assertTrue(right(self.climbs(quality)), quality)
        x, _ = read(str(ROOT / "sounds/endless-rise/masters/alarm.wav"))
        at = [int(.3 * 48000 * k) for k in range(13)]
        for order in ([0, 2, 1, *range(3, 12)], [*range(9), 7, 10, 11]):     # two steps change places; the last does not lead back
            self.put("endless-rise", "alarm", np.concatenate([x[:, at[k]:at[k + 1]] for k in order], axis=1))
            for quality in ("masters", "os-format"):
                self.assertFalse(right(self.climbs(quality)), (order, quality))
        self.back("endless-rise")

    def test_everybody_joins_the_second_time(self):
        def more(quality):
            """How much stronger the second name is where people hum, in dB."""
            x, rate = read(str(self.root / f"sounds/four-notes/{quality}/alarm.wav"))
            power = lambda a: (np.abs(np.fft.rfft(x[:, int(a * rate):int((a + 1.5) * rate)] * np.hanning(int(a * rate + 1.5 * rate) - int(a * rate))))[:, 300:750] ** 2).sum()     # 200 to 500 Hz
            return 10 * np.log10(power(1.8) / power(0))
        for quality in ("masters", "os-format"):
            self.assertGreater(more(quality), 2, quality)
        alone = 'import four, numpy; four.hum = lambda notes, rng, length, *a, **k: numpy.zeros((2, int(length * 48000)));'
        done = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, 'source'); {alone} import impossible_sounds; impossible_sounds.build(('sounds', 'four-notes', 'alarm', *impossible_sounds.plan()['alarm']))"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        for quality in ("masters", "os-format"):
            self.assertLess(more(quality), 2, quality)
        self.back("four-notes")

    def test_the_alarm_goes_round_without_a_seam(self):
        for name in self.RANGE:
            for quality, frames in (("masters", 172800), ("os-format", 79380)):
                x, rate = read(str(ROOT / f"sounds/{name}/{quality}/alarm.wav"))
                self.assertEqual(x.shape[1], frames)
                twice = strokes(np.concatenate([x, x], axis=1), rate)
                want = [a + turn for turn in (0, 3.6) for a in STROKES[name, "alarm"]]
                self.assertEqual(len(twice), 16)
                self.assertLess(max(abs(a - b) for a, b in zip(twice, want)), .02)
                self.assertFalse(pops(np.concatenate([x[:, -frames // 4:], x[:, :2]], axis=1), rate, 0))     # the end and the first two frames of the next turn

    def planted(self, quality, change):
        """What told() and the measures say of the alarm of Four notes with one file changed."""
        path = self.root / f"sounds/four-notes/{quality}/alarm.wav"
        head, data = path.read_bytes()[:44], np.frombuffer(path.read_bytes()[44:], np.uint8)
        wide = 6 if quality == "masters" else 2
        data = change(data[:len(data) // wide * wide].reshape(-1, wide).copy(), 48000 if quality == "masters" else 22050).tobytes()
        path.write_bytes(head[:4] + struct.pack("<I", 36 + len(data)) + head[8:40] + struct.pack("<I", len(data)) + data)
        bad, _ = sound(self.root / "sounds/four-notes", "alarm", *table()["alarm"])
        self.back("four-notes")
        return " ".join(line for line in bad if quality in line)

    def test_one_frame_too_many_and_one_too_few_are_named(self):
        for quality in ("masters", "os-format"):
            self.assertEqual(self.planted(quality, lambda f, r: f), "")
            for change in (lambda f, r: f[:-1], lambda f, r: np.concatenate([f, f[-1:]])):
                self.assertIn("frames, has to go round in exactly", self.planted(quality, change))

    def test_a_pop_is_named_also_beside_a_late_stroke(self):
        for name in self.RANGE:
            for quality in ("masters", "os-format"):
                x, rate = read(str(ROOT / f"sounds/{name}/{quality}/alarm.wav"))
                self.assertFalse(pops(x, rate), (name, quality))
                for at, ms, high in ((2.704, 0, .0625), (2.704, 4, .0625), (2.734, 0, .0625), (2.734, 4, .0625), (2.734, 15, .0625), (3.1, 4, .012), (3.1, 30, .012), (3.55, 0, .0625)):
                    y, first = x.copy(), int(at * rate)
                    y[:, first:first + max(1, int(ms * rate / 1000))] += high
                    self.assertTrue(pops(y, rate), (name, quality, at, ms))

        def jump(frames, rate):
            frames[int(2.734 * rate), (2, 5) if frames.shape[1] == 6 else (1,)] ^= 0x08     # one sample jumps by a sixteenth of full scale
            return frames
        for quality in ("masters", "os-format"):
            self.assertIn("a pop near its end", self.planted(quality, jump))

    def test_a_pop_is_told_the_same_way_whatever_the_list_of_strokes_says(self):
        key, right = ("four-notes", "alarm"), STROKES["four-notes", "alarm"]

        def jump(frames, rate):
            frames[int(2.734 * rate), (2, 5) if frames.shape[1] == 6 else (1,)] ^= 0x08
            return frames
        for quality in ("masters", "os-format"):
            for change, pop in ((lambda f, r: f, False), (jump, True)):
                for strokes_of in (right, right[:1], (0, 3.59), None):
                    with mock.patch.dict(check.STROKES):
                        check.STROKES.pop(key)
                        if strokes_of:
                            check.STROKES[key] = strokes_of
                        said = self.planted(quality, change)
                    self.assertEqual("a pop near its end" in said, pop, (quality, strokes_of, said))
                    self.assertEqual("strokes are not written down" in said, strokes_of is None and not pop, (quality, strokes_of, said))


    def answers(self, name, quality):
        """What is wrong with the question, the permission, the screenshot and the volume in one set."""
        (asks, up, _), (knocks, steps, _), (shuts, _, _), (one, _, loud) = (self.heard(name, quality, e) for e in ("question", "permission", "screenshot", "volume"))
        home = {"four-notes": 70, "endless-rise": 62, "silk": 65}[name]
        x, rate = read(str(self.root / f"sounds/{name}/{quality}/question.wav"))
        last = (note(x, rate, asks[-1], *self.RANGE[name], .09) - home) % 12
        level = lambda x, at, wide=.03: 10 * np.log10((x[:, int(at * rate):int((at + wide) * rate)] ** 2).sum() / (int((at + wide) * rate) - int(at * rate)) / len(x) + 1e-15)     # silence after the end counts as silence
        shot, _ = read(str(self.root / f"sounds/{name}/{quality}/screenshot.wav"))
        others = sorted(self.heard(name, quality, e)[2] for e in json.loads((ROOT / "manifest.json").read_bytes())["events"] if e != "volume")
        middle = (others[len(others) // 2 - 1] + others[len(others) // 2]) / 2
        return [what for what, wrong in (
            ("the question does not go up and wait below home", len(asks) != 2 or up[0] < 1 or abs(last - 11) > .3),
            ("the question does not wait", level(x, asks[-1] + .3) < level(x, asks[-1]) - 20),
            ("permission is not two equal knocks and a higher note", len(knocks) != 3 or abs(steps[0]) > .3 or steps[1] < 1),
            ("the screenshot is not two quick clicks", not .2 <= shot.shape[1] / rate <= .4 or len(shuts) != 2 or shuts[1] - shuts[0] > .12),
            ("the screenshot holds a note", any(level(shot, a + .085, .008) > level(shot, a, .02) - 20 for a in shuts)),
            ("the volume is not one stroke", len(one) != 1), ("the volume is far from the other sounds", abs(loud - middle) > 6)) if wrong]

    def test_the_answers_say_what_they_are(self):
        for name in self.RANGE:
            for quality in ("masters", "os-format"):
                self.assertEqual(self.answers(name, quality), [], (name, quality))

    def test_an_answer_that_says_something_else_is_named(self):
        get = lambda event: read(str(ROOT / f"sounds/silk/masters/{event}.wav"))[0]
        question, permission, shot, volume = map(get, ("question", "permission", "screenshot", "volume"))
        fade = lambda x, at: x * np.where(np.arange(x.shape[1]) < at * 48000, 1, np.exp(-np.maximum(np.arange(x.shape[1]) / 48000 - at, 0) / .03))
        cases = [("question", np.concatenate([question[:, 9600:19200], question[:, :9600], question[:, 19200:]], axis=1), "the question does not go up"), ("question", fade(question, .30), "the question does not wait"),
                 ("question", question[:, :int(.30 * 48000)] * np.minimum(1, np.linspace(30, 0, int(.30 * 48000))), "the question does not wait"), ("question", get("device-in"), "the question does not go up"), ("permission", fade(np.concatenate([permission[:, 16300:26000], permission[:, :16300]], axis=1), .44), "permission is not"),
                 ("permission", get("device-failed"), "permission is not"), ("screenshot", shot[:, :4600], "the screenshot is not two"), ("screenshot", np.pad(shot, ((0, 0), (0, 9600))), "the screenshot is not two"),
                 ("screenshot", np.concatenate([volume[:, :4800] * .4, shot[:, 4800:]], axis=1), "the screenshot holds a note"), ("screenshot", fade(np.concatenate([volume[:, :4800], get("reminder")[:, :14400]], axis=1), .36), "the screenshot holds a note"), ("volume", get("reminder"), "the volume is not one stroke"),
                 ("volume", volume * 10 ** (10.2 / 20), "the volume is far"), ("volume", volume * 10 ** (-4.2 / 20), "the volume is far")]
        for event, sound, what in cases:
            self.put("silk", event, sound)
            at = strokes(sound, 48000)
            low, high = self.RANGE["silk"]
            tunes = [t for t in check.TUNES if t[:2] != ("silk", event)]
            wrong = tunes + [("silk", event, .09, low, high, tuple((a, note(sound, 48000, a, low, high, .09)) for a in at))] * any(t[:2] == ("silk", event) for t in check.TUNES)
            for lists, times in ((check.TUNES, check.STROKES), (wrong, check.STROKES | {("silk", event): tuple(at)}), ([], {})):     # as they are, changed along with the sound, and empty
                with mock.patch.object(check, "TUNES", lists), mock.patch.dict(check.STROKES, times, clear=True):
                    if lists is wrong:     # the lists find nothing in it any more
                        self.assertEqual([line for line in told(self.root / "sounds", "silk", event, (event,)) if "strokes" in line or "the note at" in line], [], (event, what))
                    for quality in ("masters", "os-format"):
                        said = self.answers("silk", quality)
                        self.assertTrue([line for line in said if line.startswith(what)], (event, what, quality, said))
            self.back("silk")

    def alike(self, name, quality):
        """The pairs of sounds of a set that begin their strokes at the same times and on the same notes."""
        shapes = {}
        for event in json.loads((ROOT / "manifest.json").read_bytes())["events"]:
            x, rate = read(str(self.root / f"sounds/{name}/{quality}/{event}.wav"))
            shapes[event] = [(a, note(x, rate, a, *self.RANGE[name], .09)) for a in strokes(x, rate)]
        same = lambda a, b: len(a) == len(b) and all(abs(s - t) < .04 and abs(p - q) < .5 for (s, p), (t, q) in zip(a, b))
        pairs = list(itertools.combinations(shapes, 2))
        self.assertEqual(len(pairs), 171)
        return [pair for pair in pairs if same(*(shapes[e] for e in pair))]

    def test_no_two_sounds_of_a_set_are_taken_for_each_other(self):
        for name in self.RANGE:
            for quality in ("masters", "os-format"):
                self.assertEqual(self.alike(name, quality), [], (name, quality))
        self.put("silk", "message", read(str(ROOT / "sounds/silk/masters/notify.wav"))[0])
        for quality in ("masters", "os-format"):
            self.assertEqual(self.alike("silk", quality), [("notify", "message")])

    def test_each_set_has_a_colour_of_its_own(self):
        def colour(name, event, quality="masters"):
            """The strength of each third of an octave from 100 Hz to 10 kHz, in dB of the whole."""
            x, rate = read(str(self.root / f"sounds/{name}/{quality}/{event}.wav"))
            size = max(x.shape[1], rate * 2)     # the whole sound, also behind its second second
            power, f = (np.abs(np.fft.rfft(x, size)) ** 2).sum(0), np.fft.rfftfreq(size, 1 / rate)
            edges = 100 * 2 ** (np.arange(21) / 3)
            return np.maximum(10 * np.log10(np.array([power[(f >= a) & (f < b)].sum() for a, b in zip(edges, edges[1:])]) / power.sum()), -60)
        def near():
            events = json.loads((ROOT / "manifest.json").read_bytes())["events"]
            return [(event, a, b, q) for event in events for a, b in itertools.combinations(self.RANGE, 2) for q in ("masters", "os-format") if np.abs(colour(a, event, q) - colour(b, event, q)).mean() < 2]
        self.assertEqual(near(), [])
        self.put("silk", "screenshot", read(str(ROOT / "sounds/endless-rise/masters/screenshot.wav"))[0])
        self.assertEqual(near(), [("screenshot", "endless-rise", "silk", q) for q in ("masters", "os-format")])
        self.back("silk")
        shutil.copy(ROOT / "sounds/four-notes/os-format/volume.wav", self.root / "sounds/silk/os-format/volume.wav")     # in the OS format alone
        self.assertEqual(near(), [("volume", "four-notes", "silk", "os-format")])
        self.back("silk")
        x = read(str(ROOT / "sounds/silk/masters/startup.wav"))[0]
        before, hiss = colour("silk", "startup"), np.where(np.arange(x.shape[1]) < 2 * 48000, 0, np.random.default_rng(1).normal(0, .05, x.shape[1]))
        self.put("silk", "startup", x + hiss * (np.arange(x.shape[1]) < x.shape[1] - 9600))
        self.assertGreater(np.abs(colour("silk", "startup") - before).mean(), 2)     # what differs only after two seconds counts


class New(Copy):
    """The order in docs/making.md for a new event, with a sound that every set borrows."""
    STEPS = (("tools/events.py", "--write"), ("source/impossible_sounds.py", "sounds", "door-chime"), ("source/verify.py", "--write"))

    def setUp(self):
        super().setUp()
        shutil.copy(ROOT / "events.json", self.root / "events.json")
        shutil.copytree(ROOT / "tests/names", self.root / "tests/names")
        self.manifest = self.root / "manifest.json"

    def begin(self, functions=True):
        listed, mapped = (json.loads((self.root / f).read_text()) for f in ("manifest.json", "events.json"))
        listed["events"]["door-chime"] = "SOUND_DOOR_CHIME"
        mapped["uses"]["door-chime"] = "A clock strikes"
        next(r for r in mapped["events"] if r.get("sound") == "notify")["sound"] = "door-chime"
        self.manifest.write_text(json.dumps(listed))
        (self.root / "events.json").write_text(json.dumps(mapped))
        path = self.root / "docs/quality.md"
        path.write_text(path.read_text().replace("| `click` |", "| `door-chime` | -36 LUFS | 0.16 s |\n| `click` |"))
        for name in ("four", "rise", "silk") if functions else ():
            path = self.root / f"source/{name}.py"
            path.write_text(path.read_text() + "\n\ndoor_chime = click\n")

    def go(self, *steps, before=""):
        return [(done.returncode, done.stdout + done.stderr) for done in (self.run_here(*step, before=before) for step in steps or self.STEPS)]

    def test_the_whole_order_brings_a_new_event_in(self):
        old = {p: p.read_bytes() for p in (self.root / "sounds").rglob("*.wav")}
        self.begin()
        self.assertEqual([status for status, _ in self.go()], [0, 0, 0])
        self.assertIn("| `door-chime.wav` | `SOUND_DOOR_CHIME` | A clock strikes |", (self.root / "docs/use.md").read_text())
        self.assertEqual(self.go(("source/verify.py",)), [(0, f"{len(old) + 6} sound files match\n")])
        self.assertEqual({p: p.read_bytes() for p in old}, old)

    def test_what_is_missing_is_named(self):
        self.begin(functions=False)
        status, said = self.go(self.STEPS[1])[0]
        self.assertEqual((status, said), (1, "endless-rise has no sound for door-chime; silk has no sound for door-chime; four-notes has no sound for door-chime\n"))
        self.go(self.STEPS[0])
        status, said = self.go(self.STEPS[2])[0]
        self.assertEqual((status, said.count(" is missing\n")), (1, 6))
        path = self.root / "docs/quality.md"
        path.write_text(path.read_text().replace("| `door-chime` |", "| `door-chimes` |"))
        self.assertIn("docs/quality.md has no row for door-chime", self.go(self.STEPS[1])[0][1])
        self.assertEqual(self.go(("source/impossible_sounds.py", "sounds", "gong"))[0][0], 1)

    def test_an_event_without_a_use_or_with_another_name_is_refused(self):
        self.begin()
        page = (self.root / "docs/use.md").read_bytes()
        listed, mapped = json.loads(self.manifest.read_text()), json.loads((self.root / "events.json").read_text())
        for change, what in ((lambda a, b: b["uses"].pop("door-chime"), "door-chime has no use"), (lambda a, b: b["uses"].update(gong="x"), "gong has a use and is not in manifest.json"),
                             (lambda a, b: a["events"].update({"door-chime": "SOUND_BELL"}), "door-chime is called SOUND_BELL in manifest.json, has to be SOUND_DOOR_CHIME"),
                             (lambda a, b: b["uses"].update({"door-chime": None}), "door-chime has no use"),
                             (lambda a, b: b["uses"].update({"door-chime": "A clock | strikes"}), "the use of door-chime is not one plain line"),
                             (lambda a, b: b["uses"].update({"door-chime": "A clock\nstrikes"}), "the use of door-chime is not one plain line")):
            a, b = json.loads(json.dumps([listed, mapped]))
            change(a, b)
            self.manifest.write_text(json.dumps(a))
            (self.root / "events.json").write_text(json.dumps(b))
            [(status, said)] = self.go(self.STEPS[0])
            self.assertEqual(status, 1)
            self.assertIn(what, said)
            self.assertEqual((self.root / "docs/use.md").read_bytes(), page)

    def test_one_wrong_page_leaves_the_other_as_it_was(self):
        self.begin()
        page, use = self.root / "docs/events.md", self.root / "docs/use.md"
        use.write_text(use.read_text().replace("<!-- made:files -->", ""))
        old = page.read_bytes()
        [(status, said)] = self.go(self.STEPS[0])
        self.assertEqual((status, "docs/use.md has 0 places for files" in said, page.read_bytes()), (1, True, old), said)

    def test_every_step_may_end_in_the_middle(self):
        old = {p: p.read_bytes() for p in (self.root / "sounds").rglob("*.wav")}
        self.begin()
        listed = self.manifest.read_bytes()
        self.go(self.STEPS[0])
        between = "import impossible_sounds; sys.modules['impossible_sounds'].write_os = lambda *a: __import__('os')._exit(9)"
        done = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, 'source'); {between}; impossible_sounds.build(('sounds', 'silk', 'door-chime', -36.0, .16))"], cwd=self.root)
        self.assertEqual(done.returncode, 9)
        self.assertTrue((self.root / "sounds/silk/masters/door-chime.wav").is_file())
        status, said = self.go(("source/verify.py",))[0]
        self.assertEqual(status, 1)
        self.assertIn("sounds/silk/masters/door-chime.wav is not in the manifest", said)
        self.assertIn("sounds/silk/os-format/door-chime.wav is missing", self.go(self.STEPS[2])[0][1])
        self.assertEqual(self.go(self.STEPS[1])[0][0], 0)
        for fault, what in FAULTS:
            status, said = self.go(self.STEPS[2], before=fault)[0]
            self.assertEqual((status, what in said, self.manifest.read_bytes()), (1, True, listed), said)
        self.assertEqual([status for status, _ in self.go()], [0, 0, 0])
        self.assertEqual(self.go(("source/verify.py",))[0][0], 0)
        self.assertEqual({p: p.read_bytes() for p in old}, old)
        self.assertEqual(list(self.root.rglob("*.part")), [])

    def test_a_run_that_ends_before_the_pictures_or_the_readme_is_named(self):
        for name in ("README.md", "release.json"):
            shutil.copy(ROOT / name, self.root / name)
        self.begin()
        self.assertEqual([status for status, _ in self.go()], [0, 0, 0])
        pictures, readme = ("tools/pictures.py",), ("tools/readme.py",)
        self.assertEqual([status for status, _ in self.go(pictures, readme)], [1, 1])
        self.assertEqual([status for status, _ in self.go((*pictures, "--write"), pictures, readme)], [0, 0, 1])
        old = (self.root / "site/pictures.js").read_bytes()
        self.go(("source/impossible_sounds.py", "sounds", "door-chime"))
        self.assertEqual([status for status, _ in self.go((*readme, "--write"), pictures, readme)], [0, 0, 0])
        self.assertEqual((self.root / "site/pictures.js").read_bytes(), old)
        path = self.root / "README.md"
        whole, stale = path.read_bytes(), (ROOT / "README.md").read_bytes()
        path.write_bytes(stale)
        for fault, what in FAULTS:
            status, said = self.go((*readme, "--write"), before=fault)[0]
            self.assertEqual((status, what in said, path.read_bytes()), (1, True, stale), said)
        self.assertEqual([status for status, _ in self.go((*readme, "--write"), readme)], [0, 0])
        self.assertEqual((path.read_bytes(), list(self.root.rglob("*.part"))), (whole, []))

    def test_a_file_that_nobody_lists_stays_and_is_named(self):
        path = self.root / "sounds/silk/masters/other.wav"
        shutil.copy(self.root / CLICK, path)
        status, said = self.go(self.STEPS[2])[0]
        self.assertEqual((status, said, path.is_file()), (1, "sounds/silk/masters/other.wav is not in the manifest\n", True))


if __name__ == "__main__":
    unittest.main()
