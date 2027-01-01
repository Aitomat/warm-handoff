#!/bin/bash
# Zwischenrufe-Datei verlustfrei führen / keep the interjections file without losing input.
#
#   zwischenrufe.sh neu       DATEI [TITEL] [--lang de|en]  RTF anlegen und öffnen
#   zwischenrufe.sh umstellen ALT.md NEU.rtf [TITEL]   Markdown übernehmen, Original bleibt
#   zwischenrufe.sh lesen     DATEI              alles Neue zeigen und als gelesen merken
#   zwischenrufe.sh zeigen    DATEI              wie lesen, ohne sich etwas zu merken
#   zwischenrufe.sh antworten DATEI TEXT.md|- [--offen OFFEN.md] [--erledigt ANFANG]... [--tagebuch DATEI.md]   RTF
#   zwischenrufe.sh tagebuch  DATEI.rtf DATEI.md   Schlüssel | Status | Thema | Ergebnis
#   zwischenrufe.sh kompakt   DATEI.rtf [--behalte N]   nach N Antworten alles archivieren (automatisch nach antworten, N=3)
#   zwischenrufe.sh kuerzen   DATEI.rtf [--behalte N] [--sofort]   nur vollständige Paare (N=3)
#   zwischenrufe.sh pruefen   DATEI              Exit 0 = alles gelesen und beantwortet
# WARM_HANDOFF_ARCHIVE_MINUTES: Schonfrist in Minuten (Vorgabe 0, --sofort ignoriert sie)
# Für neue Wellen nur RTF, neueste oben. Markdown bleibt für alte Aufrufer und umstellen.
# Bei jedem regulären Aufwachen lesen und Aufträge einordnen. Antworten bei 5–10 Punkten,
# Themenwechsel oder Abschluss. Dringendes sofort. Exit 5 ist beim Sammeln normal.
# --offen erst nach der nächsten Nutzereingabe abgleichen, Chatantworten mit --erledigt.
# Exit: 0 gut · 2 Aufruf/Datei falsch · 3 Antwort oder Kürzung blockiert (Neues, nicht gelesen, Editor unklar)
#       pruefen: 4 ungelesen · 5 gelesen, aber unbeantwortet · 6 Marke oder Feld fehlt
# ZEITMARKE im Antworttext wird durch die Uhrzeit ersetzt.
# Gemerkt wird unter ${WARM_HANDOFF_STATE:-~/.local/state/warm-handoff}, nie in der Datei selbst.
set -euo pipefail
export LC_ALL=C   # byteweise: Umlaute bleiben unberührt, auch auf Systemen ohne UTF-8-Locale
umask 077

MARKE='AB HIER NEUE ZWISCHENRUFE'
# Nur eine Zeile, die allein aus der Marke besteht. Zitiert der Nutzer sie im Satz, zählt sie nicht.
MARKE_RE="^[[:space:]#*_]*${MARKE}[[:space:]:*_]*\$"

hilfe() { sed -n '2,/^set -/ { /^#/p; }' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2; }
[ "$#" -ge 2 ] || hilfe
BEFEHL="$1"; DATEI="$2"; shift 2
case "$BEFEHL:$DATEI" in
  umstellen:*.md) [ "$#" -ge 1 ] && [ "$#" -le 2 ] || hilfe ;;
  umstellen:*) hilfe ;;
  *:*.rtfd) echo "RTFD mit möglichen Anhängen: $DATEI. Erst prüfen." >&2; exit 3 ;;
  *:*.rtf) if [ -e "$DATEI"d ]; then echo "RTFD mit möglichen Anhängen: ${DATEI}d. Erst prüfen." >&2; exit 3; fi ;;
  *:*.md) ;;
  *) hilfe ;;
esac
[ -d "$(dirname "$DATEI")" ] || { echo "Ordner fehlt: $(dirname "$DATEI")" >&2; exit 2; }
DATEI="$(cd "$(dirname "$DATEI")" && pwd -P)/$(basename "$DATEI")"
if [ -L "$DATEI" ]; then echo "Symlink wird nicht beschrieben: $DATEI" >&2; exit 2; fi
if [ "$BEFEHL" != neu ] && [ ! -f "$DATEI" ]; then echo "Datei fehlt: $DATEI" >&2; exit 2; fi

