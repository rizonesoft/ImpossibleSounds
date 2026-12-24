"""The alert sounds for the Mac. What a Mac does with them is proven on one: tests/mac/prove.py."""
import io
import itertools
import json
import runpy
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "source"), str(ROOT)]
import mac_sounds     # noqa: E402
from linux_theme import sixteen     # noqa: E402
from common.shell import Refused     # noqa: E402
from look import read     # noqa: E402
from tests.test_linux import close     # noqa: E402

# Written down here and not worked out by the tool: the name that a person reads in the list, and the sound behind it.
NAMES = {f"Impossible {title} {called}.aiff": (a_set, sound) for (title, a_set), (called, sound) in itertools.product(
    (("Four Notes", "four-notes"), ("Endless Rise", "endless-rise"), ("Silk", "silk")), (("Notification", "notify"), ("Error", "error"), ("Message", "message")))}
VERSION = json.loads((ROOT / "family.json").read_bytes())["version"]
NAME, ZIP = mac_sounds.packed()


def wav(aiff):
    """The samples of an AIFF file as a WAV file, read by the letter of the format and not by the tool that wrote it."""
    if aiff[:4] != b"FORM" or aiff[8:12] != b"AIFF" or struct.unpack(">I", aiff[4:8])[0] != len(aiff) - 8:
        raise ValueError("no AIFF")
    chunks, at = {}, 12
    while at < len(aiff):
        size = struct.unpack(">I", aiff[at + 4:at + 8])[0]
        chunks[aiff[at:at + 4]] = aiff[at + 8:at + 8 + size]
        at += 8 + size + size % 2
    sides, count, bits, power, high = struct.unpack(">hIhHQ", chunks[b"COMM"])
    data = chunks[b"SSND"][8:]
    rate = high / 2 ** (63 - (power - 16383))
    if (sides, bits, rate, len(data), chunks[b"SSND"][:8]) != (2, 16, 48000, 4 * count, bytes(8)):
        raise ValueError(f"{sides} sides, {bits} bits, {rate} Hz, {len(data)} bytes for {count} frames")
    own = b"".join(struct.pack("<h", v) for v in struct.unpack(f">{2 * count}h", data))
    return b"RIFF" + struct.pack("<I", 36 + len(own)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 2, 48000, 192000, 4, 16) + b"data" + struct.pack("<I", len(own)) + own


def wrong(content):
    """What is wrong with a ZIP for the Mac."""
    home, out = f"impossible-sounds-mac-{VERSION}/", []
    with zipfile.ZipFile(io.BytesIO(content)) as opened:
        listed = opened.namelist()
        big = [f"{i.filename} is too big" for i in opened.infolist() if i.file_size > 2_000_000]     # nothing is unpacked before its size is known
        if big:
            return big
        files = {n: opened.read(n) for n in set(listed)}
    out += [f"{n} is there twice" for n in sorted(files) if listed.count(n) > 1]
    want = {home + n for n in (*NAMES, "LICENSE.txt")}
    out += [f"{n} is missing" for n in sorted(want - files.keys())] + [f"{n} does not belong there" for n in sorted(files.keys() - want)]
    if files.get(home + "LICENSE.txt") != (ROOT / "LICENSE").read_bytes():
        out.append("the licence is another one")
    for name, (a_set, sound) in NAMES.items():
        if home + name in files:
            try:
                master, have = ROOT / f"sounds/{a_set}/masters/{sound}.wav", wav(files[home + name])
                same = have[44:] == sixteen(master.read_bytes())[44:] and close(have, read(str(master))[0])     # the 16-bit file, sample for sample, and that one is the master
            except (ValueError, KeyError, struct.error) as error:
                out.append(f"{name}: {error}")
                continue
            if not same:
                out.append(f"{name} is not {sound} of {a_set}")
    return out


