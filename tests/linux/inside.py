"""Runs in the container, for prove.py: installs from the archive as the guide says and hears what the desktops play."""
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME, GIVEN, SCHEMA = Path.home(), Path("/given"), "org.gnome.desktop.sound"
SETS = ("four-notes", "endless-rise", "silk")
ARCHIVE = next(GIVEN.glob("*.tar.gz"))
PLACE = HOME / ".local/share/sounds"
FREEDESKTOP = Path("/usr/share/sounds/freedesktop/stereo")
os.environ |= {"CANBERRA_DRIVER": "alsa", "DISPLAY": ":9", "LC_ALL": "C.UTF-8", "QT_QPA_PLATFORM": "xcb", "LIBGL_ALWAYS_SOFTWARE": "1", "NO_AT_BRIDGE": "1"}
# What is played goes into the file that the program is given, sample for sample.
ALSA = '''pcm.!default { type file slave.pcm "null" format "raw" file { @func getenv vars [ HEARD ] default "/dev/null" } }
ctl.!default { type null }
'''
BUTTON = '''
import gi, sys; gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib
w = Gtk.Window(); b = Gtk.Button(label="x"); w.add(b); w.set_default_size(300, 300)
b.connect("clicked", lambda _: (print("clicked", flush=True), GLib.timeout_add(1500, Gtk.main_quit)))
w.show_all(); GLib.timeout_add(1500, lambda: print("ready", flush=True)); GLib.timeout_add(20000, Gtk.main_quit); Gtk.main()
'''
faults = []


def need(right, what):
    if not right:
        faults.append(what)
        print("FAIL", what, flush=True)


def run(*command, heard=None, seconds=30, check=False):
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True, timeout=seconds, env=os.environ | {"HEARD": str(heard or "/dev/null")})
    if check and done.returncode:
        raise SystemExit(f"{command}: {done.returncode} {done.stdout} {done.stderr}")
    return done


def samples(path):
    raw = path.read_bytes()
    assert struct.unpack_from("<HHIIHH", raw, 20) == (1, 2, 48000, 192000, 4, 16) and raw[36:40] == b"data", path
    return raw[44:]


def same(got, want):
    """Is it this sound, with nothing but silence behind it?"""
    return len(want) > 5000 and got[:len(want)] == want and not any(got[len(want):])


def play(name, theme=None):
    """(what canberra-gtk-play said, what it played); without a theme it is the one of the settings."""
    with tempfile.TemporaryDirectory() as place:
        heard = Path(place) / "heard"
        done = run("canberra-gtk-play", "-i", name, *([f"--property=canberra.xdg-theme.name={theme}"] if theme else []), heard=heard)
        return (done.stdout + done.stderr).strip(), heard.read_bytes() if heard.exists() else b""


def tree():
    return {str(p.relative_to(HOME)): p.read_bytes() if p.is_file() else None for p in sorted(HOME.rglob("*")) if not {"dconf", ".cache"} & set(p.relative_to(HOME).parts)}


def settings():
    return run("dconf", "dump", "/").stdout, run("gsettings", "get", SCHEMA, "theme-name").stdout


