"""Capture TextEdit text before closing. Only release the verified disk snapshot."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from render_rtf import plaintext


SCRIPT = """
on snapshot(contentsText, destination)
  set outFile to open for access (POSIX file destination) with write permission
  try
    write contentsText to outFile as «class utf8»
  on error msg number num
    close access outFile
    error msg number num
  end try
  close access outFile
end snapshot

on run argv
  set wanted to item 1 of argv
  set destination to item 2 of argv
  with timeout of 20 seconds
    tell application "TextEdit"
      repeat with d in documents
        considering case
          if path of d is wanted then
            set originalText to (text of d) as text
            my snapshot(originalText, destination)
            %s
            return "erfasst"
          end if
        end considering
      end repeat
    end tell
  end timeout
  return "nicht offen"
end run
"""

SAVE = """
            save d
            if (text of d as text) is not originalText then return "geändert"
            close d saving yes
"""


def editor(path, capture, saving, strict=False):
    if not shutil.which('osascript'):
        if sys.platform == 'darwin' or path.suffix == '.rtf':
            raise ValueError('osascript fehlt')
        return False
    running = subprocess.check_output(
        ['osascript', '-e', 'application "TextEdit" is running'],
        stdin=subprocess.DEVNULL, stderr=subprocess.PIPE).strip()
    if running == b'false':
        return False
    if running != b'true':
        raise ValueError('TextEdit-Status unbekannt')
    operation = SAVE if saving else ''
    if strict:
        operation = 'if modified of d then return "ungesichert"'
    status = subprocess.check_output(
        ['osascript', '-', str(path), str(capture)], input=(SCRIPT % operation).encode(),
        stderr=subprocess.PIPE, env={**os.environ, 'LC_ALL': 'en_US.UTF-8'}).strip()
    if status == b'nicht offen':
        return False
    if status == b'ungesichert':
        raise ValueError(f'Ungesicherte Eingaben in TextEdit: {path}')
    if status != b'erfasst':
        raise ValueError('Editorzustand unklar oder während des Sicherns geändert')
    return True


def lines(text):
    return text.replace('\xa0', ' ').replace('\u202f', ' ').splitlines()


def require_saved(path, data, temp):
    """Read-only preflight for both files affected by archiving."""
    with tempfile.NamedTemporaryFile(dir=temp) as stream:
        capture = Path(stream.name)
        if editor(path, capture, False, strict=True):
            if lines(capture.read_text(encoding='utf-8')) != lines(plaintext(data)):
                raise ValueError(f'Ungesicherte Eingaben in TextEdit: {path}')


def check(action, path, state, temp):
    saving = action == 'antworten'
    folder = state if saving else temp
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Write directly to a unique recovery file BEFORE save/close. Even a failed
    # Apple event or an interrupted verification must leave the capture intact.
    with tempfile.NamedTemporaryFile(dir=folder, prefix='editortext-', suffix='.txt',
                                     delete=False) as stream:
        capture = Path(stream.name)
    opened = False
    try:
        opened = editor(path, capture, saving)
        if saving and opened:
            (temp/'reopen').touch()
        data = path.read_bytes()
        if opened:
            saved = plaintext(data) if path.suffix == '.rtf' else data.decode('utf-8')
            if lines(capture.read_text(encoding='utf-8')) != lines(saved):
                if saving:
                    raise ValueError('Gespeicherte Datei weicht vom Editortext ab')
                print('Ungesicherte Eingaben in TextEdit. Nur der gespeicherte Stand wird gelesen.',
                      file=sys.stderr)
        (temp/'jetzt').write_bytes(data)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        if saving:
            message = f'Abbruch, keine Antwort geschrieben. {error}.'
            if opened or capture.stat().st_size:
                (temp/'reopen').touch()
                message += f' Editortext separat gesichert. Bitte vor dem Fortsetzen prüfen: {capture}'
            else:
                capture.unlink()
            print(message, file=sys.stderr)
            return 3
        print('Editorzustand unbekannt. Nur der gespeicherte Stand wird gelesen.', file=sys.stderr)
        (temp/'jetzt').write_bytes(path.read_bytes())
    capture.unlink()
    return 0


if __name__ == '__main__':
    sys.exit(check(sys.argv[1], *map(Path, sys.argv[2:])))
