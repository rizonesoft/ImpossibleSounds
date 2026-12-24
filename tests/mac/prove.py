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
HALF = Path.home() / "Library/Caches/co.impossibleos.sounds"     # where the page puts a copy that is not finished
ALERT = ("defaults", "read", "-g", "com.apple.sound.beep.sound")


class Wrong(Exception):
    pass


def nobodys(env):
    """Is this a computer of GitHub, made for this run and thrown away after it?"""
    return env.get("GITHUB_ACTIONS") == "true" and env.get("RUNNER_ENVIRONMENT") == "github-hosted"


def sure(right, said):
    if not right:
        raise Wrong(said)


def end(run):
    """Ends a program and all that it started, also what runs as root, and gives what it still said."""
    subprocess.run(["sudo", "-n", "kill", "-KILL", f"-{run.pid}"], capture_output=True, timeout=20)
    out, told = run.communicate(timeout=20)
    return out, told or ""


def tell(*words, code=0, seconds=120, failed=False, **more):
    run = subprocess.Popen([str(w) for w in words], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", start_new_session=True, **more)
    try:
        out, told = run.communicate(timeout=seconds)
    except BaseException as late:     # with everything that it started
        out, told = end(run)
        if isinstance(late, subprocess.TimeoutExpired):
            raise Wrong(f"{words[0]} is still at work after {seconds} s: {(out + told)[-2500:]}") from None
        raise
    sure(code is None or run.returncode == code, f"{words[0]} ends with {run.returncode}: {(out + told)[-2500:]}")
    return run.returncode != 0 if failed else out.strip()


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
    # broken off in the middle of a file, and between two that are moved: no half of one is among the sounds, and the same command brings the rest
    copy, move, half = 'cp "$newest"/Impossible*.aiff "$half"/', 'mv -n "$half"/*.aiff', HALF / names[2]
    sure(guide["put"].count(copy) == 1 and guide["put"].count(move) == 1, "the page copies in another way")
    stop = "kill -KILL $$"
    tell("zsh", "-c", guide["put"].replace(copy, f'head -c 5000 "$newest"/"{names[2]}" > "$half"/"{names[2]}"; {stop}; ' + copy), code=-signal.SIGKILL)
    sure(half.stat().st_size == 5000 and there() == own, "a copy that breaks off leaves something among the sounds")
    tell("zsh", "-c", guide["put"].replace(move, f'mv -n "$half"/"{names[2]}" ~/Library/Sounds/; {stop}; ' + move), code=-signal.SIGKILL)
    sure(there() == own | {names[2]: files[names[2]]}, "a move that breaks off leaves something else among the sounds")
    out()
    sure(there() == own and not HALF.exists(), f"after a copy that broke off and the way out there is {sorted(there())}")
    # a copy that cannot be finished says so, and a hidden file of the person stays all the way
    own[f".{names[0]}.backup"] = b"mine as well"
    (SOUNDS / f".{names[0]}.backup").write_bytes(b"mine as well")
    broken = tell("zsh", "-c", guide["put"].replace(copy, "ulimit -f 100; trap '' XFSZ; " + copy), code=None, failed=True)
    sure(broken and there() == own, "a copy without room does not end as a failure, or leaves something")
    SOUNDS.chmod(0o500)
    broken = tell("zsh", "-c", guide["put"], code=None, failed=True)
    SOUNDS.chmod(0o700)
    sure(broken and there() == own, "a folder that may not be written does not end as a failure")
    put()
    sure(there() == files | own and not HALF.exists(), "the second run does not bring the rest")
    out()
    sure(there() == own, f"after the way out there is {sorted(there())}")
    gone()
    put()
    return "the guide: into no folder, into one in use, broken off twice, without room, without the right to write, finished, and out again to what was there"


def readers(files):
    """afinfo knows each file, afconvert gives back its samples, and a wrong file is named."""
    from look import read
    from linux_theme import sixteen
    from tests.test_linux import close
    from tests.test_mac import NAMES
    small = {name: sixteen((ROOT / f"sounds/{a_set}/masters/{sound}.wav").read_bytes()) for name, (a_set, sound) in NAMES.items()}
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
            return "" if plain[44:] == small[name][44:] and close(plain, masters[name]) else "other samples"
    for name, content in files.items():
        said = wrong(name, content)
        sure(not said, f"{name}: {said}")
    one, two = "Impossible Silk Message.aiff", "Impossible Silk Error.aiff"
    right = files[one]
    sure(wrong(one, files[two]) and wrong(two, right), "two sounds that changed places are not named")
    for what, content in (("a changed sample", right[:40001] + bytes([right[40001] ^ 1]) + right[40002:]), ("no AIFF", b"RIFF" + right[4:])):
        sure(wrong(one, content), f"{what} is not named")
    return "afinfo and afconvert: nine files, each with the samples of its master; three wrong ones are named"


def player(names):
    lines = [line.split("|") for line in tell("osascript", "-l", "JavaScript", HERE / "play.js", *names).splitlines()]
    sure([line[0] for line in lines] == names, f"{len(lines)} of {len(names)} were played")
    for name, long, took, ended in lines:
        sure(float(long) > .1 and ended == "true" and float(long) * .8 < float(took) < float(long) + 3, f"{name} is {long} s long, was over after {took} s, and the system says of its end: {ended}")
    return f"NSSound finds {len(names)} by name and plays each to its end"


def opened_by_alert():
    """The sound file that macOS opens when it gives its alert."""
    watch = subprocess.Popen(["sudo", "script", "-q", "/dev/null", "fs_usage", "-w", "-f", "filesys"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", start_new_session=True)
    try:
        time.sleep(3)
        for _ in range(3):
            tell("osascript", "-e", "beep")
            time.sleep(1.5)
        subprocess.run(["sudo", "pkill", "-INT", "-x", "fs_usage"], check=False, timeout=20)
        said = watch.communicate(timeout=30)[0]
    finally:
        if watch.poll() is None:
            end(watch)
    # only the program that gives the alert counts: the search of macOS reads the same files at the same time
    own = [line for line in said.splitlines() if re.search(r"(osascript|systemsoundserverd|coreaudiod)\.\d+\s*$", line) and re.search(r"\sopen(_nocancel|at)?\s", line) and "/Sounds/" in line]
    return {Path(found[1]).name for line in own if (found := re.search(r"\sF=\d+\s.*?(/.*?\.aiff)\s", line))}, "\n".join(own)


SERVICES = {"cfprefsd": (), "coreaudiod": ("sudo",), "systemsoundserverd": ("sudo",)}     # who keeps the choice, and who plays


def running(name):
    """The numbers of the program, of root or of this person; ps gives its whole path, pgrep only 16 letters of a name."""
    rows = [line.split(None, 2) for line in tell("ps", "-axo", "pid=,uid=,comm=").splitlines()]
    return {pid for pid, uid, path in rows if Path(path).name == name and (SERVICES[name] or uid == str(os.getuid()))}


def chosen(names):
    said = []
    for name in names:
        said.append(tell("osascript", HERE / "settings.applescript", name, seconds=180))
        sure(Path(tell(*ALERT)) == SOUNDS / f"{name}.aiff", f"the alert of the system is {tell(*ALERT)}")
    tell("osascript", "-e", "beep")     # each of them is at work now
    old = {name: running(name) for name in SERVICES}
    for name, by in SERVICES.items():
        sure(old[name], f"{name} is not at work; of sound there is: " + ", ".join(sorted(line for line in tell("ps", "-axo", "uid=,comm=").splitlines() if re.search("sound|audio|prefs", line, re.I))))
        tell(*by, "kill", "-KILL", *sorted(old[name]))
    time.sleep(4)
    sure(Path(tell(*ALERT)) == SOUNDS / f"{names[-1]}.aiff", "after a restart of the services the alert is another one")
    files, raw = opened_by_alert()
    sure(f"{names[-1]}.aiff" in files, f"the alert opens {sorted(files)}: " + raw[-2500:])
    for name in SERVICES:
        sure(running(name) and not running(name) & old[name], f"{name} was not started again: {old[name]}, now {running(name)}")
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
    asked = parser.parse_args()
    if not nobodys(os.environ):
        print("prove: this changes the sounds of the account, so it runs on GitHub's Mac and nowhere else", file=sys.stderr)
        return 1
    from tests.test_mac import NAME, ZIP, wrong
    called, content = (asked.archive.name, asked.archive.read_bytes()) if asked.archive else (NAME, ZIP)
    print(f"macOS {platform.mac_ver()[0]} {platform.machine()}, {called}")
    try:
        said = wrong(content)
        sure(not said, "; ".join(said))
        DOWN.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory() as place:
            (Path(place) / called).write_bytes(content)
            with zipfile.ZipFile(Path(place) / called) as opened:
                files = {Path(n).name: opened.read(n) for n in opened.namelist() if n.endswith(".aiff")}
            tell("ditto", "-x", "-k", Path(place) / called, DOWN)
        old = DOWN / "impossible-sounds-mac-1.2.9"     # an older download beside it: the guide takes the newer one
        old.mkdir()
        (old / "Impossible Old.aiff").write_bytes(b"old")
        names = [n.removesuffix(".aiff") for n in sorted(files)]
        for part in (lambda: folder(files), lambda: readers(files), lambda: player(names), lambda: chosen(names)):
            began = time.monotonic()
            print(part(), f"({time.monotonic() - began:.0f} s)", flush=True)
    except (Wrong, OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"FAILED: {error}")
        return 1
    print("proven")
    return 0


if __name__ == "__main__":
    sys.exit(main())
