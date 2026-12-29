#!/usr/bin/env python3
"""RTF mit absoluten Linkfeldern, Text-Roundtrip und exklusiver Veröffentlichung."""
import argparse
from dataclasses import dataclass, field, replace
import uuid
import re
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import quote, unquote, urlsplit
from handoff_common import publish_new


def rtf(text):
    result = []
    for char in text:
        if char in '\\{}':
            result.append('\\' + char)
        elif char == '\t':
            result.append('\\tab ')
        elif ord(char) < 128:
            result.append(char)
        else:
            for offset in range(0, len(char.encode('utf-16-le')), 2):
                unit = int.from_bytes(char.encode('utf-16-le')[offset:offset+2], 'little')
                result.append('\\u%d?' % (unit if unit < 32768 else unit - 65536))
    return ''.join(result)


def target(raw, base, future=None):
    raw = raw.strip('<>')
    parts = urlsplit(raw)
    if parts.scheme in ('http', 'https'):
        if not parts.netloc or any(c in raw for c in '\r\n"'):
            raise ValueError(f'Invalid web link: {raw}')
        return quote(raw, safe=':/?#[]@!$&\'()*+,;=%-._~')
    if parts.scheme and parts.scheme != 'file':
        raise ValueError(f'Unsupported link scheme: {parts.scheme}')
    if parts.scheme == 'file' and parts.netloc not in ('', 'localhost'):
        raise ValueError('Remote file URI unsupported')
    if parts.fragment or parts.query:
        raise ValueError('Lokale Anker/Query nicht unterstützt; Sonderzeichen im Dateinamen prozentkodieren')
    path = Path(unquote(parts.path)).expanduser()
    if not path.is_absolute():
        path = base / path
    if future is not None and path.resolve() == future:
        return future.as_uri()
    return path.resolve(strict=True).as_uri()


# Gold-Steuerwoerter der Antwortfelder und zugleich des Dokumentstandards.
# Cocoa/TextEdit liest \\highlight nicht; dort faerbt nur \\cb/\\cbpat, und fuer
# die Zeichenebene (das, was getippter Text erbt) nur \\chshdng0\\chcbpat.
# \\cf2 ist ausdruecklich Schwarz: ohne es erbt eingefuegter Text irgendeine
# andere Vordergrundfarbe.
GOLD = '\\cb1\\cbpat1\\chshdng0\\chcbpat1\\highlight1\\cf2'
# \\cb0 waere in Cocoa schwarz; \\plain ist der einzige saubere Reset auf
# "kein Hintergrund" fuer Agententext, Ueberschriften und Codebloecke.
# \\cf2 haelt die Schrift auch dort ausdruecklich schwarz.
RESET = '\\plain\\f0\\cf2'


TOKEN = re.compile(
    r'(?P<bold>(?<!\\)\*\*(?=\S).+?(?<=\S)\*\*)|'
    r'(?P<marker>⟦\s*(?P<kind>Screenshot|Bild|Datei|Dokument|Kopie|Video|Audio)\s*:\s*(?P<marked>.*?)\s*⟧)'
    r'|\[(?P<label>[^\]\n]+)\]\((?P<dest><[^>\n]+>|[^)\s]+)\)'
    r'|`(?P<code>[^`\n]+)`|https?://[^\s<>]+'
    r'|(?<![\w/.-])(?:/|~/)[^\s<>`]+'
    r'|(?<![\w~/.-])(?:[\w.-]+/)*[\w.-]+\.(?:md|rtf|txt|sh|py|swift|json|csv|html|png|jpg|jpeg|pdf|plist|yml|yaml)(?![\w/])')