STAND="${WARM_HANDOFF_STATE:-${XDG_STATE_HOME:-$HOME/.local/state}/warm-handoff}"
K="$STAND/$(printf '%s' "$DATEI" | cksum | cut -d' ' -f1)"
BASIS="$K.basis"       # Kopie nach der letzten Antwort
GELESEN="$K.gelesen"   # Kopie beim letzten Lesen
TMP="$(mktemp -d "${TMPDIR:-/tmp}/zwischenrufe.XXXXXX")"
WIEDER_AUF=nein
ende() {
  if [ "$WIEDER_AUF" = ja ] || [ -f "$TMP/reopen" ]; then open -g -a TextEdit "$DATEI" </dev/null || echo "Öffnen fehlgeschlagen: $DATEI" >&2; fi
  if [ -d "$TMP" ]; then find "$TMP" -type f -delete; rmdir "$TMP" 2>/dev/null || true; fi
}
trap ende EXIT

marken() { grep -acE "$MARKE_RE" "$1" || true; }
glatt() { tr -d '[:space:]' < "$1"; }
gleich() { cmp -s "$1" "$2"; }
hat_text() { [ -n "$(printf '%s' "$1" | sed 's/&gt;//g' | tr -d '[:space:]>')" ]; }

# Zeile der Marke, ab der Neues beginnt. Nach einer Skript-Antwort ist das ihre eigene Marke,
# auch wenn der Nutzer darunter selbst eine weitere Markenzeile einfügt.
grenze() {
  local anzahl nr=0
  anzahl="$(marken "$1")"
  if [ -f "$BASIS" ]; then nr="$(marken "$BASIS")"; fi
  if [ "$nr" -eq 0 ] || [ "$nr" -gt "$anzahl" ]; then nr="$anzahl"; fi
  if [ "$nr" -eq 0 ]; then echo 0; return; fi
  grep -anE "$MARKE_RE" "$1" | sed -n "${nr}p" | cut -d: -f1
}

# Alles Neue: Text unter der Marke und Zeilen, die der Nutzer weiter oben eingefügt hat.
neues() {
  local g unten oben=''
  g="$(grenze "$1")"
  unten="$(tail -n "+$((g + 1))" "$1")"
  if [ -f "$BASIS" ] && [ "$g" -gt 0 ]; then
    head -n "$g" "$1" > "$TMP/oben.neu"
    head -n "$(grenze "$BASIS")" "$BASIS" > "$TMP/oben.alt"
    oben="$(diff "$TMP/oben.alt" "$TMP/oben.neu" | sed -n 's/^> //p' || true)"
  fi
  if hat_text "$oben"; then printf '[weiter oben eingefügt]\n%s\n\n' "$oben"; fi
  if hat_text "$unten"; then printf '%s\n' "$unten"; fi
}

merke() { mkdir -p "$STAND"; cp "$1" "$2.neu"; mv -f "$2.neu" "$2"; }

# Zweiter Eingang, der leicht übersehen wird: Antworten im letzten Handoff-RTF.
handoff_hinweis() {
  local rtf alt='' jetzt
  rtf="$(ls -t "$(dirname "$DATEI")"/handoff-archiv/_handoff-*.rtf 2>/dev/null | head -1 || true)"
  [ -n "$rtf" ] || return 0
  jetzt="$(cksum < "$rtf") $rtf"
  if [ -f "$K.handoff" ]; then alt="$(cat "$K.handoff")"; fi
  if [ "$alt" != "$jetzt" ]; then echo "Handoff-RTF neu oder geändert, Antworten dort mitlesen: $rtf" >&2; fi
  if [ "$1" = merken ]; then mkdir -p "$STAND"; printf '%s' "$jetzt" > "$K.handoff"; fi
}

zeigen() {
  editor_pruefen "$STAND"
  local n; n="$(neues "$TMP/jetzt")"
  if [ -n "$n" ]; then printf '%s\n' "$n"; else echo 'Keine neuen Zwischenrufe.'; fi
  if [ "$1" = merken ]; then merke "$TMP/jetzt" "$GELESEN"; fi
  handoff_hinweis "$1"
}

editor_pruefen() {
  PYTHONUTF8=1 python3 "$(dirname "$0")/zwischenrufe_editor.py" "$BEFEHL" "$DATEI" "$1" "$TMP"
}

# RTF: use the same editor protocol as Markdown. Capture stdin before closing.
if [ "$BEFEHL" = umstellen ]; then
  case "$1" in *.rtf) ;; *) hilfe ;; esac
  [ -d "$(dirname "$1")" ] || hilfe
  cp "$DATEI" "$TMP/alt.md"
  neues "$TMP/alt.md" > "$TMP/offen"
  DATEI="$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")"
  shift
