"""The programs of source/ and tools/pictures.py: they write whole files or none, and name what is wrong with a sound."""
import io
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

import verify
import whole
from check import header, sound, table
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
                 (lambda m: m["sets"][2]["sounds"].pop("click"), "silk does not have every event"),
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
        self.assertIn("extra.wav is not in the manifest", faults[0])
        self.assertIn("click.wav is missing", faults[0])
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

    def test_the_generator_and_the_guide_say_the_same_numbers(self):
        from impossible_sounds import LEVEL
        self.assertEqual(table(), LEVEL)


if __name__ == "__main__":
    unittest.main()