def inline(line, base, links, future=None, formatting=True, literal=False):
    encoded, plain, cursor = [], [], 0
    for match in TOKEN.finditer(line):
        encoded.append(rtf(line[cursor:match.start()]))
        plain.append(line[cursor:match.start()])
        label, destination = match.group(0), None
        tail = ''
        if match.group('bold') is not None:
            if formatting:
                inner, label = inline(label[2:-2], base, links, future, formatting=False)
                encoded.append('{\\b ' + inner + '}')
            else:
                encoded.append(rtf(label))
            plain.append(label)
            cursor = match.end()
            continue
        elif match.group('marker') is not None:
            raw = match.group('marked').strip().strip('„“”«»\"\'')
            if match.group('kind') == 'Kopie':
                # Kopie-Marker sind häufig wörtliche Zitate, keine Dateiangaben.
                # Ein fehlendes oder ungeeignetes Ziel lässt das Original unverändert.
                try:
                    destination = target(raw, base, future)
                except (OSError, ValueError):
                    destination = None
            else:
                # Dokumentmarker können Anzeigename und tatsächlichen Pfad trennen.
                # Zuerst den vollständigen Pfad prüfen: Dateinamen dürfen „ — “ enthalten.
                try:
                    destination = target(raw, base, future)
                except (OSError, ValueError):
                    if match.group('kind') != 'Dokument' or ' — ' not in raw:
                        raise
                    destination = target(raw.rsplit(' — ', 1)[1].strip().strip('„“”«»\"\''), base, future)
        elif match.group('label') is not None:
            label = match.group(0) if literal else match.group('label')
            destination = target(match.group('dest'), base, future)
        elif match.group('code') is not None:
            code = match.group('code')
            label = match.group(0) if literal else code
            candidate = base / code
            if code.startswith(('/', '~/','https://','http://')) or candidate.exists():
                try:
                    destination = target(code, base, future)
                except (OSError, ValueError):
                    destination = None  # z. B. Pfad mit Leerzeichen, an der Wortgrenze abgeschnitten
        else:
            label = label.rstrip('.,;:')
            tail = match.group(0)[len(label):]
            if label.startswith(('/', '~/','https://','http://')) or (base / label).exists():
                try:
                    destination = target(label, base, future)
                except (OSError, ValueError):
                    destination = None  # nicht existierender oder abgeschnittener Pfad bleibt Klartext
        if destination:
            links.append(destination)
            shown = rtf(label)
            if formatting and not literal and match.group('label') is not None:
                shown, label = styled_label(label)
            encoded.append('{\\field{\\*\\fldinst HYPERLINK "' + rtf(destination) + '"}{\\fldrslt ' + shown + '}}')
        else:
            encoded.append(rtf(label))
        plain.append(label)
        encoded.append(rtf(tail))
        plain.append(tail)
        cursor = match.end()
    encoded.append(rtf(line[cursor:]))
    plain.append(line[cursor:])
    return ''.join(encoded), ''.join(plain)


def styled_label(label):
    """Fett in Beschriftungen, ohne aus ihrem Text weitere Links zu erzeugen."""
    encoded, plain, cursor = [], [], 0
    for match in TOKEN.finditer(label):
        gap = label[cursor:match.start()]
        encoded.append(rtf(gap))
        plain.append(gap)
        raw = match.group(0)
        if match.group('bold') is not None:
            raw = raw[2:-2]
            encoded.append('{\\b ' + rtf(raw) + '}')
        else:
            encoded.append(rtf(raw))
        plain.append(raw)
        cursor = match.end()
    encoded.append(rtf(label[cursor:]))
    plain.append(label[cursor:])
    return ''.join(encoded), ''.join(plain)


def table_cells(line):
    """Pipe-Zellen; Pipes in Inline-Code und maskierte Pipes bleiben Inhalt."""
    if '|' not in line:
        return None
    cells, part = [], []
    ticks = ''
    index = 0
    while index < len(line):
        char = line[index]
        if char == '\\' and index + 1 < len(line) and line[index + 1] == '|':
            part.append('|')
            index += 2
            continue
        if char == '`':
            end = index
            while end < len(line) and line[end] == '`':
                end += 1
            run = line[index:end]
            if not ticks:
                ticks = run
            elif ticks == run:
                ticks = ''
            part.append(run)
            index = end
            continue
        if char == '|' and not ticks:
            cells.append(''.join(part).strip())
            part = []
        else:
            part.append(char)
        index += 1
    cells.append(''.join(part).strip())
    if line.lstrip().startswith('|'):
        cells = cells[1:]
    if line.rstrip().endswith('|'):
        cells = cells[:-1]
    return cells if len(cells) >= 2 else None