fi
if [[ "$DATEI" == *.rtf ]]; then
  SCHLUESSEL="$(printf '%s' "$DATEI" | shasum -a 256 | cut -d' ' -f1)"
  RTF_STAND="$STAND/$SCHLUESSEL"
  case "$BEFEHL" in
    neu|umstellen) ;;
    tagebuch) [ "$#" -eq 1 ] && [ -f "$1" ] || hilfe ;;
    lesen|zeigen|pruefen)
      [ "$#" -eq 0 ] || hilfe
      if [ "$BEFEHL" != pruefen ]; then editor_pruefen "$RTF_STAND"; fi
      ;;
    kuerzen|kompakt)
      behalten=""
      sofort=nein
      while [ "$#" -gt 0 ]; do
        case "$1" in
          --behalte)
            [ -z "$behalten" ] && [[ "${2-}" =~ ^[0-9]+$ ]] || hilfe
            behalten="$2"
            shift 2 ;;
          --sofort)
            [ "$BEFEHL" = kuerzen ] && [ "$sofort" = nein ] || hilfe
            sofort=ja
            shift ;;
          *) hilfe ;;
        esac
      done
      set -- "$behalten" "$sofort"
      ;;
    antworten)
      [ "$(( $# % 2 ))" -eq 1 ] || hilfe
      if [ "$1" = - ]; then cat > "$TMP/antwort"
      else [ -f "$1" ] || hilfe; cat < "$1" > "$TMP/antwort"; fi
      grep -aq '[^[:space:]]' "$TMP/antwort" || hilfe
      [ "$(head -c 5 "$DATEI")" = '{\rtf' ] || { echo 'Keine RTF-Datei.' >&2; exit 2; }
      if [ ! -f "$RTF_STAND/eingang.md" ] || [ ! -f "$RTF_STAND/format.json" ] || [ ! -s "$RTF_STAND/gelesen" ]; then
        echo 'Kein gelesener RTF-Stand. Erst lesen und Zustandsordner prüfen.' >&2
        exit 3
      fi
      ;;
    *) hilfe ;;
  esac
  PYTHONUTF8=1 python3 - "$(dirname "$0")" "$BEFEHL" "$DATEI" "$RTF_STAND" "$TMP" "$MARKE" \
    "$(date '+%d.%m.%Y, %H:%M')" "$@" <<'PY'
from collections import Counter
from dataclasses import replace
import difflib
import fcntl
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

_, scripts, action, filename, state, temp, marker, now, *args = sys.argv
sys.path.insert(0, scripts)
from handoff_common import publish_new, replace_checked
from render_rtf import Paragraph, inbox_read, inbox_render, reply_paragraph
from zwischenrufe_archiv import OPEN_ROLES, archive, split_compact, split_history
from zwischenrufe_editor import check as check_editor, require_saved

path = Path(filename)
root = Path(state)
source, metadata = root/'eingang.md', root/'format.json'
seen, backup = root/'gelesen', root/'vorher.rtf'
blank = Paragraph('')
field = Paragraph('>>> ')
input_rows = [field, blank, blank]
header_size = 4 + len(input_rows)
shortening = action in ('kompakt', 'kuerzen')
closed = set()  # Erledigte erste Zeilen bleiben auch nach dem Archivieren gesperrt.


def abort(message, code=3):
    print(message, file=sys.stderr)
    raise SystemExit(code)


def paragraphs(text):
    return [Paragraph(s) for s in text.split('\n')]


def head(title):
    return [Paragraph(filename), Paragraph('Stand: '+now), Paragraph(title), Paragraph(marker), *input_rows]


def migrate():
    old = (Path(temp)/'alt.md').read_text()
    pending = (Path(temp)/'offen').read_text().removesuffix('\n')
    # A legacy marker introduces the question AND its following reply.
    # Keep even the old header, separators and empty lines in the transcript.
    boundaries = [m.start() for m in re.finditer(
        r'(?m)^[ \t#*_]*'+marker+r'[ \t:*_]*$', old)]
    # Some earlier files have only a closing marker and use horizontal
    # rules to separate exchanges. Keep their empty footer below the history.
    footer = ''
    if boundaries and not old[boundaries[-1]:].split('\n', 1)[-1].strip(' >\t\n'):
        last = boundaries.pop()
        old, footer = old[:last], old[last:]
    if not boundaries:
        boundaries = [m.start() for m in re.finditer(r'(?m)^---[ \t]*$', old)]
    if not boundaries:
        return paragraphs(old+footer), pending
    prefix = old[:boundaries[0]]
    chunks = [old[a:b] for a, b in zip(boundaries, boundaries[1:]+[len(old)])]
    return paragraphs('\n'.join([*reversed(chunks), prefix+footer])), pending


def check_path():
    if path.is_symlink():
        abort('Symlink wird nicht beschrieben.', 2)
    if path.with_suffix('.rtfd').exists():
        abort('RTFD mit möglichen Anhängen. Erst prüfen.')


def unchanged(previous):
    check_path()
    if not path.is_file() or path.read_bytes() != previous:
        abort('Datei hat sich gerade geändert. Erneut lesen.')


