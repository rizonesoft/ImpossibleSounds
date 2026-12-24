#!/usr/bin/env python3
"""Reads the names of the events of Windows and of the freedesktop specification anew: python3 tests/names/read.py

Needs Windows (from WSL, reg.exe) and the network. A new Windows may have other events: then the digests in
tests/test_events.py and the rows of events.json change with these lists. Nothing is written unless both lists were
read, each with the names that every version has had.
"""
import datetime
import html
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "source"))
import whole     # noqa: E402

PAGE = "https://specifications.freedesktop.org/sound-naming-spec/latest/"
BUILD = ("reg.exe", "query", r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion", "/v", "CurrentBuild")
EVENTS = ("reg.exe", "query", r"HKCU\AppEvents\Schemes\Apps", "/s", "/k", "/f", "*")


def run(words):
    return subprocess.run(words, capture_output=True, check=True, cwd="/mnt/c").stdout.decode(errors="replace").replace("\r", "")


def fetch(address):
    with urllib.request.urlopen(address, timeout=60) as answer:
        return answer.read().decode()


def windows():
    build = re.search(r"CurrentBuild\s+REG_SZ\s+(\d+)", run(BUILD))
    names = sorted({"/".join(m) for m in re.findall(r"(?m)^HKEY_CURRENT_USER\\AppEvents\\Schemes\\Apps\\(\.Default|Explorer|sapisvr)\\([^\\\n]+)", run(EVENTS))})
    return "Windows 11, build", build, names, " ".join(EVENTS) + ", the programs .Default, Explorer and sapisvr", 60, {".Default/.Default", ".Default/WindowsLogon", "Explorer/EmptyRecycleBin", "sapisvr/PanelSound"}


def freedesktop():
    page = fetch(PAGE)
    cells = [re.findall(r"<td[^>]*>(.*?)</td>", row, re.S) for row in re.findall(r"<tr>(.*?)</tr>", page, re.S)]
    names = [html.unescape(re.sub(r"<[^>]+>", "", c[0])).strip() for c in cells if len(c) == 2]
    version = re.search(r"Version\s+(\d+\.\d+)\b", re.sub(r"<[^>]+>|Version:", " ", page))
    return "freedesktop sound naming specification", version, names, f"the first cell of each table row with two cells of {PAGE}", 100, {"network-connectivity-lost", "desktop-login", "window-close", "game-computer-move"}


def main():
    files = {}
    for file, read in (("windows-11.txt", windows), ("freedesktop-{}.txt", freedesktop)):
        what, version, names, how, least, always = read()
        if not version or len(names) < least or len(set(names)) != len(names) or not always <= set(names) or not all(re.fullmatch(r"[A-Za-z0-9./-]+", n) for n in names):
            print(f"{what}: the answer has {len(names)} names and is not whole; nothing was written", file=sys.stderr)
            return 1
        files[file.format(version[1])] = f"# {what} {version[1]}, read {datetime.date.today().isoformat()} by tests/names/read.py: {how}\n" + "".join(f"{n}\n" for n in names)
    for file, text in files.items():
        whole.write(HERE / file, text)
        print(file, text.count("\n") - 1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