def project_base(source, explicit=None):
    """Git-Projektwurzel (auch Worktree-.git-Datei), sonst Quellverzeichnis."""
    if explicit:
        base = Path(explicit).expanduser().resolve(strict=True)
        if not base.is_dir():
            raise ValueError('Projektwurzel muss ein Verzeichnis sein')
        return base
    for parent in source.parents:
        if (parent / '.git').exists():
            return parent
    return source.parent


def document(body, extra_fonts=""):
    """Black on gold at 18 pt for input outside explicit paragraph groups."""
    return ('{\\rtf1\\ansi\\deff0\\uc1{\\fonttbl{\\f0 Helvetica;}' + extra_fonts + '}'
            '{\\colortbl;\\red255\\green231\\blue153;\\red0\\green0\\blue0;}'
            '{\\stylesheet{\\s0\\f0\\fs36' + GOLD + ' Normal;}}'
            '\\f0\\fs36' + GOLD + '\n' + ''.join(body) + '}').encode('ascii')


def render(source, output, project_root=None):
    given = Path(source).expanduser().absolute()
    source = Path(source).resolve(strict=True)
    if Path(output).exists() or Path(output).is_symlink():
        raise FileExistsError(f'Existing answer document protected: {output}')
    base = project_base(source, project_root)
    future = Path(output).resolve()
    lines = source.read_text(encoding='utf-8').splitlines()
    # Die erste Zeile nennt den Pfad der RTF.
    if lines and lines[0].strip().strip('`') in (str(source), str(given)):
        lines[0] = str(future)
    body, visible, links = [], [], []
    fence = None
    user_original = False
    answer_continuation = False
    table_skip = set()
    for index, line in enumerate(lines):
        if index in table_skip:
            continue
        continuation_for_line = answer_continuation
        answer_continuation = False
        if fence is None and not user_original and line == '<!-- answer:end -->':
            continue
        # Originalblöcke erhalten jede Zeile wörtlich, auch Markdown und Pfadangaben.
        # Marker in normalen Codeblöcken bleiben dagegen sichtbare Beispiele.
        if fence is None and line == '<!-- user-original:start -->':
            if user_original:
                raise ValueError('Nested user-original block')
            user_original = True
            continue
        if fence is None and line == '<!-- user-original:end -->':
            if not user_original:
                raise ValueError('Unmatched user-original end')
            user_original = False
            continue
        if user_original:
            body.append('{\\pard' + RESET + '\\fs36' + GOLD + ' ' + rtf(line) + '\\par}\n')
            visible.append(line)
            continue
        boundary = re.match(r'^\s*(`{3,}|~{3,})(.*)$', line)
        if boundary and fence is None:
            fence = boundary.group(1)
            continue
        if boundary and fence and boundary.group(1)[0] == fence[0] and len(boundary.group(1)) >= len(fence) and not boundary.group(2).strip():
            fence = None
            continue
        if fence:
            body.append('{\\pard' + RESET + '\\fs30 ' + rtf(line) + '\\par}\n')
            visible.append(line)
            continue
        # Tabellen als beschriftete Absätze: lange Zellen umbrechen natürlich,
        # ohne rohe Markdown-Trennzeilen. Nutzerantworten bleiben wörtlich.
        cells = table_cells(line)
        separator = table_cells(lines[index + 1]) if index + 1 < len(lines) else None
        if (not continuation_for_line and not line.startswith('>>>') and cells and separator
                and len(cells) == len(separator)
                and all(re.fullmatch(r':?-{3,}:?', cell) for cell in separator)):
            table_lines = [' · '.join(cells)]
            table_skip.add(index + 1)
            for row_index in range(index + 2, len(lines)):
                row = table_cells(lines[row_index])
                if not row or len(row) != len(cells) or lines[row_index].startswith('>>>'):
                    break
                table_skip.add(row_index)
                table_lines.append('; '.join(f'{label}: {value}' if label else value
                                             for label, value in zip(cells, row)))
            for table_line in table_lines:
                encoded, plain = inline(table_line, base, links, future)
                body.append('{\\pard' + RESET + '\\fs36 ' + encoded + '\\par}\n')
                visible.append(plain)
            continue
        heading = re.match(r'^(#{1,6})\s+(.*)', line)
        if heading:
            line = heading.group(2)
        if re.match(r'^> Ich habe das Handoff (?:bearbeitet|beantwortet):', line):
            line = line[2:]
        # Kopierzeile ist eine ungeteilte Pfadangabe, auch mit Leerzeichen.
        # HF-06 schreibt „bearbeitet“ vor; „beantwortet“ bleibt
        # für ältere Handoffs gültig (Website-Sessions 02.10.2026).
        copyline = re.match(r'^(Ich habe das Handoff (?:bearbeitet|beantwortet): )(.+)$', line)
        if copyline:
            raw = copyline.group(2).strip('`')
            destination = target(raw, base, future)
            links.append(destination)
            plain = copyline.group(1) + raw
            encoded = rtf(copyline.group(1)) + '{\\field{\\*\\fldinst HYPERLINK "' + rtf(destination) + '"}{\\fldrslt ' + rtf(raw) + '}}'
        else:
            encoded, plain = inline(line, base, links, future,
                                    formatting=not (line.startswith('>>>') or continuation_for_line),
                                    literal=line.startswith('>>>') or continuation_for_line)
        style = '\\fs48\\b ' if heading else '\\fs36 '
        is_answer_marker = line.startswith('>>>')
        is_answer = is_answer_marker or (continuation_for_line and not heading)
        if is_answer:
            # Auch Antwortzeilen starten mit \plain: sonst leckt Fettdruck einer
            # vorangegangenen Ueberschrift in das Antwortfeld.
            style = RESET + style + GOLD + ' '
        else:
            style = RESET + style
        body.append('{\\pard' + style + encoded + '\\par}\n')
        visible.append(plain)
        answer_continuation = is_answer and bool(line.strip())
    if user_original:
        raise ValueError('Unclosed user-original block')
    data = document(body)
    fields = re.findall(rb'\\fldinst HYPERLINK "([^"\r\n]+)"', data)
    if [f.decode('ascii') for f in fields] != links:
        raise ValueError('RTF hyperlink field verification failed')
    with tempfile.TemporaryDirectory(prefix='handoff-rtf-') as tmp:
        check = Path(tmp) / 'check.rtf'
        check.write_bytes(data)
        text = subprocess.run(['textutil','-convert','txt','-stdout',str(check)],
                              check=True, capture_output=True).stdout.decode('utf-8')
        if text.rstrip('\n') != '\n'.join(visible).rstrip('\n'):
            raise ValueError('RTF plain-text roundtrip differs')
    publish_new(output, data)
    print(f'{Path(output).absolute()} — text roundtrip and {len(links)} hyperlink fields verified; viewer QA pending')


