#!/usr/bin/env bash
set -euo pipefail
# Sole generation entry point for handoff RTFs. For interjections use zwischenrufe.sh.
# Einziger Erzeugungseinstieg für Handoff-RTFs. Für Zwischenrufe dient zwischenrufe.sh.
# render_rtf.py owns the black-on-gold 18 pt state and output verification.
exec python3 "$(dirname "$0")/render_rtf.py" "$@"