class Mac(unittest.TestCase):
    def test_the_zip_has_the_nine_sounds(self):
        self.assertEqual((NAME, wrong(ZIP), len(NAMES)), (f"impossible-sounds-mac-{VERSION}.zip", [], 9))
        self.assertEqual(mac_sounds.packed(), (NAME, ZIP))

    @unittest.skipUnless(shutil.which("file"), "the program file is not here")
    def test_the_program_file_knows_each_of_them(self):
        with zipfile.ZipFile(io.BytesIO(ZIP)) as opened, tempfile.TemporaryDirectory() as place:
            for name in NAMES:
                (Path(place) / "one").write_bytes(opened.read(f"impossible-sounds-mac-{VERSION}/{name}"))
                self.assertIn("AIFF audio", subprocess.run(["file", "--brief", Path(place) / "one"], capture_output=True, text=True, check=True, timeout=20).stdout, name)

    def test_a_wrong_zip_is_named(self):
        home, one, two = f"impossible-sounds-mac-{VERSION}/", "Impossible Silk Message.aiff", "Impossible Silk Error.aiff"
        with zipfile.ZipFile(io.BytesIO(ZIP)) as opened:
            files = [(n, opened.read(n)) for n in opened.namelist()]
        by = dict(files)

        def told(*pairs):
            out = io.BytesIO()
            with zipfile.ZipFile(out, "w") as new:
                for name, content in pairs:
                    new.writestr(name, content)
            return wrong(out.getvalue())
        put = lambda name, content: [(n, content if n == home + name else c) for n, c in files]
        right = by[home + one]
        body = right.index(b"SSND") + 16
        bit = right[:body + 40000] + bytes([right[body + 40000] ^ 0x20]) + right[body + 40001:]     # one sample, a quarter of full scale
        least = right[:body + 41] + bytes([right[body + 41] ^ 1]) + right[body + 42:]     # one sample, by the smallest step: a master halfway between two would allow both
        self.assertEqual(told(*put(one, least)), [f"{one} is not message of silk"])
        self.assertEqual(told(*files, (home + "big.aiff", bytes(3_000_000))), [f"{home}big.aiff is too big"])
        sides = right[:body] + b"".join(right[i + 2:i + 4] + right[i:i + 2] for i in range(body, len(right), 4))
        rate = right.replace(mac_sounds.RATE, struct.pack(">HQ", 16383 + 15, 44100 << 48))
        self.assertEqual(told(*put(one, bit)), [f"{one} is not message of silk"])
        self.assertEqual(told(*put(one, sides)), [f"{one} is not message of silk"])
        self.assertIn("44100.0 Hz", told(*put(one, rate))[0])
        swap = {home + one: by[home + two], home + two: right}
        self.assertEqual(sorted(told(*((n, swap.get(n, c)) for n, c in files))), [f"{two} is not error of silk", f"{one} is not message of silk"])
        self.assertEqual(told(*(f for f in files if f[0] != home + one)), [f"{home}{one} is missing"])
        self.assertEqual(told(*files, ("../x.aiff", right)), ["../x.aiff does not belong there"])
        self.assertEqual(told(*((n.replace("Silk Message", "Silk Note"), c) for n, c in files)), [f"{home}{one} is missing", f"{home}Impossible Silk Note.aiff does not belong there"])
        self.assertIn("no AIFF", told(*put(one, b"RIFF" + right[4:]))[0])

    def test_a_sound_of_another_kind_is_refused(self):
        for wrong_one in (b"", (ROOT / "sounds/silk/masters/click.wav").read_bytes(), (ROOT / "sounds/silk/os-format/click.wav").read_bytes()):
            self.assertRaises((Refused, struct.error), mac_sounds.aiff, wrong_one)


class Proof(unittest.TestCase):
    def test_it_starts_on_a_computer_of_github_only(self):
        proof = runpy.run_path(str(ROOT / "tests/mac/prove.py"))
        for env, right in (({}, False), ({"GITHUB_ACTIONS": "true"}, False), ({"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "self-hosted"}, False), ({"RUNNER_ENVIRONMENT": "github-hosted"}, False), ({"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted"}, True)):
            self.assertIs(proof["nobodys"](env), right, env)
        text = (ROOT / "tests/mac/prove.py").read_text(encoding="utf-8")
        body = text[text.index("def main():"):]
        self.assertLess(body.index("if not nobodys(os.environ):"), body.index("try:"))     # before anything is done

if __name__ == "__main__":
    unittest.main()