# Editable inbox. Keep text literal, with link ranges separate so repeated
# labels, pasted links and Markdown syntax survive edits without guessing.
@dataclass(frozen=True)
class Paragraph:
    text: str
    links: tuple = ()
    # Cocoa returns visible text and fields. Only those two participate in
    # comparisons. Source and styles follow unchanged paragraphs through edits.
    markdown: str = field(default=None, compare=False)
    role: str = field(default='', compare=False)
    spans: tuple = field(default=(), compare=False)


def plaintext(data):
    result = subprocess.run(['textutil', '-format', 'rtf', '-convert', 'txt', '-stdin', '-stdout'],
                            input=data, capture_output=True, check=True)
    text = result.stdout.decode('utf-8')
    if result.stderr or '\ufffc' in text or '\ufffd' in text or '\x00' in text:
        raise ValueError('RTF enthält nicht lesbaren Text oder einen Anhang.')
    return text


def inbox_read(data):
    """Let Cocoa decode both the original and a copy with exposed link fields."""
    if not data.startswith(b'{\\rtf'):
        raise ValueError('Keine RTF-Datei.')
    if re.search(rb'(?<!\\)\\(?:pict|object|objdata|NeXTGraphic|shppict|bin)\b', data):
        raise ValueError('Bild oder Objekt im RTF. Bitte als Text oder Pfad sichern.')
    # Insert unique delimiters around each instruction and result. In particular
    # Cocoa writes an extra group inside fldinst and may style the label itself.
    tag = uuid.uuid4().hex
    start, middle, end = (tag.encode()+c for c in (b'A', b'B', b'C'))
    stack, chunks, cursor, fields = [], [], 0, 0
    tokens = rb'\\[\\{}]|[{}]|\\(?:field|(?:\*\\)?fldinst|fldrslt)\b ?'
    for m in re.finditer(tokens, data):
        token = m[0].rstrip()
        if token == b'{':
            stack.append(False)
            continue
        if not stack:
            raise ValueError('Text außerhalb des RTF.')
        if token == b'}':
            if not stack.pop():
                if not stack and data[m.end():].strip():
                    raise ValueError('Zusätzlicher Text hinter dem RTF. Bitte prüfen.')
                continue
            replacement = end+b'}'
        elif token == b'\\field':
            stack[-1] = True
            fields += 1
            replacement = start
        elif token in (b'\\*\\fldinst', b'\\fldinst'):
            replacement = b''
        elif token == b'\\fldrslt':
            replacement = middle
        else:
            continue
        chunks.extend((data[cursor:m.start()], replacement))
        cursor = m.end()
    if stack:
        raise ValueError('Unvollständiges RTF.')
    plain = plaintext(data)
    marked = plaintext(b''.join(chunks)+data[cursor:]) if fields else plain
    pattern = tag+r'A\s*HYPERLINK\s+(?:"([^"]+)"|(\S+?))\s*'+tag+'B(.*?)'+tag+'C'
    rows, line, links = [], '', []
    def add(text, href=None):
        nonlocal line, links
        for i, part in enumerate(text.split('\n')):
            if i:
                rows.append(Paragraph(line, tuple(links)))
                line, links = '', []
            if href and part:
                links.append((len(line), len(line)+len(part), href))
            line += part
    cursor = 0
    for m in re.finditer(pattern, marked, re.S | re.I):
        add(marked[cursor:m.start()])
        url = m[1] or m[2]
        if urlsplit(url).scheme.lower() not in ('http', 'https', 'file', 'mailto') or not m[3]:
            raise ValueError('Nicht unterstütztes Linkziel: '+url)
        add(m[3], url)
        cursor = m.end()
        fields -= 1
    add(marked[cursor:])
    if line:
        rows.append(Paragraph(line, tuple(links)))
    if fields or tag in marked[cursor:] or '\n'.join(r.text for r in rows) != plain.removesuffix('\n'):
        raise ValueError('RTF-Text oder Linkfelder nicht verlustfrei lesbar.')
    return rows


