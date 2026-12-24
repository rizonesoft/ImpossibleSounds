#!/usr/bin/env python3
"""The schemes for Windows, proven on a Windows whose account is nobody's: GitHub's.

    python tests/windows/prove.py                      the ZIP of this commit
    python tests/windows/prove.py --archive <file>     another one, such as that of a public release

It changes the sounds of the account, so it starts nowhere else. Everything runs without the rights of an administrator:
the commands of docs/windows.md, the sound window of Windows and the player of Windows. What cannot run is a failure.
"""
import argparse
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHELLS = ("powershell.exe", "pwsh.exe")
SETS = {"four-notes": ("ImpossibleFourNotes", "Impossible Sounds: Four notes"), "endless-rise": ("ImpossibleEndlessRise", "Impossible Sounds: The endless rise"), "silk": ("ImpossibleSilk", "Impossible Sounds: Silk")}
SCHEMES = "AppEvents\\Schemes"
DOWN = Path.home() / "Downloads"


class Wrong(Exception):
    pass


def nobodys(env):
    """Is this a computer of GitHub, made for this run and thrown away after it?"""
    return env.get("GITHUB_ACTIONS") == "true" and env.get("RUNNER_ENVIRONMENT") == "github-hosted"


def sure(right, said):
    if not right:
        raise Wrong(said)


def normal(what, text, seconds=120, shell="powershell.exe"):
    """Runs PowerShell text as a normal user and gives back what it said."""
    from unelevated import run
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as place:
        script, log = Path(place) / "step.ps1", Path(place) / "said.txt"
        script.write_text("$ErrorActionPreference = 'Stop'\n" + text, encoding="ascii")
        code = run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)], place, log, seconds)
        said = log.read_text(encoding="utf-8", errors="replace")
    sure(code == 0, f"{what}: {'it does not end' if code is None else f'it ends with {code}'}\n{said[-5000:]}")
    return said


def whole(key="AppEvents"):
    """{path of each key: {name of each value: (its kind, its value)}}"""
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as opened:
        below, values, _ = winreg.QueryInfoKey(opened)
        found = {key: {n: (kind, v) for n, v, kind in (winreg.EnumValue(opened, i) for i in range(values))}}
        names = [winreg.EnumKey(opened, i) for i in range(below)]
    for name in names:
        found |= whole(f"{key}\\{name}")
    return found


def differ(have, want):
    return [f"{k}: {have.get(k)}, it was {want.get(k)}" for k in sorted(have.keys() | want.keys()) if have.get(k) != want.get(k)]


def wanted():
    """{event of Windows: its sound, "" when it stays silent}, worked out from events.json alone."""
    listed, want = json.loads((ROOT / "manifest.json").read_bytes()), {}
    for row in json.loads((ROOT / "events.json").read_bytes())["events"]:
        if "left" not in row and ("silent" in row or row["sound"] in listed["events"]):
            want |= {name.replace("/", "\\"): "" if "silent" in row or row["sound"] == "click" else row["sound"] for name in row["windows"]}
    return want


def hidden():
    """The events that the sound window of Windows does not show, and so does not change: Windows marks them itself."""
    found = {k.rpartition("\\")[2] for k, values in whole("AppEvents\\EventLabels").items() if (values.get("ExcludeFromCPL") or (0, 0))[1] == 1}
    ours = {event.rpartition("\\")[2] for event, sound in wanted().items() if sound} & found
    sure(ours == {"WindowsLogon", "WindowsLogoff", "SystemExit", *(f"Notification.Looping.Alarm{n}" for n in ("", *range(2, 11)))}, f"the page says that signing in and out and the alarms are not in the window, and Windows hides {sorted(ours)}")
    return found