class Session:
    """A new session, as after signing in: its own bus, and the service that hands the settings of GNOME to programs."""
    def __enter__(self):
        said = subprocess.run(["dbus-daemon", "--session", "--fork", "--print-address=1", "--print-pid=1"], capture_output=True, text=True, check=True).stdout.split()
        os.environ["DBUS_SESSION_BUS_ADDRESS"], self.bus = said[0], int(said[1])
        service = next(p for pattern in ("libexec/gsd-xsettings", "lib/*/gsd-xsettings") for p in Path("/usr").glob(pattern))
        self.service = subprocess.Popen([service], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(2)
        need(self.service.poll() is None, "the settings service of GNOME does not run")
        return self

    def __exit__(self, *_):
        self.service.kill()
        self.service.wait()
        os.kill(self.bus, 15)


def click():
    """What a GTK button plays when it is pressed."""
    with tempfile.TemporaryDirectory() as place:
        heard = Path(place) / "heard"
        program = subprocess.Popen([sys.executable, "-c", BUTTON], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=os.environ | {"HEARD": str(heard)})
        ready = program.stdout.readline().strip()
        run("xdotool", "mousemove", 100, 100, "click", 1, check=True)
        clicked = program.stdout.readline().strip()
        program.wait(30)
        need((ready, clicked) == ("ready", "clicked"), f"the button was not pressed: {ready} {clicked}")
        return heard.read_bytes() if heard.exists() else b""


def dialog():
    """What the error window of KDE plays."""
    with tempfile.TemporaryDirectory() as place:
        heard = Path(place) / "heard"
        window = subprocess.Popen(["kdialog", "--error", "x"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=os.environ | {"HEARD": str(heard)})
        time.sleep(5)
        need(window.poll() is None, "the window of KDE is not there")
        window.kill()
        window.wait()
        return heard.read_bytes() if heard.exists() else b""


def names():
    """Every name of every set, with the sound that events.json gives it."""
    rows, jobs = json.loads((GIVEN / "events.json").read_bytes())["events"], []
    for s in SETS:
        by = {}
        for row in rows:
            for name in row["linux"]:
                jobs.append((s, name, "left" if "left" in row else row.get("sound")))
                if "sound" in row:
                    by.setdefault(row["sound"], set()).add(samples(PLACE / f"impossible-{s}/stereo/{name}.wav"))
        need(all(len(v) == 1 for v in by.values()) and len(set().union(*by.values())) == len(by), f"{s}: names of one sound differ, or two sounds are the same")
    theirs = {name: play(name, "freedesktop") for name in sorted({name for _, name, sound in jobs if sound == "left"})}
    need(sum(len(heard) > 5000 for _, heard in theirs.values()) > 5, "the theme of freedesktop plays next to nothing, so it proves nothing")
    with ThreadPoolExecutor(2) as many:
        for (s, name, sound), (said, heard) in zip(jobs, many.map(lambda j: play(j[1], f"impossible-{j[0]}"), jobs)):
            if sound == "left":
                file = any((FREEDESKTOP / f"{name}{end}").exists() for end in (".oga", ".ogg", ".wav"))
                need("Sound disabled" not in said and (said, heard) == theirs[name] and (not file or len(heard) > 5000),
                     f"{s}: {name} is left to the system, which answers {theirs[name][0]!r} with {len(theirs[name][1])} bytes, and here answers {said!r} with {len(heard)}")
            elif sound:
                need(same(heard, samples(PLACE / f"impossible-{s}/stereo/{name}.wav")), f"{s}: {name} plays {len(heard)} bytes that are not its file: {said}")
            else:
                need("Sound disabled" in said and not heard, f"{s}: {name} has no sound on purpose, and answers {said!r} with {len(heard)} bytes")
    left = sum(j[2] == "left" for j in jobs)
    played = sum(bool(j[2]) for j in jobs) - left
    need(played > 100 and left > 20, f"only {played} names were played and {left} left")
    print(f"{played} names play the sound of their set, {left} are left to the system, {len(jobs) - played - left} are silent on purpose")


def others():
    """What is not ours, and what libcanberra cannot read."""
    (HOME / "check").mkdir()
    want = HOME / "check/want"
    run("canberra-gtk-play", "-f", FREEDESKTOP / "bell.oga", heard=want)
    theme = PLACE / "impossible-silk"
    need(not (theme / "stereo/bell.wav").exists(), "bell is one of our names now: take another for this test")
    said, heard = play("bell", "impossible-silk")
    need(len(heard) > 5000 and heard == want.read_bytes(), f"a name that we have not does not play the file of freedesktop: {said} {len(heard)}")
    file = theme / "stereo/desktop-login.wav"
    old = file.read_bytes()
    wide = b"".join(b"\0" + old[i:i + 2] for i in range(44, 44 + 96000, 2))
    file.write_bytes(b"RIFF" + struct.pack("<I", 36 + len(wide)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 2, 48000, 288000, 6, 24) + b"data" + struct.pack("<I", len(wide)) + wide)
    said, heard = play("desktop-login", "impossible-silk")
    need("Operation not supported" in said and not heard, f"a file of 24 bits answers {said!r} with {len(heard)} bytes")
    file.write_bytes(old)
    want.unlink()
    want.parent.rmdir()
    print("a name that we have not plays the file of freedesktop, and a file of 24 bits is refused")


def guide():
    """The commands of docs/linux.md, one block after the other, with their headings."""
    page = (GIVEN / "linux.md").read_text(encoding="utf-8")
    return [(m[1], m[2]) for m in re.finditer(r"<!-- run:([a-z-]+) -->\n```\n(.*?)```", page, re.S)]


def main():
    steps = dict(guide())
    need(list(steps) == ["unpack", "install", "events-on", "click-on", "remove"], f"the guide has the commands {list(steps)}")
    (HOME / ".asoundrc").write_text(ALSA)
    screen = subprocess.Popen(["Xvfb", ":9", "-noreset"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)     # without -noreset the screen starts anew when its last program ends, and refuses one that comes at that moment
    downloads = HOME / "Downloads"
    downloads.mkdir()
    (downloads / ARCHIVE.name).write_bytes(ARCHIVE.read_bytes())

    def do(step, change=lambda text: text):
        done = run("sh", "-euc", 'cd "$HOME/Downloads"\n' + (steps["unpack"].split("\n", 1)[1] if step == "unpack" else f"cd impossible-sounds-linux-*/\n{change(steps[step])}"), seconds=120)
        need(not done.returncode, f"{step}: {done.returncode} {done.stdout} {done.stderr}")
        return done.stdout

    need(steps["unpack"].startswith("cd ~/Downloads\n"), "the guide does not begin in the downloads")
    do("unpack")
    with Session():     # a desktop that somebody uses: GNOME has its store of settings, and with it the folder .config
        run("gsettings", "set", "org.gnome.desktop.interface", "clock-show-date", "false", check=True)
        time.sleep(1)
        asked, before = settings(), tree()
    need(".config" in before, "GNOME did not store a setting")
    for s in SETS:
        with Session():
            need(f"Chosen: {s}" in do("install", lambda text: text.replace("four-notes", s)), f"{s} was not chosen")
        with Session():     # signed in again
            need(run("gsettings", "get", SCHEMA, "theme-name").stdout.strip() == f"'impossible-{s}'", f"GNOME does not have {s} in a new session")
            need(f"Theme=impossible-{s}\n" in (HOME / ".config/kdeglobals").read_text(), f"KDE does not have {s}")
            mine = lambda name: samples(PLACE / f"impossible-{s}/stereo/{name}.wav")
            need(same(play("dialog-question")[1], mine("dialog-question")), f"a GTK program does not play {s}")
            need(same(dialog(), mine("dialog-error")), f"KDE does not play {s}")
            need(not click(), f"{s}: a button clicks before anybody asked for it")
            run("sh", "-euc", steps["click-on"], check=True)
            time.sleep(1)
            need(same(click(), mine("button-pressed")), f"{s}: a button does not click when the person asked for it")
            run("gsettings", "reset", SCHEMA, "input-feedback-sounds", check=True)
            run("gsettings", "set", SCHEMA, "event-sounds", "false", check=True)
            kde = HOME / ".config/kdeglobals"
            old = kde.read_text()
            kde.write_text(old.replace("[Sounds]\n", "[Sounds]\nEnable=false\n"))
            time.sleep(1)
            said, heard = play("dialog-question")
            need("Sound disabled" in said and not heard, f"{s}: GNOME has event sounds off, and answers {said!r} with {len(heard)} bytes")
            need(not dialog(), f"{s}: KDE plays although its sounds are off")
            told = do("install", lambda text: text.replace("four-notes", s))
            need(steps["events-on"].strip() in told and "KDE has its notification sounds switched off" in told, f"the installer does not say that sounds are off: {told}")
            run("sh", "-euc", steps["events-on"], check=True)
            kde.write_text(old)
            time.sleep(1)
            need(same(play("dialog-question")[1], mine("dialog-question")), f"{s}: event sounds are on again, and nothing plays")
            run("gsettings", "reset", SCHEMA, "event-sounds", check=True)
        print(f"{s}: chosen in GNOME and KDE, heard from both, silent when sounds are off, and clicks only when asked")
        if s == SETS[0]:
            names()
            others()
    with Session():
        do("remove")
        need(settings() == asked, f"the settings of GNOME were {asked}, and are {settings()}")
        default = run("gsettings", "get", SCHEMA, "theme-name").stdout.strip()
        with tempfile.TemporaryDirectory() as place:     # nothing chosen, or the default chosen by hand; with all programs, and with gsettings alone
            usual = os.environ["PATH"]
            for name in ("dconf", "python3"):
                (Path(place) / name).write_text("#!/bin/sh\nexit 1\n")
                (Path(place) / name).chmod(0o755)
            for how, path in (("all programs", usual), ("gsettings alone", f"{place}:{usual}")):
                for by_hand in (False, True):
                    if by_hand:
                        run("gsettings", "set", SCHEMA, "theme-name", default, check=True)
                        time.sleep(1)
                    chosen = settings()
                    need(("theme-name" in chosen[0]) == by_hand, f"{how}: the store of GNOME has {chosen[0]}")
                    os.environ["PATH"] = path
                    need("Chosen: " in do("install"), f"{how}: nothing was chosen")
                    os.environ["PATH"] = usual
                    need("'impossible-" in settings()[1], f"{how}: GNOME has {settings()[1]}")
                    os.environ["PATH"] = path
                    do("remove")
                    os.environ["PATH"] = usual
                    need(settings() == chosen, f"{how}: the settings of GNOME were {chosen}, and are {settings()}")
                    run("gsettings", "reset", SCHEMA, "theme-name", check=True)
                    time.sleep(1)
            need(settings() == asked, "the test has left a setting")
    after = tree()
    need(after == before, f"files differ after the removal: {sorted(k for k in before.keys() | after.keys() if before.get(k, 0) != after.get(k, 0))[:9]}")
    if not faults:
        print("taken out again: files and settings are what they were")
    screen.kill()
    return int(bool(faults))


if __name__ == "__main__":
    sys.exit(main())