# Keep automatic links independent of Markdown. Literal user text never passes
# through the reply parser, even when it replaces an earlier formatted reply.
INBOX_LINK = re.compile(
    r'⟦[^⟧:\n]+:\s*(?P<marked>[^⟧]+)⟧'
    r'|(?:https?://|file://)[^\s<>"`⟧]+'
    r'|(?<![\w/.-])(?:/|~/)[^\s<>"`⟧]+'
    r'|(?<![\w/.-])[\w./-]+\.(?:md|rtf|txt|sh|py|swift|json|csv|html|png|jpg|jpeg|pdf|plist|yml|yaml)\b')
REPLY_TOKEN = re.compile(
    r'(?P<bold>\*\*(?=\S).+?(?<=\S)\*\*)'
    r'|\[(?P<label>[^\]\n]+)\]\((?P<dest><[^>\n]+>|(?:[^()\s]|\([^()]*\))+)\)'
    r'|`(?P<code>[^`]+)`')


def inbox_target(raw, path):
    try:
        return target(raw, path.parent, path) if raw else None
    except (ValueError, OSError, RuntimeError):
        return None


def inbox_links(row, path):
    if row.text == str(path) and not row.links:
        return replace(row, links=((0, len(row.text), path.as_uri()),))
    links = list(row.links)
    # Pasted fields and explicit reply labels take precedence over auto-links.
    for m in INBOX_LINK.finditer(row.text):
        if any(a < m.end() and b > m.start() for a, b, _ in row.links):
            continue
        if m['marked']:
            raw = m['marked'].strip().strip('„“”«»"\'')
            stop = m.end()
        else:
            raw = m[0].rstrip('.,;:!?»”’')
            for left, right in ('()', '[]'):
                while raw.endswith(right) and raw.count(right) > raw.count(left):
                    raw = raw[:-1]
            stop = m.start()+len(raw)
        url = inbox_target(raw, path)
        if not url and m['marked'] and ' — ' in raw:
            url = inbox_target(raw.rsplit(' — ', 1)[1], path)
        if url:
            links.append((m.start(), stop, url))
    return replace(row, links=tuple(sorted(links)))