def heard(now, before, chosen, home, window=None):
    """The sounds that are named; refused when an event has another one than it should, or lost what the person had.
    After a choice in the window of Windows, the events that it hides still have the set from before: window."""
    want, named, kept = wanted(), set(), hidden() if window else set()
    text = lambda values: (values.get("") or (None, ""))[1]
    if window:     # it writes the names of folders out, where a person's value has %SystemRoot%
        plain, text = text, lambda values: os.path.expandvars(plain(values))
    sure(text(now[SCHEMES]) == SETS[chosen][0], f"the scheme is {text(now[SCHEMES])}")
    for event in sorted({"\\".join(k.removeprefix(SCHEMES + "\\Apps\\").split("\\")[:2]) for k in before if k.startswith(SCHEMES + "\\Apps\\") and k.count("\\") > 3}):     # also one that nobody ever gave a value
        path = f"{SCHEMES}\\Apps\\{event}\\.Current"
        there = text(now.get(path, {}))
        right = text(before.get(path, {})) if event not in want else f"{home}\\sounds\\{window if event.rpartition(chr(92))[2] in kept else chosen}\\{want[event]}.wav" if want[event] else ""
        sure(there == right, f"{event} plays {there!r} and not {right!r}")
        named |= {right} if want.get(event) else set()
    sure(len(named) > 8, f"only {len(named)} sounds are named")
    return named


PLAYER = """Add-Type -Namespace Win -Name Sound -MemberDefinition '[DllImport("winmm.dll", CharSet = CharSet.Unicode)] public static extern bool PlaySoundW(string name, IntPtr from, uint how); [DllImport("winmm.dll")] public static extern uint waveOutGetNumDevs();'
if ([Win.Sound]::waveOutGetNumDevs() -lt 1) { throw 'this Windows has no sound card' }
foreach ($file in (Get-Content -LiteralPath '%s')) {
    $clock = [Diagnostics.Stopwatch]::StartNew()
    if (-not [Win.Sound]::PlaySoundW($file, [IntPtr]::Zero, 0x20002)) { throw "Windows does not play $file" }
    '{0}|{1}' -f $clock.Elapsed.TotalSeconds.ToString([Globalization.CultureInfo]::InvariantCulture), $file
}
"""


def play(files):
    """The player of Windows opens each file and plays it to its end."""
    with tempfile.TemporaryDirectory() as place:
        listed = Path(place) / "files.txt"
        listed.write_text("\n".join(sorted(files)), encoding="utf-8")
        lines = [line.split("|") for line in normal("the player", PLAYER % listed, 240).splitlines() if "|" in line]
    sure({f for _, f in lines} == set(files), f"{len(lines)} of {len(files)} were played")
    for seconds, file in lines:
        long = (Path(file).stat().st_size - 44) / 192000
        sure(float(seconds) > long * .8, f"{file} is {long:.2f} s long and was over after {seconds} s")
    return len(lines)


def person():
    """Sounds that somebody has chosen before: a call, a mail, and one with and one without a sound in another program."""
    import winreg
    chime = r"%SystemRoot%\media\chimes.wav"
    for event, value, kind in ((r".Default\Notification.Looping.Call", chime, winreg.REG_EXPAND_SZ), (r".Default\Notification.Mail", r"C:\Windows\media\tada.wav", winreg.REG_SZ),
                               (r"Other Program\Ready", chime, winreg.REG_EXPAND_SZ), (r"Other Program\Empty", "", winreg.REG_SZ)):
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{SCHEMES}\Apps\{event}\.Current") as key:
            winreg.SetValueEx(key, "", 0, kind, value)


def steps():
    found = dict(re.findall(r"<!-- run:([a-z-]+) -->\n```\n(.*?)```", (ROOT / "docs/windows.md").read_text(encoding="utf-8"), re.S))
    sure(list(found) == ["unpack", "install", "folder", "remove"], f"the page has the steps {list(found)}")
    return found


ENDED = "\nif ($LASTEXITCODE) { throw \"the script ends with $LASTEXITCODE\" }\n"
POLICY = "(Get-ExecutionPolicy -List | Out-String)"
BEGIN = """if (([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'this is an administrator' }
if ($PSVersionTable.PSVersion.Major -eq 5) { $env:PSModulePath = [Environment]::GetEnvironmentVariable('PSModulePath', 'Machine') }
"""


