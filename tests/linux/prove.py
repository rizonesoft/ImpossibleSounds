#!/usr/bin/env python3
"""The Linux archive, proven with the programs of GNOME and KDE in containers of Ubuntu and Fedora. Needs Docker.

    python3 tests/linux/prove.py                             the archive of this commit
    python3 tests/linux/prove.py --archive <file.tar.gz>     another one, such as that of a public release

What cannot run is a failure: no Docker, no image, a program that is not there. inside.py does the work in the container.
"""
import argparse
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SYSTEMS = ("ubuntu", "fedora")


def one(system, folder):
    image = f"impossible-sounds-{system}"
    built = subprocess.run(["docker", "build", "--quiet", "--tag", image, "--file", HERE / f"{system}.Dockerfile", HERE], capture_output=True, text=True)
    if built.returncode:
        return built.returncode, f"no image: {built.stderr[-1500:]}"
    ran = subprocess.run(["docker", "run", "--rm", "--init", "--network=none", "--volume", f"{folder}:/given:ro", image, "timeout", "900", "python3", "/given/inside.py"], capture_output=True, text=True)
    return ran.returncode, ran.stdout[-6000:] + (ran.stderr[-1500:] if ran.returncode else "")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--only", choices=SYSTEMS, action="append")
    said = parser.parse_args()
    with tempfile.TemporaryDirectory() as place:
        folder = Path(place) / "given"
        folder.mkdir()
        if said.archive:
            (folder / said.archive.name).write_bytes(said.archive.read_bytes())
        else:
            sys.path.insert(0, str(ROOT / "tools"))
            import linux_theme
            called, content = linux_theme.packed()
            (folder / called).write_bytes(content)
        for source in (HERE / "inside.py", ROOT / "docs/linux.md", ROOT / "events.json"):
            (folder / source.name).write_bytes(source.read_bytes())
        for path in (Path(place), folder, *folder.iterdir()):
            path.chmod(0o755)
        systems = said.only or SYSTEMS
        with ThreadPoolExecutor(2) as run:
            results = list(run.map(lambda system: one(system, folder), systems))
    for system, (status, text) in zip(systems, results):
        print(f"{system}: {'proven' if not status else f'FAILED ({status})'}\n{text.rstrip()}")
    return int(any(status for status, _ in results))


if __name__ == "__main__":
    sys.exit(main())