def publish(rows, gold, diary, pending='', previous=None, moving=None):
    history_end = len(rows)
    rows = rows + diary.footer()
    gold.update(range(4, header_size))
    data, rows = inbox_render(rows, gold, path, autolink=moving is None)
    md = ('\n'.join(r.markdown if r.markdown is not None else r.text for r in rows)+'\n').encode()
    # Store display text separately only where it differs from the Markdown.
    # Never reparse an old link against a possibly changed file system.
    formats = {}
    for i, row in enumerate(rows):
        if row.role:
            formats[i] = dict(role=row.role, spans=row.spans)
            if row.markdown is not None and row.markdown != row.text:
                formats[i]['visible'] = row.text
    info = dict(gold=sorted(gold), links={i:r.links for i,r in enumerate(rows) if r.links},
                formats=formats, header_size=header_size, diary=diary.state(),
                pending=pending, closed=sorted(closed), digest=hashlib.sha256(md).hexdigest())
    check_path()
    if previous is None:
        publish_new(path, data, mode=0o644)
    else:
        unchanged(previous)
        # Automatic shortening must not overwrite the pre-reply recovery copy.
        recovery = root/'vor-kuerzen.rtf' if moving and action == 'antworten' else backup
        replace_checked(recovery, previous)
        if moving:
            verify = archive(path, *moving, now, root, temp, lambda: unchanged(previous))

        def check():
            if moving or shortening or action == 'tagebuch':
                require_saved(path, previous, temp)
            if moving:
                verify()
            unchanged(previous)
        replace_checked(path, data, check, mode=0o644)
    replace_checked(source, md)
    replace_checked(metadata, json.dumps(info, ensure_ascii=False).encode())
    replace_checked(seen, data if not pending else b'')
    label = {'antworten': 'beantwortet', 'kompakt': 'gekürzt', 'tagebuch': 'aktualisiert'}
    print(label.get(action, 'angelegt')+':', path)
    return data, rows[:history_end]


def shorten(data, rows, gold, previous_header, diary, keep=3, immediate=False):
    if action == 'kuerzen':
        active, highlights, moved, archived_gold = split_history(rows, gold, keep, now, immediate)
    else:
        active, highlights, moved, archived_gold = split_compact(rows, gold, previous_header, keep, now)
    if not moved:
        return
    if action == 'antworten':
        require_saved(path, data, temp)
    # Refresh the timestamp and upgrade older, shorter input fields.
    shift = header_size-previous_header
    highlights = {i+shift for i in highlights if i >= previous_header}
    active = [active[0], Paragraph('Stand: '+now), *active[2:4], *input_rows, *active[previous_header:]]
    publish(active, highlights, diary, previous=data, moving=(moved, archived_gold))
    return True


def load():
    md = source.read_bytes()
    info = json.loads(metadata.read_bytes())
    if hashlib.sha256(md).hexdigest() != info['digest']:
        abort('Markdown und Formatstand widersprechen sich. Bitte prüfen.')
    rows = []
    for i, line in enumerate(md.decode().removesuffix('\n').split('\n')):
        links = tuple(map(tuple, info['links'].get(str(i), [])))
        fmt = info.get('formats', {}).get(str(i), {})
        visible = fmt.get('visible')
        rows.append(Paragraph(line if visible is None else visible, links,
                              line if visible is not None else None, fmt.get('role', ''),
                              tuple(map(tuple, fmt.get('spans', [])))))
    return rows, set(info['gold']), info['pending'], info.get('header_size', 5), info


def show(rows):
    for row in rows:
        print(row.text)
        for _, _, url in row.links:
            if url not in row.text:
                print('  ↳', url)


def edits(old, current, previous_header=0):
    # Anchor both ends first. SequenceMatcher ignores frequent paragraphs
    # (including empty ones) as anchors in long, repetitive transcripts.
    first, a, b = 0, len(old), len(current)
    while first < min(a, b) and old[first] == current[first]:
        first += 1
    while min(a, b) > first and old[a-1] == current[b-1]:
        a -= 1
        b -= 1
    yield 'equal', 0, first, 0, first
    # Empty input slots may match at either edge, never in the middle of
    # dictation. An interior blank belongs to the user's paragraph break.
    before = old[first:a]
    for i in range(max(first, 5), min(a, previous_header)):
        before[i-first] = object()
    diff = difflib.SequenceMatcher(None, before, current[first:b])
    for op, i, j, k, n in diff.get_opcodes():
        yield op, first+i, first+j, first+k, first+n
    yield 'equal', a, len(old), b, len(current)


