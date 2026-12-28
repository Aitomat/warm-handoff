"""Vollständige neue Dateien atomar veröffentlichen; keine Editoroperationen."""
from contextlib import contextmanager
import os
from pathlib import Path
import tempfile


@contextmanager
def staged(path, data, mode):
    """Write all bytes on the destination filesystem before publication."""
    fd, temp = tempfile.mkstemp(prefix='.handoff-', dir=Path(path).absolute().parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fchmod(stream.fileno(), mode)
            os.fsync(stream.fileno())
        yield temp
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def publish_new(path, data, mode=0o600):
    """link(2) schützt auch bei Konkurrenz vorhandene Dateien und Symlinks."""
    with staged(path, data, mode) as temp:
        os.link(temp, path)


def replace_checked(path, data, check=None, mode=0o600):
    """Validate immediately before atomic replacement."""
    with staged(path, data, mode) as temp:
        if check:
            check()
        os.replace(temp, path)
