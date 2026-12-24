#!/bin/bash
# Zwischenrufe-Datei verlustfrei führen / keep the interjections file without losing input.
#
#   zwischenrufe.sh neu       DATEI.md [TITEL]   Datei mit Kopf und Endmarke anlegen, im Editor öffnen
#   zwischenrufe.sh lesen     DATEI.md           alles Neue zeigen und als gelesen merken
#   zwischenrufe.sh zeigen    DATEI.md           wie lesen, ohne sich etwas zu merken
#   zwischenrufe.sh antworten DATEI.md TEXT.md|- Antwort + Marken anhängen; bricht bei Neuem ab
#   zwischenrufe.sh pruefen   DATEI.md           Exit 0 = alles gelesen, beantwortet, Endmarke steht
#
# Exit: 0 gut · 2 Aufruf/Datei falsch · 3 nichts angehängt (Neues, nicht gelesen, Editor unklar)
#       pruefen: 4 ungelesen · 5 gelesen, aber unbeantwortet · 6 Endmarke fehlt
# ZEITMARKE im Antworttext wird durch die Uhrzeit ersetzt.
# Gemerkt wird unter ${WARM_HANDOFF_STATE:-~/.local/state/warm-handoff}, nie in der Datei selbst.
set -euo pipefail
export LC_ALL=C   # byteweise: Umlaute bleiben unberührt, auch auf Systemen ohne UTF-8-Locale
umask 077

MARKE='AB HIER NEUE ZWISCHENRUFE'
# Nur eine Zeile, die allein aus der Marke besteht. Zitiert der Nutzer sie im Satz, zählt sie nicht.
MARKE_RE="^[[:space:]#*_]*${MARKE}[[:space:]:*_]*\$"

hilfe() { sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2; }
[ "$#" -ge 2 ] || hilfe
BEFEHL="$1"; DATEI="$2"; shift 2
case "$DATEI" in *.md) ;; *) echo "Kein Markdown-Eingang: $DATEI" >&2; exit 2 ;; esac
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
  if [ "$WIEDER_AUF" = ja ]; then open -g -a TextEdit "$DATEI" </dev/null || true; fi
  if [ -d "$TMP" ]; then find "$TMP" -type f -delete; rmdir "$TMP" 2>/dev/null || true; fi
}
trap ende EXIT

marken() { grep -acE "$MARKE_RE" "$1" || true; }
glatt() { tr -d '[:space:]' < "$1"; }
gleich() { [ "$(glatt "$1")" = "$(glatt "$2")" ]; }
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
  cp "$DATEI" "$TMP/jetzt"
  local n; n="$(neues "$TMP/jetzt")"
  if [ -n "$n" ]; then printf '%s\n' "$n"; else echo 'Keine neuen Zwischenrufe.'; fi
  if [ "$1" = merken ]; then merke "$TMP/jetzt" "$GELESEN"; fi
  handoff_hinweis "$1"
}

# Sichert und schließt genau dieses Dokument in TextEdit, damit Getipptes nicht verloren geht.
editor_schliessen() {
  command -v osascript >/dev/null 2>&1 || return 0
  local laeuft stand
  laeuft="$(osascript -e 'application "TextEdit" is running' 2>/dev/null </dev/null)" || laeuft='?'
  case "$laeuft" in false) return 0 ;; true) ;; *) echo 'Editorzustand unbekannt, nichts angehängt.' >&2; return 1 ;; esac
  stand="$(LC_ALL=en_US.UTF-8 osascript - "$DATEI" 2>/dev/null <<'OSA'
on run argv
  set wanted to item 1 of argv
  with timeout of 20 seconds
    tell application "TextEdit"
      repeat with d in documents
        if path of d is wanted then
          close d saving yes
          return "geschlossen"
        end if
      end repeat
    end tell
  end timeout
  return "nicht offen"
end run
OSA
)" || stand='?'
  case "$stand" in
    geschlossen) WIEDER_AUF=ja ;;
    'nicht offen') ;;
    *) echo 'Editorzustand unbekannt, nichts angehängt.' >&2; return 1 ;;
  esac
}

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
  editor_schliessen || exit 3
  cp "$DATEI" "$TMP/jetzt"
  if ! gleich "$TMP/jetzt" "$GELESEN"; then
    echo 'ABBRUCH, nichts angehängt. Neues seit dem Lesen; erst „lesen“, dann Antwort ergänzen:' >&2
    neues "$TMP/jetzt"
    exit 3
  fi
  Z="$(date '+%d.%m.%Y, %H:%M')"
  if [ -n "$(neues "$TMP/jetzt")" ]; then NEUE=ja; else NEUE=nein; fi
  { sed "2s/^Stand: .*/Stand: $Z/" "$TMP/jetzt"
    printf '\n\n---\n\n'
    sed "s/ZEITMARKE/$Z/g" "$TMP/antwort"
    printf '\n\nNeue Zwischenrufe gelesen: %s\n\nZWISCHENRUFE BIS HIER BEARBEITET — %s\n\n%s\n\n>>> \n' "$NEUE" "$Z" "$MARKE"
  } > "$TMP/fertig"
  if ! cmp -s "$DATEI" "$TMP/jetzt"; then echo 'ABBRUCH: Datei hat sich gerade geändert. Erneut lesen.' >&2; exit 3; fi
  cat "$TMP/fertig" > "$DATEI"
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