def read_saved(data, old):
    rows = inbox_read(data)
    plain_copy = not any(row.links for row in rows)
    # A plain-text copy may be pasted alongside live fields. Recover missing
    # fields by aligned paragraph and range, never by label lookup. A new
    # destination at the same range is an edit and always wins.
    for op, a, b, c, d in edits([r.text for r in old], [r.text for r in rows]):
        if op == 'equal':
            for i, j in zip(range(a,b), range(c,d)):
                previous, saved = old[i], rows[j]
                if not plain_copy and previous.markdown is None:
                    continue
                if not previous.links or previous.links == saved.links:
                    continue
                missing = [(x,y,url) for x,y,url in previous.links
                           if not any(start < y and stop > x for start,stop,_ in saved.links)]
                if missing:
                    rows[j] = Paragraph(saved.text, tuple(sorted([*saved.links, *missing])))
    return rows


def saved_items(rows):
    # The slot index identifies an item even when first lines repeat. Old
    # states have a single question immediately before each slot.
    items = {}
    section = None
    for i, row in enumerate(rows):
        if row.role == 'section':
            section = row
        elif row.role == 'slot':
            start = i-1
            while start >= 0 and rows[start].role == 'detail':
                start -= 1
            if start < 0 or rows[start].role != 'question':
                abort('Offener Punkt im Formatstand unvollständig.')
            items[i] = (section, rows[start:i])
    return items


def parse_items(text):
    items = []
    section = lines = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        row = reply_paragraph(line, path)
        if raw.startswith('  '):
            if lines is None:
                abort('Folgezeile ohne offenen Punkt: '+line, 2)
            lines.append(replace(row, role='detail', markdown=raw))
        elif line.startswith('## '):
            section = replace(row, role='section')
            lines = None
        else:
            lines = [replace(row, role='question')]
            items.append((section, lines))
    return items


def first_line(item):
    row = item[1][0]
    return row.markdown if row.markdown is not None else row.text


def reminders(old, remaining, diary, answer):
    diary_file = None
    updated = None
    done = set()
    for option, value in zip(args[1::2], args[2::2]):
        if option == '--offen' and updated is None and Path(value).is_file():
            updated = parse_items(Path(value).read_text())
        elif option == '--tagebuch' and diary_file is None and Path(value).is_file():
            diary_file = value
            diary.update(value)
        elif option == '--erledigt':
            matches = [i for i, item in remaining.items() if first_line(item).startswith(value)]
            if not value.strip() or len(matches) != 1 or matches[0] in done:
                abort(f'--erledigt muss genau einen offenen Punkt treffen: {value!r} ({len(matches)} Treffer)')
            done.add(matches[0])
        else:
            abort('Ungültige Option oder Datei: '+option+' '+value, 2)
    items = [item for i, item in remaining.items() if i not in done]
    for i, item in saved_items(old).items():
        if i not in remaining or i in done:
            closed.add(first_line(item))
    if updated is not None:
        before = Counter(map(first_line, items))
        after = Counter(map(first_line, updated))
        # Gleiche Anfänge mit verschiedenen Details sind zulässig. Keine
        # zusätzliche Kopie eines bereits beantworteten Punkts übernehmen.
        added = after - before
        # Nur exakte Doppelungen erkennen. Diesen Fall fangen
        # wir schon vor dem Sichern ab, ohne Fragen im Fließtext zu erraten.
        new_questions = {line.strip() for line in answer.splitlines() if line.rstrip().endswith('?')}
        if new_questions.intersection(added):
            abort('Stelle neue Fragen zuerst unten. Prüfe --offen nach der nächsten Nutzereingabe.')
        # Bei gleichen Titeln trennt erst der Zusatz den noch offenen
        # Punkt vom erledigten. Ein Tausch würde den offenen Text verlieren.
        def overlaps(entries):
            return Counter((first_line(item), tuple(item[1][1:]))
                           for item in entries if first_line(item) in closed)

        stale = {title for title, details in overlaps(updated) - overlaps(items)}
        if stale:
            abort('Bereits erledigt. Prüfe --offen vor dem Speichern:\n' + '\n'.join(sorted(stale)))
        missing = before - after
        if missing:
            abort('Offene Punkte fehlen in --offen. Ergänzen oder mit --erledigt entfernen:\n'
                  + '\n'.join(missing.elements()))
        items = updated
    if not items:
        return []
    rows = [Paragraph('Offen von dir', role='open')]
    previous = None
    for section, lines in items:
        if section is not None and section is not previous:
            rows.append(section)
        previous = section
        rows.extend(lines)
        rows.append(Paragraph('>>>Userantwort: ', role='slot'))
    return rows


