"""Move only complete, script-authored exchanges to the verified RTF archive."""
from datetime import datetime
import os
import re

from handoff_common import publish_new, replace_checked
from render_rtf import Paragraph, inbox_links, inbox_read, inbox_render
from zwischenrufe_editor import require_saved


def pairs(rows):
    # Roles come from the verified state, never from matching user text. Older
    # versions used an unstyled blank after the last reply paragraph.
    for start, row in enumerate(rows):
        if row.role != 'rule' or start+2 >= len(rows):
            continue
        label = rows[start+1]
        if label.role != 'label' or label.text != 'Dein Zwischenruf':
            continue
        i = start+2
        while i < len(rows) and rows[i].role in ('quote', 'edit'):
            i += 1
        if i == start+2 or i == len(rows):
            continue
        if rows[i].role != 'label' or not rows[i].text.startswith('Antwort · '):
            continue
        stamp = rows[i].text.removeprefix('Antwort · ')
        first = i+1
        i = first
        while i < len(rows) and rows[i].role in ('reply', 'heading', 'list', 'edit'):
            i += 1
        if i > first and i < len(rows) and rows[i].role in ('', 'end') and rows[i] == Paragraph(''):
            yield start, i+1, stamp


def split_history(rows, gold, keep, now, immediate=False):
    fmt = '%d.%m.%Y, %H:%M'
    current = datetime.strptime(now, fmt)
    minutes = 0 if immediate else int(os.environ.get('WARM_HANDOFF_ARCHIVE_MINUTES', '180'))
    if minutes < 0:
        raise ValueError('WARM_HANDOFF_ARCHIVE_MINUTES muss mindestens 0 sein.')
    move = set()
    for index, (start, end, stamp) in enumerate(pairs(rows)):
        if index < keep:
            continue
        try:
            answered = datetime.strptime(stamp, fmt)
        except ValueError:
            continue
        if answered.strftime(fmt) != stamp:
            continue
        if minutes == 0 or (current - answered).total_seconds() > minutes * 60:
            move.update(range(start, end))
    active, archived = [], []
    active_gold, archived_gold = set(), set()
    for i, row in enumerate(rows):
        target, highlights = (archived, archived_gold) if i in move else (active, active_gold)
        if i in gold:
            highlights.add(len(target))
        target.append(row)
    return active, active_gold, archived, archived_gold


def archive(path, rows, gold, now, root, temp, unchanged):
    folder = path.parent/'zwischenrufe-archiv'
    target = folder/(path.stem+'-archiv.rtf')
    title = Paragraph('Zwischenrufe-Archiv')

    def check_target():
        if folder.is_symlink() or target.is_symlink() or target.with_suffix('.rtfd').exists():
            raise ValueError(f'Unsicheres Archivziel: {target}')

    check_target()
    folder.mkdir(exist_ok=True)
    previous = target.read_bytes() if target.exists() else None
    older = []
    if previous is not None:
        require_saved(target, previous, temp)
        saved = inbox_read(previous)
        if (len(saved) < 3 or saved[0].text != str(target) or saved[2] != title
                or not re.fullmatch(r'Stand: \d{2}\.\d{2}\.\d{4}, \d{2}:\d{2}', saved[1].text)):
            raise ValueError(f'Unbekannter Archivkopf: {target}')
        older = saved[3:]

    # Do not resolve old relative links against the archive directory.
    header = [inbox_links(Paragraph(str(target)), target), Paragraph('Stand: '+now), title]
    expected = header + rows + older
    data, _ = inbox_render(expected, {len(header)+i for i in gold}, target, autolink=False)

    def verify(expected_bytes):
        check_target()
        if target.read_bytes() != expected_bytes:
            raise ValueError(f'Archiv hat sich geändert: {target}')

    unchanged()
    check_target()
    if previous is None:
        publish_new(target, data, mode=0o644)
    else:
        def check_previous():
            require_saved(target, previous, temp)
            unchanged()
            verify(previous)

        verify(previous)
        replace_checked(root/'archiv-vorher.rtf', previous)
        replace_checked(target, data, check_previous, mode=0o644)
    if inbox_read(target.read_bytes()) != expected:
        raise ValueError(f'Rückprüfung des Archivs fehlgeschlagen: {target}')
    # Recheck the exact verified bytes immediately before replacing the inbox.
    return lambda: verify(data)
