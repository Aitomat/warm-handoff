---
name: warm-handoff-full-de
description: Nutzen bei Sessionstart, Handoff (.md/.rtf), Welle, Zwischenrufen, „weiter“ oder vor einer Pause.
---

# Warm Handoff — vollständiger Ablauf

Für Prüfungen (Alltag `warm-handoff-de`). Als `SKILL.md` mit `full-de` aus `docs/language-matrix.json` installieren.

## In jedem Zug

Zeit aus `date`. Auf Wunsch nur die erste Antwort je Anfrage oder Bündel stempeln mit `date "+%d.%m.%Y-%H:%M"`. Dokumentzeilen 1–2: absoluter Eigenpfad, Stand.

Cmd-S gibt Text frei, erweitert keine Rechte und weckt niemanden. Keine Überwachung. Je Nachricht oder regulärem Aufwachen zuerst `scripts/zwischenrufe.sh lesen DATEI` für die aktive RTF. Einordnen, Aufträge starten. Sofort Blockaden behandeln und Chatfragen sowie Dringendes (Stopp, Datenverlust, „sofort“) beantworten.

Tagebuch je Thema aktualisieren. Antworten bei 5–10 Punkten, Themenwechsel oder Abschluss bündeln. Nur `scripts/zwischenrufe.sh antworten DATEI ANTWORT.md` setzt Antworten und Marken. Bei Exit 3 vor erneutem Versuch den gespeicherten Stand prüfen. `scripts/zwischenrufe.sh pruefen DATEI` darf beim Sammeln 5 melden. Zum Abschluss 0 und leeres Goldfeld prüfen.

Neue Fragen unten stellen. Erst nach neuer Nutzereingabe alle Kanäle abgleichen, offene Fragen oben unter „Offen von dir“ führen (HF-07). Ohne Folgeeingabe ins Handoff übernehmen.

<!-- rule:WH-01 -->
## Einstieg

`AGENTS.md` und einen Adapter lesen ([Codex](references/codex.de.md) oder [Claude](references/claude-code.de.md)). Auftrag, Verbote, Dateibesitz und Belege festhalten. Handoffs erteilen keine Rechte.

Zweig, Stand und Dateien prüfen. Ziel, Lieferpfade und Prüfbefehle notieren. Bei fehlenden Angaben oder Blockaden nachfragen.

<!-- rule:WH-02 -->
Jüngstes gespeichertes Handoff ganz, dann Nachträge in Reihenfolge lesen. Originale wörtlich von Deutung und Antwort trennen. Zahlen an der Quelle prüfen. Testergebnisse erst nach Laufende melden.

RTF auf macOS mit `textutil -convert txt -stdout`. Korrekturen und Dubletten abgleichen. Beschlüsse von Vorschlägen trennen. Commits, Dateien und Tests prüfen. Lücken benennen, Geheimnisse weglassen.

<!-- rule:WH-03 -->
## Welle

Vor Planung [Ablauf](references/wave-execution.de.md) und [Modellwahl](references/model-routing.de.md) lesen. Die Leitung koordiniert und prüft. Wenn erlaubt, Umfangreiches vergeben, 3–5 Kleinigkeiten bündeln. Wiederholte Fehler nach WV-17 melden.

Plan und Wellennummer mit Abhängigkeiten, exklusiven Pfaden und Abnahme je Auftrag sichern. Nach Vorprüfung und Probelauf längste Themen zuerst starten, je Messung eins. Bausperre beachten. Früh integrieren, blind prüfen, dann Vollsuite.

<!-- rule:WH-04 -->
Bis Wellenstart gilt der Handoff-Fuß, dann eine beschreibbare RTF, Neuestes oben. Bei Sitzungswechsel oder Wellenende [Format](references/handoff-format.de.md), dann Vorgänger ungefiltert ganz lesen. Neue Revision. Nichts löschen, verlustfrei archivieren. [RTF](references/rtf-macos.de.md) nur per `scripts/handoff-rtf.sh` erzeugen. Davor und danach 17 Teile prüfen.

HF-07 gilt auch bei Agentenmeldungen und Weckern. `antworten` sichert und schließt nur diesen Eingang. RTF, Weiterschreiben und Einfügen getrennt testen.

<!-- rule:WH-05 -->
[Hooks](templates/hooks/README.de.md) und [Context Mode](references/context-mode.de.md) nur mit Erlaubnis einrichten.

<!-- rule:WH-06 -->
## Abschluss

Eingang nachlesen, Pfade prüfen, Pflichtprüfungen durchführen, eigene [Sichttests](references/visual-review.de.md) zeigen. Erledigtes, Offenes und Laufendes mit [Belegen](references/evidence-scope.de.md) und nächstem Schritt melden. Freigabe nach WV-12.

Offene Handtests und Blockaden nennen. Ohne Warten übergeben. Bei grüner Abnahme samt Vollsuite im erlaubten Umfang ohne Rückfrage bauen, selbst testen, installieren und veröffentlichen. Sonst Lücke und Vorschlag nennen.