def changes(old, current, previous_gold, pending, previous_header, display):
    # Compare complete paragraphs, including their link targets. Never use a
    # character diff on a long paragraph. The saved version wins every edit.
    gold, quotes, history = set(), [], []
    remaining = saved_items(old)
    if pending:
        quotes.extend(paragraphs(pending))
        if display:
            print(pending)
    for op, a, b, c, d in edits(old, current, previous_header):
        if op == 'equal':
            for i in range(a,b):
                if i >= previous_header and old[i].role not in OPEN_ROLES:
                    if i in previous_gold:
                        gold.add(len(history))
                    history.append(old[i])
            continue
        # Return after a slot inserts paragraphs. A correction next to an
        # answer can instead share a replacement range with the entire slot.
        slot = a-1 if op == 'insert' else a
        start = c
        if slot not in remaining and op == 'replace' and b-1 in remaining:
            slot = b-1
            start = next((j for j in range(c,d) if current[j].text.startswith('>>>Userantwort:')), d)
        answered = slot in remaining and any(
            row.text.removeprefix('>>>Userantwort:').strip() for row in current[start:d])
        if answered:
            _, lines = remaining.pop(slot)
            quotes.extend(lines)
            if display:
                show(lines)
        if display:
            if op == 'delete':
                print('[gelöscht]')
                show(old[a:b])
            show(current[c if answered else max(0,c-1):d+1])
        for j in range(c,d):
            row = current[j]
            quotes.append(row)
            # Moves from the field go into the new exchange once. Preserve
            # every edit in the history in place as well as quoting it above.
            if b > previous_header and old[b-1].role not in OPEN_ROLES:
                gold.add(len(history))
                history.append(Paragraph(row.text, row.links, role='edit'))
    if display and not pending and old == current:
        print('Keine neuen Zwischenrufe.')
    return quotes, history, gold, remaining


TITLES = {'de': 'Bisher in dieser Welle', 'en': 'So far in this wave'}
STATUS = {'de': ('erledigt', 'läuft', 'entschieden'), 'en': ('done', 'in progress', 'decided')}


class Diary:
    def __init__(self, lang='de', keys=(), deleted=()):
        self.lang = lang
        self.keys = keys
        self.entries = {}
        self.deleted = set(deleted)

    def state(self):
        return dict(lang=self.lang, keys=list(self.entries), deleted=sorted(self.deleted))

    def footer(self):
        return [Paragraph(TITLES[self.lang], role='heading'), *self.entries.values()]

    def detach(self, old, current):
        # Trust only the recorded suffix. A matching heading in user prose
        # is never a delimiter. Unmatched paragraphs go through normal diff.
        start = len(old) - len(self.keys) - 1
        if (start < 0 or old[start].role != 'heading' or old[start].text != TITLES[self.lang]
                or any(row.role != 'diary' for row in old[start+1:])):
            abort('Tagebuch und Formatstand widersprechen sich.')
        matched, cleared = {}, set()
        for op, a, b, c, d in edits(old, current):
            if op == 'equal':
                for i in range(max(a, start), b):
                    matched[i] = c+i-a
            elif op == 'replace' and a > start and d-c <= b-a:
                # Deleting the text alone can leave empty paragraphs behind.
                if all(row == blank for row in current[c:d]):
                    cleared.update(range(c, d))
        for i, key in enumerate(self.keys, start+1):
            if i not in matched:
                self.deleted.add(key)
            elif key not in self.deleted:
                self.entries[key] = old[i]
        generated = set(matched.values()) | cleared
        return old[:start], [row for i, row in enumerate(current) if i not in generated]

    def update(self, filename):
        for number, line in enumerate(Path(filename).read_text().splitlines(), 1):
            if not line.strip():
                continue
            parts = [part.strip() for part in line.strip().removeprefix('- ').split('|', 3)]
            if len(parts) != 4 or not all(parts):
                abort(f'Tagebuch Zeile {number}: Schlüssel | Status | Thema | Ergebnis', 2)
            key, status, topic, result = parts
            key = key.casefold()
            index = next((values.index(status) for values in STATUS.values() if status in values), None)
            if index is None:
                abort(f'Tagebuch Zeile {number}: unbekannter Status {status}', 2)
            if key in self.deleted:
                continue
            label = STATUS[self.lang][index]
            row = Paragraph(f'{now[-5:]} · {label} · {topic} — {result}', role='diary')
            self.entries.pop(key, None)
            self.entries = {key: row, **self.entries}