def reply_paragraph(source, path):
    """Compile one agent line into literal text, style ranges and link ranges."""
    role, line = 'reply', source
    if line.strip() == '---':
        line = ''
    elif heading := re.match(r'^#{1,6}\s+', line):
        role, line = 'heading', line[heading.end():]
    elif re.match(r'^(?:- |\d+\. )', line):
        role = 'list'
        if line.startswith('- '):
            line = '• '+line[2:]
    text, spans, links = '', [], []

    def append(fragment, labels=True):
        nonlocal text
        cursor = 0
        for match in REPLY_TOKEN.finditer(fragment):
            text += fragment[cursor:match.start()]
            start, url = len(text), None
            if match['bold']:
                append(match[0][2:-2], labels)
                spans.append((start, len(text), 'bold'))
            elif match['code']:
                text += match['code']
                spans.append((start, len(text), 'code'))
                if labels:
                    url = inbox_target(match['code'], path)
            elif labels:
                append(match['label'], False)
                url = inbox_target(match['dest'], path)
            else:
                text += match[0]
            if url and len(text) > start:
                links.append((start, len(text), url))
            cursor = match.end()
        text += fragment[cursor:]

    append(line)
    return Paragraph(text, tuple(links), source, role, tuple(spans))


def inbox_inline(row):
    def styled(start, end):
        parts, cursor = [], start
        # Split runs at style boundaries, including styles inside a link.
        cuts = {end}
        for a, b, _ in row.spans:
            cuts.update(x for x in (a, b) if start < x < end)
        for stop in sorted(cuts):
            piece = rtf(row.text[cursor:stop])
            for a, b, style in row.spans:
                if a <= cursor < b:
                    piece = ('{\\b ' if style == 'bold' else '{\\f1 ') + piece + '}'
            parts.append(piece)
            cursor = stop
        return ''.join(parts)

    parts, cursor = [], 0
    for a, b, url in row.links:
        parts.extend((styled(cursor, a), '{\\field{\\*\\fldinst HYPERLINK "'+rtf(url)
                      +'"}{\\fldrslt '+styled(a, b)+'}}'))
        cursor = b
    parts.append(styled(cursor, len(row.text)))
    return ''.join(parts)


def inbox_render(rows, gold, path, *, autolink=True):
    body = []
    if autolink:
        rows = [inbox_links(row, path) for row in rows]
    styles = {'rule': r'\sb360\sa120', 'heading': r'\sb180\b', 'section': r'\sb180\b',
              'label': r'\sb140\sa60\b', 'list': r'\li720\fi-360'}
    for i, row in enumerate(rows):
        style = r'\fs36' + (r'\b' if i == 2 else styles.get(row.role, ''))
        if i in gold or row.text.startswith(('>>>Userantwort:', '❗ ')) or (
                row.role != 'quote' and row.text.startswith('>>>')):
            style = r'\fs36'+GOLD
        body.append('{\\pard'+RESET+style+' '+inbox_inline(row)+'\\par}\n')
    data = document(body, r'{\f1\fmodern Menlo;}')
    if inbox_read(data) != rows:
        raise ValueError('RTF-Rückprüfung von Text und Links fehlgeschlagen.')
    return data, rows


if __name__ == '__main__':
    try:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument('source')
        parser.add_argument('output', nargs='?')
        parser.add_argument('--project-root', help='Basis relativer Dokumentlinks; sonst nächste Git-Wurzel')
        args = parser.parse_args()
        render(args.source, args.output or str(Path(args.source).with_suffix('.rtf')), args.project_root)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f'FAILED: {error}', file=sys.stderr)
        sys.exit(2)
