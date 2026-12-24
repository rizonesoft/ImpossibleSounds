import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIRST = ("startup", "shutdown", "notify", "error", "recycle", "click")


def run(root, *words):
    return subprocess.run([sys.executable, *words], cwd=root, capture_output=True, text=True)


class Sounds(unittest.TestCase):
    def setUp(self):
        self.listed = json.loads((ROOT / "manifest.json").read_bytes())

    def test_every_file_is_the_one_the_manifest_names(self):
        done = run(ROOT, "source/verify.py")
        self.assertEqual((done.returncode, done.stdout.strip()), (0, f"{2 * len(self.listed['events']) * len(self.listed['sets'])} sound files match"))

    def test_the_manifest_names_every_file(self):
        named = {f["path"] for s in self.listed["sets"] for sound in s["sounds"].values() for f in sound.values()}
        self.assertEqual(named, {p.relative_to(ROOT).as_posix() for p in (ROOT / "sounds").rglob("*.wav")})

    def test_every_set_has_every_event_and_the_default_is_a_set(self):
        self.assertEqual(tuple(self.listed["events"])[:6], FIRST)
        for a_set in self.listed["sets"]:
            self.assertEqual(set(a_set["sounds"]), set(self.listed["events"]), a_set["id"])
        self.assertIn(self.listed["default"], [s["id"] for s in self.listed["sets"]])

    def flip(self, path):
        data = bytearray(path.read_bytes())
        data[1000] ^= 1
        path.write_bytes(data)

    def older(self, root):
        """The published sounds in a folder that are not the bytes of the release that brought them. `sha256sum -c tests/older.sha256` says the same."""
        lines = [line.split("  ") for line in (ROOT / "tests/older.sha256").read_text(encoding="utf-8").splitlines()]
        return len({path for _, path in lines}), [path for digest, path in lines if hashlib.sha256((root / path).read_bytes()).hexdigest() != digest]

    def test_a_published_sound_stays_as_it_is(self):
        """The manifest is renewed with every rebuild, so it cannot say this."""
        self.assertEqual(self.older(ROOT), (72, []))

    def test_a_changed_sound_and_its_old_picture_are_found(self):
        with tempfile.TemporaryDirectory() as place:
            root = Path(place) / "copy"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "build", "node_modules", "identity"))
            path = root / "sounds/silk/masters/battery-low.wav"
            self.flip(path)
            self.assertEqual(run(root, "source/verify.py", "--write").returncode, 0)
            self.assertEqual(self.older(root), (72, ["sounds/silk/masters/battery-low.wav"]))     # also a younger one
            self.flip(path)
            self.assertEqual(run(root, "source/verify.py", "--write").returncode, 0)
            path = root / "sounds/silk/masters/click.wav"
            self.flip(path)
            done = run(root, "source/verify.py")
            self.assertEqual(done.returncode, 1)
            self.assertIn("sounds/silk/masters/click.wav differs from the manifest", done.stdout)
            self.assertEqual(run(root, "source/verify.py", "--write").returncode, 0)
            self.assertEqual(self.older(root), (72, ["sounds/silk/masters/click.wav"]))     # also when the manifest has it as its own
            old = run(root, "tools/pictures.py")
            self.assertEqual((old.returncode, old.stderr.strip()), (1, "pictures that are not those of the sounds: silk click"))

    def test_a_picture_that_was_changed_or_belongs_to_nothing_is_found(self):
        with tempfile.TemporaryDirectory() as place:
            root = Path(place) / "copy"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "build", "node_modules", "identity"))
            path = root / "site/pictures.js"
            head, _, text = path.read_text(encoding="utf-8").partition("window.PICTURES=")
            for change, name in ((lambda p: p["silk"]["error"].update(p="////" + p["silk"]["error"]["p"][4:]), "silk error"), (lambda p: p["silk"].update(chime=p["silk"]["error"]), "silk chime")):
                pictures = json.loads(text.rstrip().rstrip(";"))
                change(pictures)
                path.write_text(f"{head}window.PICTURES={json.dumps(pictures)};\n", encoding="utf-8")
                done = run(root, "tools/pictures.py")
                self.assertEqual((done.returncode, done.stderr.strip()), (1, f"pictures that are not those of the sounds: {name}"))

    def test_the_second_look_fails_on_a_planted_pop(self):
        with tempfile.TemporaryDirectory() as place:
            shutil.copytree(ROOT / "sounds", Path(place) / "sounds")
            self.assertEqual(run(ROOT, "source/check.py", f"{place}/sounds").returncode, 0)
            path = Path(place) / "sounds/silk/masters/startup.wav"
            data = bytearray(path.read_bytes())
            at = 44 + (struct.unpack("<I", data[40:44])[0] // 6 - 50) * 6     # 50 frames before the end of the sound itself
            data[at:at + 3] = b"\x00\x00\x10"
            path.write_bytes(data)
            done = run(ROOT, "source/check.py", f"{place}/sounds")
            self.assertEqual((done.returncode, done.stdout.partition("PROBLEMS:\n")[2]), (1, "silk/masters/startup.wav: a pop near its end\n"))

    def test_each_set_says_what_each_sound_says(self):
        rows = {}
        parts = re.split(r"(?m)^## ", (ROOT / "docs/sets.md").read_text(encoding="utf-8"))
        for a_set in self.listed["sets"]:
            [part] = [p for p in parts if p.startswith(a_set["title"] + "\n")]
            rows[a_set["id"]] = re.findall(r"(?m)^\| (?!Sound |---)(.+?) \| .+ \|$", part)
            self.assertEqual((len(rows[a_set["id"]]), len(set(rows[a_set["id"]]))), (len(self.listed["events"]),) * 2, a_set["id"])
        self.assertEqual(len(set(map(tuple, rows.values()))), 1, rows)     # each set names the same sounds, in one order

    def test_the_pages_name_the_default_of_the_manifest(self):
        title = next(s["title"] for s in self.listed["sets"] if s["id"] == self.listed["default"])
        self.assertEqual(re.findall(r"^\| \*\*(.+?)\*\* \(default\)", (ROOT / "README.md").read_text(encoding="utf-8"), re.M), [title])
        self.assertEqual(re.findall(r"^## (.+)\n\nThe default\.", (ROOT / "docs/sets.md").read_text(encoding="utf-8"), re.M), [title])


if __name__ == "__main__":
    unittest.main()
