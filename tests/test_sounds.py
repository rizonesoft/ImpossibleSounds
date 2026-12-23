import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVENTS = {"startup", "shutdown", "notify", "error", "recycle", "click"}


def run(root, *words):
    return subprocess.run([sys.executable, *words], cwd=root, capture_output=True, text=True)


class Sounds(unittest.TestCase):
    def setUp(self):
        self.listed = json.loads((ROOT / "manifest.json").read_bytes())

    def test_every_file_is_the_one_the_manifest_names(self):
        done = run(ROOT, "source/verify.py")
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "36 sound files match"))

    def test_the_manifest_names_every_file(self):
        named = {f["path"] for s in self.listed["sets"] for sound in s["sounds"].values() for f in sound.values()}
        self.assertEqual(named, {str(p.relative_to(ROOT)) for p in (ROOT / "sounds").rglob("*.wav")})

    def test_every_set_has_all_six_events_and_the_default_is_a_set(self):
        self.assertEqual(set(self.listed["events"]), EVENTS)
        for a_set in self.listed["sets"]:
            self.assertEqual(set(a_set["sounds"]), EVENTS, a_set["id"])
        self.assertIn(self.listed["default"], [s["id"] for s in self.listed["sets"]])

    def test_a_changed_sound_and_its_old_picture_are_found(self):
        with tempfile.TemporaryDirectory() as place:
            root = Path(place) / "copy"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "build", "node_modules", "identity"))
            path = root / "sounds/silk/masters/click.wav"
            data = bytearray(path.read_bytes())
            data[1000] ^= 1
            path.write_bytes(data)
            done = run(root, "source/verify.py")
            self.assertEqual(done.returncode, 1)
            self.assertIn("sounds/silk/masters/click.wav differs from the manifest", done.stdout)
            self.assertEqual(run(root, "source/verify.py", "--write").returncode, 0)
            old = run(root, "tools/pictures.py")
            self.assertEqual((old.returncode, old.stderr.strip()), (1, "pictures that are not those of the sounds: silk click"))

    def test_a_picture_that_was_changed_or_belongs_to_nothing_is_found(self):
        with tempfile.TemporaryDirectory() as place:
            root = Path(place) / "copy"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "build", "node_modules", "identity"))
            path = root / "site/pictures.js"
            head, _, text = path.read_text().partition("window.PICTURES=")
            for change, name in ((lambda p: p["silk"]["error"].update(p="////" + p["silk"]["error"]["p"][4:]), "silk error"), (lambda p: p["silk"].update(chime=p["silk"]["error"]), "silk chime")):
                pictures = json.loads(text.rstrip().rstrip(";"))
                change(pictures)
                path.write_text(f"{head}window.PICTURES={json.dumps(pictures)};\n")
                done = run(root, "tools/pictures.py")
                self.assertEqual((done.returncode, done.stderr.strip()), (1, f"pictures that are not those of the sounds: {name}"))

    def test_the_second_look_fails_on_a_planted_pop(self):
        with tempfile.TemporaryDirectory() as place:
            shutil.copytree(ROOT / "sounds", Path(place) / "sounds")
            self.assertEqual(run(ROOT, "source/check.py", f"{place}/sounds").returncode, 0)
            path = Path(place) / "sounds/silk/masters/startup.wav"
            data = bytearray(path.read_bytes())
            data[-6000:-5997] = b"\x00\x00\x40"
            path.write_bytes(data)
            self.assertEqual(run(ROOT, "source/check.py", f"{place}/sounds").returncode, 1)

    def test_the_page_offers_what_the_manifest_holds(self):
        script = (ROOT / "site/sounds.js").read_text()
        for a_set in self.listed["sets"]:
            self.assertIn(f'["{a_set["id"]}","{a_set["title"]}"', script)
        self.assertEqual(set(re.findall(r'"(\w+)"', re.search(r"ORDER=\[(.*?)\]", script)[1])), EVENTS)


if __name__ == "__main__":
    unittest.main()