def proof(shell, called, content):
    person()
    guide, before = steps(), whole()
    for old in DOWN.glob("impossible-sounds-windows-*.zip"):
        old.unlink()
    (DOWN / called).write_bytes(content)
    with open(f"{DOWN / called}:Zone.Identifier", "w", encoding="ascii") as mark:
        mark.write("[ZoneTransfer]\nZoneId=3\n")
    text = f"{BEGIN}$was = {POLICY}\n" + guide["unpack"] + guide["install"] + ENDED + guide["folder"].replace("explorer ", "$found = ")
    text += "if (@($found).Count -ne 1 -or -not (Test-Path (Join-Path $found.FullName 'silk\\click.wav'))) { throw 'the guide opens no folder with a click' }\n"
    text += "'folder|' + $found.Parent.FullName\n'here|' + (Get-Location).Path\n" + f"if ($was -ne {POLICY}) {{ throw 'the lasting policy is another one' }}\n"
    said = dict(line.split("|") for line in normal("the guide", text, shell=shell).splitlines() if line.startswith(("folder|", "here|")))
    home, here = said["folder"], said["here"]
    named = heard(whole(), before, "four-notes", home)
    print(f"  the guide puts four-notes in, as a normal user: {len(named)} sounds are named", flush=True)
    script = f"cd '{here}'\n{shell.removesuffix('.exe')} -NoProfile -ExecutionPolicy Bypass -File install.ps1 "
    for one in ("silk", "endless-rise"):
        normal("the script", script + f"-Set {one}" + ENDED, shell=shell)
        named |= heard(whole(), before, one, home)

    def out(window):
        """The way out of the guide. Where the window of Windows was used, it has written names of folders out by itself."""
        normal("the guide, out again", f"cd '{here}'\n" + guide["remove"] + ENDED, shell=shell)
        after = whole()
        if window:     # only this: what an event plays, with %SystemRoot% in it, may now be the text that it stands for, because the window writes it so
            import winreg
            for key, values in before.items():
                for name, (kind, value) in values.items():
                    if key.startswith(SCHEMES + "\\Apps\\") and key.endswith("\\.Current") and name == "" and kind == winreg.REG_EXPAND_SZ and after.get(key, {}).get(name) == (winreg.REG_SZ, os.path.expandvars(value)):
                        after[key][name] = (kind, value)
        left = differ(after, before)
        sure(not left, "this is not what it was:\n" + "\n".join(left[:12]))
        sure(not Path(home).parent.exists(), "the folder is still there")
    out(window=False)
    print("  out again: every key and value is what it was, and the folder is gone", flush=True)
    normal("the script", script + "-Set endless-rise" + ENDED, shell=shell)
    for one in ("four-notes", "silk", "endless-rise"):
        print("  " + normal(f"the window, {one}", f"& '{HERE / 'window.ps1'}' -Name '{SETS[one][1]}'\nif ($LASTEXITCODE) {{ exit 1 }}").strip(), flush=True)
        heard(whole(), before, one, home, window="endless-rise")     # the last one that the script chose
    print(f"  {play(named)} files are played to their end", flush=True)
    out(window=True)
    print("  out again after the window: every event plays what it played, and the folder is gone", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    parser.add_argument("--archive", type=Path)
    said = parser.parse_args()
    if not nobodys(os.environ):
        print("prove: this changes the sounds of the account, so it runs on GitHub's Windows and nowhere else", file=sys.stderr)
        return 1
    sys.path[:0] = [str(HERE), str(ROOT / "tools")]
    if said.archive:
        called, content = said.archive.name, said.archive.read_bytes()
    else:
        import windows_scheme
        called, content = windows_scheme.packed()
    print(f"{platform.platform()} {platform.machine()}, {called}")
    DOWN.mkdir(exist_ok=True)
    try:
        for shell in SHELLS:
            began = time.monotonic()
            print(shell, flush=True)
            proof(shell, called, content)
            print(f"  {time.monotonic() - began:.0f} s", flush=True)
            subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", str(DOWN / "sounds-for-windows")], check=True)
    except (Wrong, OSError, KeyError, subprocess.SubprocessError) as error:
        print(f"FAILED: {error}")
        return 1
    print("proven")
    return 0


if __name__ == "__main__":
    sys.exit(main())