def run():
    check_path()
    if action in ('neu', 'umstellen'):
        if path.exists():
            abort('Ziel existiert bereits.', 2)
        lang = 'de'
        if len(args) >= 2 and args[-2] == '--lang':
            lang = args.pop()
            args.pop()
        if len(args) > 1 or lang not in TITLES or args == ['--lang']:
            abort('Titel oder Sprache ungültig.', 2)
        title = args[0] if args else 'Zwischenrufe'
        if '\n' in title or '\r' in title:
            abort('Titel muss einzeilig sein.', 2)
        history, pending = migrate() if action == 'umstellen' else ([], '')
        publish(head(title)+history, set(), Diary(lang), pending)
        return
    data = (Path(temp)/'jetzt').read_bytes() if action in ('lesen', 'zeigen') else path.read_bytes()
    if shortening or action == 'tagebuch':
        require_saved(path, data, temp)
    if not source.exists() or not metadata.exists():
        abort('Zustand fehlt. RTF und Zustandsordner prüfen.')
    original, gold, pending, previous_header, info = load()
    closed.update(info.get('closed', []))
    try:
        snapshot = read_saved(data, original)
        diary = Diary(**info.get('diary', {}))
        old, current = (diary.detach(original, snapshot) if 'diary' in info
                        else (original, snapshot))
    except (ValueError, subprocess.SubprocessError) as error:
        abort('RTF nicht lesbar: '+str(error))
    dirty = bool(pending) or old != current
    read = seen.read_bytes() if seen.exists() else b''
    # TextEdit can rewrite fonts or the colour table on save.
    same = data == read or (read and snapshot == read_saved(read, original))
    if not dirty and read and snapshot != original:
        same = True
    if shortening or action == 'tagebuch':
        if dirty or not same:
            abort('Zuerst alle Zwischenrufe lesen und beantworten.')
        if shortening:
            if shorten(data, old, gold, previous_header, diary, int(args[0] or 3), immediate=args[1] == 'ja'):
                return
            if snapshot == original:
                return
        else:
            diary.update(args[0])
        rows = head(old[2].text) + old[previous_header:]
        publish(rows, {i+header_size-previous_header for i in gold if i >= previous_header},
                diary, previous=data)
        return
    if action == 'pruefen':
        if dirty and not same:
            abort('Ungelesene Zwischenrufe.', 4)
        if current[3:4] != [Paragraph(marker)]:
            abort('Eingangsmarke fehlt.', 6)
        if dirty:
            abort('Gelesen, aber noch nicht beantwortet.', 5)
        if current[4:previous_header] != input_rows[:previous_header-4]:
            abort('Leeres Eingabefeld fehlt.', 6)
        print('Alles gelesen und beantwortet, Eingangsmarke steht.')
        return
    quotes, history, preserved, remaining = changes(
        old, current, gold, pending, previous_header, action != 'antworten' or not same)
    if action == 'zeigen':
        return
    if action == 'lesen':
        sys.stdout.flush()
        if diary.deleted and 'diary' in info:
            info['diary']['deleted'] = sorted(diary.deleted)
            replace_checked(metadata, json.dumps(info, ensure_ascii=False).encode())
        replace_checked(seen, data)
        return
    if not same:
        abort('Neues seit dem Lesen. Erst lesen und Antwort ergänzen.')
    answer = (Path(temp)/'antwort').read_text().replace('ZEITMARKE', now)
    if not answer.strip():
        abort('Antwort ist leer.', 2)
    rows = head(old[2].text)+reminders(old, remaining, diary, answer)
    # Validate the list before even asking the editor to save or close.
    if check_editor(action, path, root, Path(temp)):
        raise SystemExit(3)
    (Path(temp)/'reopen').touch()
    saved = (Path(temp)/'jetzt').read_bytes()
    if saved != data:
        after = read_saved(saved, original)
        if after != snapshot:
            changes(original, after, gold, pending, previous_header, True)
            abort('Neues seit dem Lesen. Erst lesen und Antwort ergänzen.')
        data = saved
    rows.append(Paragraph('─'*24, role='rule'))
    if quotes:
        rows.append(Paragraph('Dein Zwischenruf', role='label'))
        rows.extend(replace(row, role='quote') for row in quotes)
    rows.append(Paragraph('Antwort · '+now, role='label'))
    rows.extend(reply_paragraph(line, path) for line in answer.removesuffix('\n').split('\n'))
    rows.append(Paragraph('', role='end'))
    highlight = {len(rows)+i for i in preserved}
    saved, rows = publish(rows+history, highlight, diary, previous=data)
    try:
        shorten(saved, rows, highlight, header_size, diary)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        abort(f'Antwort eingetragen, Kürzen fehlgeschlagen: {error}', 2)


try:
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (root/'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        run()
except (OSError, ValueError, subprocess.SubprocessError) as error:
    abort(str(error), 3 if shortening or action == 'tagebuch' else 2)
PY
  case "$BEFEHL" in
    neu|umstellen) WIEDER_AUF=ja ;;
    lesen) handoff_hinweis merken ;;
    zeigen) handoff_hinweis nicht ;;
  esac
  exit 0
fi

