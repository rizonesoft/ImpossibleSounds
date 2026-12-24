#!/usr/bin/env python3
"""The alert sounds for the Mac, proven on a Mac whose account is nobody's: GitHub's.

    python3 tests/mac/prove.py                     the ZIP of this commit
    python3 tests/mac/prove.py --archive <file>    another one, such as that of a public release

It changes the sounds of the account, so it starts nowhere else: the commands of docs/mac.md, the readers and the player
of macOS, and System Settings. What cannot run is a failure.
"""
import argparse
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools"), str(ROOT / "source")]
SOUNDS, DOWN = Path.home() / "Library/Sounds", Path.home() / "Downloads"
ALERT = ("defaults", "read", "-g", "com.apple.sound.beep.sound")


class Wrong(Exception):
    pass


def nobodys(env):
    """Is this a computer of GitHub, made for this run and thrown away after it?"""
    return env.get("GITHUB_ACTIONS") == "true" and env.get("RUNNER_ENVIRONMENT") == "github-hosted"


def sure(right, said):
    if not right:
        raise Wrong(said)


def tell(*words, code=0, seconds=120, **more):
    try:
        done = subprocess.run([str(w) for w in words], capture_output=True, text=True, timeout=seconds, **more)
    except subprocess.TimeoutExpired as late:
        raise Wrong(f"{words[0]} is still at work after {seconds} s: {((late.stdout or b'') + (late.stderr or b'')).decode(errors='replace')[-2500:]}") from None
    sure(code is None or done.returncode == code, f"{words[0]} ends with {done.returncode}: {(done.stdout + done.stderr)[-2500:]}")
    return done.stdout.strip()


def steps():
    found = dict(re.findall(r"<!-- run:([a-z-]+) -->\n```\n(.*?)```", (ROOT / "docs/mac.md").read_text(encoding="utf-8"), re.S))
    sure(list(found) == ["put", "out"], f"the page has the steps {list(found)}")
    return found


def there():
    return {p.name: p.read_bytes() for p in SOUNDS.iterdir()} if SOUNDS.is_dir() else None


def gone():
    """Takes the folder away; macOS has a rule on its own folders that nobody deletes them, which goes first."""
    if SOUNDS.exists():
        tell("chmod", "-N", SOUNDS)
        shutil.rmtree(SOUNDS)


def folder(files):
    """The guide brings all nine into a folder that is not there and into one that is in use, and takes only them out."""
    guide = steps()
    put, out = (lambda code=0: tell("zsh", "-c", guide["put"], code=code)), (lambda: tell("zsh", "-c", guide["out"], code=None))
    gone()
    put()
    sure(there() == files, "the nine are not in the folder that was not there")
    out()
    sure(there() == {}, f"after the way out there is {list(there())}")
    names = sorted(files)
    own = {"My own.aiff": b"mine", names[4]: b"mine too"}
    for name, content in own.items():
        (SOUNDS / name).write_bytes(content)
    put()
    sure(there() == files | own, "a file of the person is gone, or one of ours is missing")
    out()
    sure(there() == own, f"after the way out there is {list(there())}")
    # broken off in the middle of a file: no half of one stands under its name, and the same command brings the rest
    slow = subprocess.Popen(["zsh", "-c", guide["put"].replace("rsync ", "exec rsync --bwlimit=200 ")], start_new_session=True)
    time.sleep(2)
    broken = slow.poll() is None
    if broken:
        os.killpg(slow.pid, signal.SIGKILL)
    slow.wait()
    sure(broken, "the copy was too fast to be broken off")
    half = [n for n, content in there().items() if n in files and n not in own and content != files[n]]
    sure(not half, f"half a file stands under its name: {half}")
    some = len(there())
    put()
    sure({n: c for n, c in there().items() if not n.startswith(".")} == files | own, "the second run does not bring the rest")
    gone()
    put()
    return f"the guide: into no folder, into one in use, broken off with {some} files and finished, and out again"


def readers(files):
    """afinfo knows each file, afconvert gives back its samples, and a wrong file is named."""
    from look import read
    from tests.test_linux import close
    from tests.test_mac import NAMES
    masters = {name: read(str(ROOT / f"sounds/{a_set}/masters/{sound}.wav"))[0] for name, (a_set, sound) in NAMES.items()}

    def wrong(name, content):
        with tempfile.TemporaryDirectory() as place:
            given, made = Path(place) / "one.aiff", Path(place) / "one.wav"
            given.write_bytes(content)
            info = tell("afinfo", given, code=None)
            frames = re.search(r"audio packets: (\d+)", info)
            if not re.search(r"File type ID:\s+AIFF", info) or not re.search(r"Data format:\s+2 ch,\s+48000 Hz.*16-bit", info) or not frames or int(frames[1]) != masters[name].shape[-1]:
                return "afinfo: " + " ".join(info.split())[:300]
            tell("afconvert", "-f", "WAVE", "-d", "LEI16", given, made)
            wav = made.read_bytes()
            at = wav.index(b"data")
            plain = b"RIFF" + (36 + len(wav) - at - 8).to_bytes(4, "little") + b"WAVE" + wav[wav.index(b"fmt "):][:4] + (16).to_bytes(4, "little") + wav[wav.index(b"fmt ") + 8:][:16] + wav[at:]
            return "" if close(plain, masters[name]) else "other samples"
    for name, content in files.items():
        sure(not wrong(name, content), f"{name}: {wrong(name, content)}")
    one, two = "Impossible Silk Message.aiff", "Impossible Silk Error.aiff"
    right = files[one]
    for what, content in (("a changed sample", right[:40000] + bytes([right[40000] ^ 0x20]) + right[40001:]), ("another sound", files[two]), ("no AIFF", b"RIFF" + right[4:])):
        sure(wrong(one, content), f"{what} is not named")
    return "afinfo and afconvert: nine files, each with the samples of its master; three wrong ones are named"


