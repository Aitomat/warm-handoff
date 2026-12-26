#!/bin/bash
# Marked test pictures plus one silent review film / Markierte Testbilder und daraus ein stummer Film.
#
#   review-video.sh LIST.json FILM.mp4 [--title T] [--subtitle S] [--zoom auto|on|off] [--only 1,3]
#
# EN  Writes the marked pictures into the "output" folder of the list, the film (1920x1080, H.264) and,
#     next to it, FILM.json with number, text, picture, start and end (seconds) of every test.
#     Title 3 s, small picture 5 s, large window 7.5 s (whole, moving in, standing).
# DE  Schreibt die markierten Bilder in den Ordner "output" der Liste, den Film (1920x1080, H.264) und
#     daneben FILM.json mit Nummer, Text, Bild, Start und Ende (Sekunden) je Test.
#     Titel 3 s, kleines Bild 5 s, grosses Fenster 7,5 s (ganz, heranfahren, stehen).
#
# List format / Listenformat: swift mark-image.swift --help
# Needs / Braucht: macOS, Xcode command line tools (swiftc), ffmpeg with libx264.
# An existing film or FILM.json is never overwritten / Vorhandenes wird nie ueberschrieben.
# Exit: 0 ok, 1 failed / fehlgeschlagen, 2 wrong call / Aufruf falsch
set -euo pipefail

usage() { sed -n '2,18p' "$0" | sed 's/^# \{0,1\}//'; }
case "${1:-}" in -h|--help) usage; exit 0 ;; esac
[ "$#" -ge 2 ] || { usage >&2; exit 2; }
LIST="$1"; FILM="$2"; shift 2
case "$FILM" in *.mp4) ;; *) echo "Film must end in .mp4 / Film muss auf .mp4 enden: $FILM" >&2; exit 2 ;; esac
CARD=(); PICK=()
while [ "$#" -gt 0 ]; do
  [ "$#" -ge 2 ] || { echo "Value missing / Wert fehlt: $1" >&2; exit 2; }
  case "$1" in
    --title|--subtitle) CARD+=("$1" "$2") ;;
    --zoom|--only) PICK+=("$1" "$2") ;;
    *) echo "Unknown / Unbekannt: $1" >&2; exit 2 ;;
  esac
  shift 2
done
TIMES="${FILM%.mp4}.json"
[ -f "$LIST" ] || { echo "List not found / Liste fehlt: $LIST" >&2; exit 2; }
[ -d "$(dirname "$FILM")" ] || { echo "Folder not found / Ordner fehlt: $(dirname "$FILM")" >&2; exit 2; }
for target in "$FILM" "$TIMES"; do
  if [ -e "$target" ] || [ -L "$target" ]; then echo "Already exists / Existiert schon: $target" >&2; exit 1; fi
done
[ "$(uname -s)" = Darwin ] || { echo "macOS only, see references/visual-review.md / Nur macOS" >&2; exit 1; }
for tool in swiftc ffmpeg; do
  command -v "$tool" >/dev/null || { echo "Missing / Fehlt: $tool" >&2; exit 1; }
done

TMP="$(mktemp -d "${TMPDIR:-/tmp}/review-video.XXXXXX")"
trap 'find "$TMP" -type f -delete; rmdir "$TMP" 2>/dev/null || true' EXIT
swiftc -O "$(dirname "$0")/mark-image.swift" -o "$TMP/mark-image"
# ${X[@]+...}: the bash 3.2 of macOS treats an empty array as unset
"$TMP/mark-image" "$LIST" ${PICK[@]+"${PICK[@]}"}
"$TMP/mark-image" "$LIST" --film --timeline "$TMP/times.json" ${PICK[@]+"${PICK[@]}"} ${CARD[@]+"${CARD[@]}"} |
  ffmpeg -nostdin -hide_banner -loglevel error -f rawvideo -pix_fmt bgra -s 1920x1080 -r 30 -i pipe:0 -an \
    -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -c:v libx264 -preset medium -crf 18 -tag:v avc1 -movflags +faststart "$TMP/film.mp4"
mv -n "$TMP/film.mp4" "$FILM"
mv -n "$TMP/times.json" "$TIMES"
echo "$FILM"
echo "$TIMES"