case "$BEFEHL" in
neu)
  TITEL="${1:-Zwischenrufe}"
  if [ -e "$DATEI" ]; then echo "Gibt es schon, bleibt unverändert: $DATEI" >&2; exit 2; fi
  umask 022
  printf '%s\nStand: %s\n\n# %s\n\nHier hineinschreiben und mit Cmd-S sichern. Gelesen wird beim nächsten Aufwachen.\n\n%s\n\n>>> \n' \
    "$DATEI" "$(date '+%d.%m.%Y, %H:%M')" "$TITEL" "$MARKE" > "$DATEI"
  umask 077
  merke "$DATEI" "$BASIS"; merke "$DATEI" "$GELESEN"
  if command -v osascript >/dev/null 2>&1; then open -g -a TextEdit "$DATEI" </dev/null || true; fi
  echo "angelegt: $DATEI"
  ;;
lesen) zeigen merken ;;
zeigen) zeigen nicht ;;
antworten)
  [ "$#" -eq 1 ] || hilfe
  if [ "$1" = '-' ]; then cat > "$TMP/antwort"; else
    [ -f "$1" ] || { echo "Antwortdatei fehlt: $1" >&2; exit 2; }
    cat "$1" > "$TMP/antwort"
  fi
  [ -n "$(glatt "$TMP/antwort")" ] || { echo 'Antwort ist leer.' >&2; exit 2; }
  if [ ! -f "$GELESEN" ]; then echo "Erst lesen: zwischenrufe.sh lesen \"$DATEI\"" >&2; exit 3; fi
  editor_pruefen "$STAND" || exit 3
  if ! gleich "$TMP/jetzt" "$GELESEN"; then
    echo 'ABBRUCH, nichts angehängt. Neues seit dem Lesen; erst „lesen“, dann Antwort ergänzen:' >&2
    neues "$TMP/jetzt"
    exit 3
  fi
  Z="$(date '+%d.%m.%Y, %H:%M')"
  if [ -n "$(neues "$TMP/jetzt")" ]; then NEUE=ja; else NEUE=nein; fi
  { sed -E "2s/^Stand: [0-9]{2}\\.[0-9]{2}\\.[0-9]{4}, [0-9]{2}:[0-9]{2}$/Stand: $Z/" "$TMP/jetzt"
    printf '\n\n---\n\n'
    sed "s/ZEITMARKE/$Z/g" "$TMP/antwort"
    printf '\n\nNeue Zwischenrufe gelesen: %s\n\nZWISCHENRUFE BIS HIER BEARBEITET — %s\n\n%s\n\n>>> \n' "$NEUE" "$Z" "$MARKE"
  } > "$TMP/fertig"
  PYTHONUTF8=1 python3 - "$(dirname "$0")" "$DATEI" "$TMP" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from handoff_common import replace_checked

path, temp = map(Path, sys.argv[2:])
previous = (temp/'jetzt').read_bytes()

def unchanged():
    if path.is_symlink() or not path.is_file() or path.read_bytes() != previous:
        print('ABBRUCH: Datei hat sich gerade geändert. Erneut lesen.', file=sys.stderr)
        raise SystemExit(3)

replace_checked(path, (temp/'fertig').read_bytes(), unchanged, mode=path.stat().st_mode & 0o777)
PY
  merke "$TMP/fertig" "$BASIS"; merke "$TMP/fertig" "$GELESEN"
  echo "angehängt: $DATEI ($Z), neue Zwischenrufe: $NEUE"
  ;;
pruefen)
  cp "$DATEI" "$TMP/jetzt"
  ERG=0
  LETZTE="$(grep -anE "$MARKE_RE" "$TMP/jetzt" | tail -1 | cut -d: -f1 || true)"
  BEARB="$(grep -an '^ZWISCHENRUFE BIS HIER BEARBEITET' "$TMP/jetzt" | tail -1 | cut -d: -f1 || true)"
  if [ -z "$LETZTE" ] || [ "${BEARB:-0}" -gt "$LETZTE" ]; then
    echo "Endmarke „$MARKE“ mit leerer Zeile „>>>“ fehlt."; ERG=6
  fi
  if [ -f "$GELESEN" ] && [ -n "$(neues "$GELESEN")" ]; then
    echo 'Gelesen, aber noch nicht mit „antworten“ beantwortet.'; ERG=5
  fi
  if [ -n "$(neues "$TMP/jetzt")" ] && { [ ! -f "$GELESEN" ] || ! gleich "$TMP/jetzt" "$GELESEN"; }; then
    echo 'Ungelesene Zwischenrufe.'; ERG=4
  fi
  if [ "$ERG" -eq 0 ]; then echo 'Alles gelesen und beantwortet, Endmarke steht.'; fi
  exit "$ERG"
  ;;
*) hilfe ;;
esac
