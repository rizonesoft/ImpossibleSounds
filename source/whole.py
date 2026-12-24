"""Writes a whole file or none: beside its place first, then in its place. Whatever goes wrong, the old file stays as it was."""
import os
import tempfile


def write(path, data):
    path = os.path.realpath(path)
    handle, part = tempfile.mkstemp(prefix=os.path.basename(path) + ".", suffix=".part", dir=os.path.dirname(path))
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data if isinstance(data, bytes) else data.encode())
            out.flush()
            os.fsync(out.fileno())
        os.chmod(part, os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644)
        os.replace(part, path)
    except BaseException:
        os.unlink(part)
        raise
