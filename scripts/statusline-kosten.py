#!/usr/bin/env python3
# statusline-kosten.py — API-Gegenwert einer Claude-Code-Sitzung für die Statuszeile, inkrementell.
#
# Warum (31.10.2026): Die frühere Fassung las bei jedem Zeichnen der Statuszeile die GANZE
# Sitzungsdatei. Bei 909 MB waren das 37 s auf einem Kern bei 100 % — pro Zug. Diese Fassung
# merkt sich Byte-Position und Summen in einer Cache-Datei und liest nur angehängte Zeilen: 0,5 s.
#
# Aufruf: statusline-kosten.py <sitzung.jsonl> [cache-datei]   → druckt z. B. "~$12.34"
# Auf einem Abo wird nichts davon abgerechnet; die Zahl misst, was das Kontingent belastet.
import json, os, sys

def main():
    if len(sys.argv) < 2:
        return
    sess = sys.argv[1]
    cache = sys.argv[2] if len(sys.argv) > 2 else "/tmp/claude-statusline-kosten-" + os.path.basename(sess).removesuffix(".jsonl")
    try:
        with open(cache) as c:
            pos, ein, aus, cw, cr = (int(x) for x in c.read().split())
    except Exception:
        pos = ein = aus = cw = cr = 0
    if os.path.getsize(sess) < pos:          # Datei neu oder kleiner -> von vorn
        pos = ein = aus = cw = cr = 0
    with open(sess, "rb") as f:
        f.seek(pos)
        neu = f.read()
    ende = neu.rfind(b"\n") + 1              # nur vollständige Zeilen verbuchen
    pos += ende
    for z in neu[:ende].decode("utf-8", "ignore").splitlines():
        try:
            u = (json.loads(z).get("message") or {}).get("usage")
        except Exception:
            continue
        if not u:
            continue
        ein += u.get("input_tokens", 0); aus += u.get("output_tokens", 0)
        cw += u.get("cache_creation_input_tokens", 0); cr += u.get("cache_read_input_tokens", 0)
    tmp = cache + ".tmp"
    with open(tmp, "w") as c:
        c.write(f"{pos} {ein} {aus} {cw} {cr}")
    os.replace(tmp, cache)
    # Opus-Listenpreise je 1 Mio. Token: Eingabe 15 / Ausgabe 75 / Cache schreiben 18,75 / Cache lesen 1,50
    d = (ein * 15 + aus * 75 + cw * 18.75 + cr * 1.5) / 1_000_000
    if d >= 0.01:
        print(f"~${d:.2f}")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
