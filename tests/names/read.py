#!/usr/bin/env python3
"""Reads the names of the events of Windows and of the freedesktop specification anew: python3 tests/names/read.py

Needs Windows (from WSL, reg.exe) and the network. A new Windows may have other events: then the digests in
tests/test_events.py and the rows of events.json change with these lists.
"""
import datetime
import html
import re
import subprocess
import urllib.request
from pathlib import Path

HERE, DAY = Path(__file__).resolve().parent, datetime.date.today().isoformat()
PAGE = "https://specifications.freedesktop.org/sound-naming-spec/latest/"
APPS = r"HKCU\AppEvents\Schemes\Apps"


def reg(*words):
    return subprocess.run(["reg.exe", "query", *words], capture_output=True, check=True, cwd="/mnt/c").stdout.decode(errors="replace").replace("\r", "")


build = re.search(r"CurrentBuild\s+REG_SZ\s+(\d+)", reg(r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion", "/v", "CurrentBuild"))[1]
events = {"/".join(m) for m in re.findall(r"(?m)^HKEY_CURRENT_USER\\AppEvents\\Schemes\\Apps\\(\.Default|Explorer|sapisvr)\\([^\\\n]+)", reg(APPS, "/s", "/k", "/f", "*"))}
page = urllib.request.urlopen(PAGE, timeout=60).read().decode()
cells = [re.findall(r"<td[^>]*>(.*?)</td>", row, re.S) for row in re.findall(r"<tr>(.*?)</tr>", page, re.S)]
names = [html.unescape(re.sub(r"<[^>]+>", "", c[0])).strip() for c in cells if len(c) == 2]
version = re.search(r"Version\s+(\d+\.\d+)\b", re.sub(r"<[^>]+>|Version:", " ", page))[1]
for file, head, found in (("windows-11.txt", f"Windows 11, build {build}, read {DAY} with: reg query {APPS} /s (programs .Default, Explorer and sapisvr)", sorted(events)),
                          (f"freedesktop-{version}.txt", f"freedesktop sound naming specification {version}, read {DAY} from {PAGE}", names)):
    (HERE / file).write_text(f"# {head}\n" + "".join(f"{n}\n" for n in found))
    print(file, len(found))