def player(names):
    lines = [line.split("|") for line in tell("osascript", "-l", "JavaScript", HERE / "play.js", *names).splitlines()]
    sure([n for n, _, _ in lines] == names, f"{len(lines)} of {len(names)} were played")
    for name, long, took in lines:
        sure(float(long) > .1 and float(took) > float(long) * .8, f"{name} is {long} s long and was over after {took} s")
    return f"NSSound finds {len(names)} by name and plays each to its end"


def opened_by_alert():
    """The sound file that macOS opens when it gives its alert."""
    watch = subprocess.Popen(["sudo", "script", "-q", "/dev/null", "fs_usage", "-w", "-f", "filesys"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", start_new_session=True)
    try:
        time.sleep(3)
        for _ in range(3):
            tell("osascript", "-e", "beep")
            time.sleep(1.5)
    finally:
        subprocess.run(["sudo", "pkill", "-INT", "-x", "fs_usage"], check=False)
    said = watch.communicate(timeout=30)[0]
    # only the program that gives the alert counts: the search of macOS reads the same files at the same time
    own = [line for line in said.splitlines() if re.search(r"(osascript|systemsoundserverd|coreaudiod)\.\d+\s*$", line) and re.search(r"\sopen(_nocancel|at)?\s", line) and "/Sounds/" in line]
    return {Path(found[1]).name for line in own if (found := re.search(r"\sF=\d+\s.*?(/.*?\.aiff)\s", line))}, "\n".join(own)


def chosen(names):
    said = []
    for name in names:
        said.append(tell("osascript", HERE / "settings.applescript", name, seconds=180))
        sure(Path(tell(*ALERT)) == SOUNDS / f"{name}.aiff", f"the alert of the system is {tell(*ALERT)}")
    tell("killall", "cfprefsd", code=None)
    tell("sudo", "killall", "coreaudiod", code=None)
    tell("killall", "systemsoundserverd", code=None)
    time.sleep(4)
    sure(Path(tell(*ALERT)) == SOUNDS / f"{names[-1]}.aiff", "after a restart of the services the alert is another one")
    files, raw = opened_by_alert()
    sure(f"{names[-1]}.aiff" in files, f"the alert opens {sorted(files)}: " + raw[-2500:])
    (SOUNDS / f"{names[-1]}.aiff").unlink()     # by hand, while it is chosen: the page says that the Mac is then silent
    files, raw = opened_by_alert()
    sure(not files and f"{names[-1]}.aiff" in raw, f"with the chosen file gone the alert opens {sorted(files)}, and the page says none: " + raw[-2500:])
    tell("zsh", "-c", steps()["put"])
    sure(f"{names[-1]}.aiff" in there(), "the file is not back")
    tell("zsh", "-c", steps()["out"], code=None)
    sure(there() == {}, "the way out leaves a file")
    files, raw = opened_by_alert()
    sure(files and not any(f.startswith("Impossible") for f in files), f"without the file the system has no alert: {sorted(files)}: " + raw[-2500:])
    return "\n".join([*said, f"the alert plays {names[-1]}, also after a restart of the services; taken out by the guide while it was chosen, the Mac plays its own again: {', '.join(sorted(files))}"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    parser.add_argument("--archive", type=Path)
    said = parser.parse_args()
    if not nobodys(os.environ):
        print("prove: this changes the sounds of the account, so it runs on GitHub's Mac and nowhere else", file=sys.stderr)
        return 1
    from tests.test_mac import NAME, ZIP, wrong
    called, content = (said.archive.name, said.archive.read_bytes()) if said.archive else (NAME, ZIP)
    print(f"macOS {platform.mac_ver()[0]} {platform.machine()}, {called}")
    try:
        sure(not wrong(content), "; ".join(wrong(content)))
        DOWN.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory() as place:
            (Path(place) / called).write_bytes(content)
            with zipfile.ZipFile(Path(place) / called) as opened:
                files = {Path(n).name: opened.read(n) for n in opened.namelist() if n.endswith(".aiff")}
            tell("ditto", "-x", "-k", Path(place) / called, DOWN)
        names = [n.removesuffix(".aiff") for n in sorted(files)]
        for part in (lambda: folder(files), lambda: readers(files), lambda: player(names), lambda: chosen(["Impossible Four Notes Error", "Impossible Silk Message"])):
            began = time.monotonic()
            print(part(), f"({time.monotonic() - began:.0f} s)", flush=True)
    except (Wrong, OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"FAILED: {error}")
        return 1
    print("proven")
    return 0


if __name__ == "__main__":
    sys.exit(main())
