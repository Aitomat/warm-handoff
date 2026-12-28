#!/usr/bin/env python3
"""Optionaler Claude-Code-Hook für Zwischenrufe / optional Claude Code hook.

zwischenrufe-hook.py prompt   UserPromptSubmit: Uhrzeit und ungelesene Zwischenrufe in den Kontext
zwischenrufe-hook.py stop     Stop: einmal erinnern, wenn Gelesenes unbeantwortet ist oder die Eingangsmarke fehlt

Eingang: $ZWISCHENRUFE_DATEI, sonst die jüngste _zwischenrufe-*.rtf oder .md im Projektstamm.
WARM_HANDOFF_HOOKS=aus schaltet ab (für Arbeiter-Sitzungen, die nicht antworten sollen).
Fehler halten nie eine Sitzung auf: im Zweifel endet der Hook still mit Exit 0.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

SKRIPT = Path(__file__).resolve().parents[2] / "scripts" / "zwischenrufe.sh"
# Claude Code kürzt Hook-Text ab 10.000 Zeichen.
GRENZE = 8000


def eingang(daten):
    fest = os.environ.get("ZWISCHENRUFE_DATEI")
    if fest:
        return Path(fest) if Path(fest).is_file() else None
    stamm = Path(os.environ.get("CLAUDE_PROJECT_DIR") or daten.get("cwd") or ".")
    dateien = [p for p in stamm.glob("_zwischenrufe-*")
               if p.suffix in (".rtf", ".md") and p.is_file() and not p.is_symlink()]
    return max(dateien, key=lambda p: (p.stat().st_mtime_ns, p.suffix == ".rtf"), default=None)


def rufe(befehl, datei):
    lauf = subprocess.run(["bash", str(SKRIPT), befehl, str(datei)], stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, timeout=15)
    return lauf.returncode, (lauf.stdout or lauf.stderr).strip()


def merkzettel(daten, art):
    ordner = Path(os.environ.get("WARM_HANDOFF_STATE")
                  or Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "warm-handoff")
    ordner.mkdir(parents=True, exist_ok=True, mode=0o700)
    sitzung = hashlib.sha256(str(daten.get("session_id", "")).encode()).hexdigest()[:16]
    return ordner / f"hook-{sitzung}.{art}"


def prompt(daten, datei):
    zeilen = [f"Uhrzeit: {datetime.datetime.now():%d.%m.%Y-%H:%M}"]
    if datei:
        code, befund = rufe("pruefen", datei)
        if code == 4:
            _, text = rufe("zeigen", datei)
            if len(text) > GRENZE:
                text = text[:GRENZE] + "\n[gekürzt, Rest mit „lesen“]"
            zeilen += [f"Ungelesene Zwischenrufe in {datei}:", text, "",
                       f'Zuerst bearbeiten: bash "{SKRIPT}" lesen "{datei}", danach antworten.']
            merkzettel(daten, "gezeigt").write_text(str(datei), encoding="utf-8")
        elif code in (2, 3):
            zeilen.append(f"Zwischenrufe in {datei} prüfen: {befund}")
        elif code in (5, 6):
            zeilen.append(f"Zwischenrufe in {datei}: gelesen, aber unbeantwortet oder ohne Eingangsmarke.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                             "additionalContext": "\n".join(zeilen)}}, ensure_ascii=False))


def stop(daten, datei):
    if daten.get("stop_hook_active") or not datei:
        return
    code, befund = rufe("pruefen", datei)
    gezeigt = merkzettel(daten, "gezeigt")
    vorgelegt = gezeigt.exists() and gezeigt.read_text(encoding="utf-8") == str(datei)
    # Ungelesenes (4) zählt nur, wenn der Prompt-Hook es dieser Sitzung vorgelegt hat
    # oder ein früher gelesener Teil noch offen ist.
    if code not in (4, 5, 6) or (code == 4 and not vorgelegt and "beantwortet" not in befund and "fehlt" not in befund):
        return
    # Je Dateistand höchstens eine Erinnerung; erst merken, dann melden.
    stand = hashlib.sha256(datei.read_bytes()).hexdigest()
    zettel = merkzettel(daten, "erinnert")
    if zettel.exists() and zettel.read_text(encoding="utf-8") == stand:
        return
    zettel.write_text(stand, encoding="utf-8")
    print(json.dumps({"decision": "block", "reason": (
        f"Zwischenrufe noch offen ({datei}): {' '.join(befund.split())} "
        f'Mit bash "{SKRIPT}" lesen und antworten abschließen; das Skript setzt die Eingangsmarke.')},
        ensure_ascii=False))


def main():
    if os.environ.get("WARM_HANDOFF_HOOKS") == "aus":
        return
    try:
        daten = json.load(sys.stdin)
        {"prompt": prompt, "stop": stop}[sys.argv[1]](daten, eingang(daten))
    except Exception as fehler:  # noqa: BLE001 - ein Hook darf die Sitzung nie blockieren
        print(f"zwischenrufe-hook: {fehler}", file=sys.stderr)


if __name__ == "__main__":
    main()
