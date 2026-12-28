#!/bin/bash
# Alter Name, nur noch Verweis auf zwischenrufe.sh antworten.
# Aufruf wie bisher: zwischenrufe-antwort.sh <DATEI.rtf|DATEI.md> "<text>"|- [--keine-neuen]
# Vorher muss „zwischenrufe.sh lesen“ gelaufen sein; „--keine-neuen“ erkennt das Skript selbst.
set -euo pipefail
[ "$#" -ge 2 ] || { echo 'Aufruf: zwischenrufe-antwort.sh <DATEI.rtf|DATEI.md> "<text>"|-' >&2; exit 2; }
ZIEL="$(cd "$(dirname "$0")" && pwd -P)/zwischenrufe.sh"
if [ "$2" = '-' ]; then exec bash "$ZIEL" antworten "$1" -; fi
printf '%s\n' "$2" | bash "$ZIEL" antworten "$1" -
