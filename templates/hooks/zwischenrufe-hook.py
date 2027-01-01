#!/usr/bin/env python3
"""Optionaler Claude-Code-Hook für Zwischenrufe / optional Claude Code hook.

zwischenrufe-hook.py prompt   UserPromptSubmit: Uhrzeit und ungelesene Zwischenrufe in den Kontext
zwischenrufe-hook.py stop     Stop: einmal erinnern, wenn Gelesenes unbeantwortet ist oder die Eingangsmarke fehlt

Eingang: feste RTF oder eindeutiger Projekteingang. Mehrere aktuelle nur auflisten.
WARM_HANDOFF_HOOKS=aus schaltet ab (für Arbeiter-Sitzungen, die nicht antworten sollen).
Fehler halten nie eine Sitzung auf: im Zweifel endet der Hook still mit Exit 0.
"""
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys

SKRIPT = Path(__file__).resolve().parents[2] / "scripts" / "zwischenrufe.sh"
GRENZE = 8000
FRISCH = 2 * 24 * 3600
SAMMELN = ("Antworten sammeln bis 5–10 Punkte, Themenwechsel oder Abschluss. "
           "Chatfragen und Dringendes sofort beantworten.")


def eingaenge(daten):
    fest = os.environ.get("ZWISCHENRUFE_DATEI")
    if fest:
        datei = Path(fest)
        return [datei] if datei.suffix == ".rtf" and datei.is_file() and not datei.is_symlink() else []
    stamm = Path(os.environ.get("CLAUDE_PROJECT_DIR") or daten.get("cwd") or ".")
    dateien = sorted((-p.stat().st_mtime_ns, p) for p in stamm.glob("_zwischenrufe-*")
                     if p.suffix in (".rtf", ".md") and not p.is_symlink() and p.is_file())
    if not dateien:
        return []
    # Measure from the newest save, so a pause never hides the active inbox.
    grenze = dateien[0][0] + FRISCH * 1_000_000_000
    return [p for zeit, p in dateien if zeit <= grenze]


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


def prompt(dateien):
    zeit = subprocess.check_output(["date", "+%d.%m.%Y-%H:%M"], text=True).strip()
    zeilen = [f"Uhrzeit: {zeit}"]
    if len(dateien) > 1:
        zeilen.append("Mehrere Zwischenrufe-Dateien, jüngste zuerst. Setze ZWISCHENRUFE_DATEI auf die aktive RTF.")
        zeilen.extend(map(str, dateien))
    elif dateien:
        datei = dateien[0]
        code, befund = rufe("pruefen", datei)
        if code == 4:
            _, text = rufe("zeigen", datei)
            if len(text) > GRENZE:
                text = text[:GRENZE] + "\n[gekürzt, Rest mit „lesen“]"
            befehl = shlex.join(["bash", str(SKRIPT), "lesen", str(datei)])
            zeilen += [f"Ungelesene Zwischenrufe in {datei}:", text, "", befehl,
                       "Bitte einordnen, lesen und Aufträge starten, gesammelt antworten. " + SAMMELN]
        elif code == 5:
            zeilen.append(f"Zwischenrufe in {datei} bereits gelesen. " + SAMMELN)
        elif code:
            zeilen.append(f"Zwischenrufe in {datei} prüfen: {befund}")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                             "additionalContext": "\n".join(zeilen)}}, ensure_ascii=False))


def stop(daten, datei):
    if daten.get("stop_hook_active") or not datei:
        return
    code, _ = rufe("pruefen", datei)
    if code not in (5, 6):
        return
    # Exklusiv anlegen, auch zwei gleichzeitige Stop-Ereignisse melden nur einmal.
    stand = hashlib.sha256(os.fsencode(datei) + datei.read_bytes()).hexdigest()
    try:
        merkzettel(daten, stand).touch(mode=0o600, exist_ok=False)
    except FileExistsError:
        return
    hinweis = SAMMELN if code == 5 else "Bitte prüfe Marke und Eingabefeld beim nächsten Lesen."
    print(json.dumps({"systemMessage": f"Zwischenrufe ({datei}) · {hinweis}"}, ensure_ascii=False))


def main():
    if os.environ.get("WARM_HANDOFF_HOOKS") == "aus":
        return
    try:
        daten = json.load(sys.stdin)
        dateien = eingaenge(daten)
        if sys.argv[1] == "prompt":
            prompt(dateien)
        elif sys.argv[1] == "stop" and len(dateien) == 1:
            stop(daten, dateien[0])
    except Exception as fehler:  # noqa: BLE001 - ein Hook darf die Sitzung nie blockieren
        print(f"zwischenrufe-hook: {fehler}", file=sys.stderr)


if __name__ == "__main__":
    main()
