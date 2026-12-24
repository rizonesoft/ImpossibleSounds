"""Writes a whole file or none: beside its place first, then in its place. Whatever goes wrong, the old file
stays as it was. A run that is killed leaves only <name>.part, which the next run replaces."""
import os


def write(path, data):
    path = os.path.realpath(path)
    part = path + ".part"
    if os.path.lexists(part):     # taken away and not opened: it may be a link to something else
        os.unlink(part)
    try:
        with open(part, "xb") as out:
            out.write(data if isinstance(data, bytes) else data.encode())
            out.flush()
            os.fsync(out.fileno())
        os.chmod(part, os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644)
        os.replace(part, path)
    except BaseException:
        if os.path.exists(part):
            os.unlink(part)
        raise
