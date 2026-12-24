"""The ZIP for one system: packed, looked at before a release, and put into a folder to look at by hand."""
import argparse
import io
import os
import shutil
import sys
import tempfile
import zipfile
import zlib
from pathlib import Path

from common.shell import ROOT, Refused, archive, facts


def packed(system, files, root=ROOT):
    """(the name of the ZIP, its bytes): the same on every day."""
    called = f"impossible-sounds-{system}-{facts(root)['version']}"
    return called + ".zip", archive({f"{called}/{path}": content for path, content in files(root).items()})


def look(system, files, called, content, root=ROOT):
    """Refuses a ZIP that is not the one of this version, down to the last byte of each file."""
    want, home = files(root), called.removesuffix(".zip") + "/"
    if called != f"impossible-sounds-{system}-{facts(root)['version']}.zip":
        raise Refused(f"{called} is not the name of this version")
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as opened:
            names = opened.namelist()
            have = {name: opened.read(name) for name in names}
    except (zipfile.BadZipFile, zlib.error, EOFError) as error:
        raise Refused(f"{called} is damaged: {error}") from error
    if len(names) != len(have):
        raise Refused(f"{called} has a file twice")
    for name in sorted({home + path for path in want} ^ have.keys()):
        raise Refused(f"{called}: {name} {'does not belong there' if name in have else 'is missing'}")
    for path, right in want.items():
        if have[home + path] != right:
            raise Refused(f"{called}: {path} is not the one of this commit")


def main(made_by, about, make):
    """The command of both programs: --out names a new folder, which is whole or not there."""
    parser = argparse.ArgumentParser(description=about, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    try:
        if os.path.lexists(out):
            raise Refused(f"{out} exists already; it is made as a new folder")
        out.parent.mkdir(parents=True, exist_ok=True)
        made = Path(tempfile.mkdtemp(prefix=".made-", dir=out.parent))
        try:
            called, content = make()
            (made / called).write_bytes(content)
            shutil.unpack_archive(made / called, made)
            made.chmod(0o755)
            made.rename(out)
        except BaseException:
            shutil.rmtree(made, ignore_errors=True)
            raise
        print(f"{called}: {len(content) / 1e6:.1f} MB in {out}")
        return 0
    except (Refused, OSError, ValueError, KeyError) as error:
        print(f"{made_by}: {error}", file=sys.stderr)
        return 1
