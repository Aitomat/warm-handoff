---
name: warm-handoff-full-de
description: Führt den vollständigen Warm-Handoff-Ablauf für verlustfreie Fortsetzungen, editierbare Übergabedokumente, belegorientiertes Modellrouting und autorisierte Multi-Agenten-Wellen aus.
---

# Warm Handoff — vollständiger Ablauf

Diese Variante führt ein und dient der Prüfung; für Routinerunden ist `warm-handoff-de` gedacht. Die Regel-IDs sind dieselben. Referenzlinks sind relativ zur Paketwurzel: Installiere diese Datei als `SKILL.md` zusammen mit den für `full-de` in `docs/language-matrix.json` genannten Ressourcen.

## In jedem Zug

1. **Stempel.** Die erste Antwort auf jede neue Nutzernachricht beginnt mit `Name, TT.MM.JJJJ-HH:MM` aus `date "+%d.%m.%Y-%H:%M"`. Der Nutzer erkennt daran den Start und zählt seine Anfragen.
2. **Zwischenrufe-Schleife.** Solange eine Zwischenrufe-Datei läuft, bei jeder Nachricht und jedem Aufwachen, auch durch Agentenmeldung oder Wecker:
   - `scripts/zwischenrufe.sh lesen DATEI`, bevor du handelst oder meldest. Es zeigt alles Neue, auch Text weiter oben, und merkt sich den Stand.
   - `scripts/zwischenrufe.sh antworten DATEI ANTWORT.md [--offen OFFEN.md]`. Exit 3 heißt: Es wurde keine Antwort geschrieben, meist weil seit dem Lesen etwas dazukam. Erneut lesen, Antwort ergänzen, wiederholen.
   - „Offen von dir“ (HF-07) enthält alle Nutzeraufgaben, Tests und Entscheidungen, einschließlich aller offenen Punkte aus dem Chat. Je Punkt angeben, was, warum, wo (klickbarer Link oder genauer Menüweg) und seit wann. Handoff erst bei Sitzungswechsel oder Wellenende. Nach jeder RTF-Antwort behält `kompakt` die drei jüngsten Antworten (HF-07).
   - `scripts/zwischenrufe.sh pruefen DATEI`. Der Zug endet erst mit Exit 0.

   Das Skript setzt „AB HIER NEUE ZWISCHENRUFE“ und die leere `>>>`-Zeile. Von Hand geschriebene Marken sind die häufigste Ursache verlorener Zwischenrufe.
3. **Gespeichertes gilt.** Cmd-S ist die Freigabe im Rahmen der bestehenden Autorisierung. Offene Nutzerdokumente lässt du unberührt; nur `antworten` sichert und schließt genau die Zwischenrufe-Datei, damit Getipptes erhalten bleibt, und legt es dir als neu vor. Speichern weckt nichts: keine Dateiwächter.
4. **Nichts verlieren.** Beantwortete Handoffs nie überschreiben, statt `rm` mit `mv` archivieren.
5. **Kopf jedes Dokuments:** Zeile 1 der eigene absolute Pfad, Zeile 2 der Stand aus `date`.
6. **Ein Handoff dokumentiert Absicht** und erteilt keine Rechte.

<!-- rule:WH-01 -->
## 1. Umfang feststellen

1. Lies die `AGENTS.md` des Repositorys, die gemeinsame Anweisungsdatei aller Agenten.
2. Bestimme das jüngste Handoff, die darin benannte Eingangsdatei und spätere Nutzernachrichten. Spätere Anweisungen präzisieren frühere, ohne deren Text zu löschen.
3. Halte Ziel, erlaubte und verbotene Aktionen, eigene Pfade, erwartete Artefakte und Prüfkommandos fest.
4. Prüfe Branch, Arbeitsbaum und betroffene Dateien.

Frage nur, wenn eine nötige Information nicht ableitbar ist oder keine unabhängige Arbeit mehr bleibt. Lade genau einen Adapter: [Codex](references/codex.de.md) oder [Claude Code](references/claude-code.de.md).

<!-- rule:WH-02 -->
## 2. Verlustfrei fortsetzen

Lies jede gespeicherte Quelle vollständig, RTF unter macOS über `textutil -convert txt -stdout`. Nutzertext bleibt wörtlich; Deutung, Entscheidungen und Antworten stehen in eigenen Abschnitten.

Vor dem Handeln Duplikate und späte Ergänzungen abgleichen, Entscheidungen von Vorschlägen trennen, genannte Commits, Dateien und Testergebnisse prüfen und Unbelegtes als unbekannt kennzeichnen. Geheimnisse gehören nicht ins nächste Handoff.

<!-- rule:WH-03 -->
## 3. Welle ausführen

Vor Planung oder Start [Wellen-Ausführung](references/wave-execution.de.md) lesen, zur Modellwahl [Modellrouting](references/model-routing.de.md). Der Ablauf:

1. Plan speichern: Ziel, exklusive Pfade, Abhängigkeiten, Abnahme und Wellennummer (WV-01).
2. Vorflug und Rauchtest (WV-06 bis WV-09).
3. Längste Themen zuerst, je Start ein Arbeiter nach frischer Messung, ein Bau gleichzeitig (WV-04, WV-10, WV-14).
4. Während der Welle Fragen des Nutzers sofort beantworten, im Chat und in der Zwischenrufe-Datei. **Neue Wünsche bündeln (WV-13):** Kleines sammeln; ab 3–5 Punkten übernimmt es ein Agent zusammen, sobald Platz ist, auch mehrmals je Welle. Eigene Agenten nur für große Themen. Gegen Wellenende und bei sehr Großem: Sammeldatei für die nächste Welle. Sofort und einzeln nur, wenn der Nutzer nicht weiterarbeiten kann, Datenverlust droht oder er „sofort“ sagt.
5. Nach drei Fehlschlägen am selben Hindernis stoppen und mit Belegen melden (WV-17).
6. Früh mergen, blind prüfen lassen, dann Vollsuite (WV-11, WV-15).

<!-- rule:WH-04 -->
## 4. Dokumente

- **Ein Eingang:** bis zum Wellenstart der Handoff-Fuß, danach eine beschreibbare Zwischenrufe-RTF pro Welle (HF-07). Anlegen mit `scripts/zwischenrufe.sh neu <Projektstamm>/_zwischenrufe-<PROJEKT>-<datum>-<welle>.rtf "Titel"`. Zwei parallele Eingänge verlieren Antworten. Projektname GROSS.
- **Handoff schreiben:** zuerst [Handoff-Format](references/handoff-format.de.md) vollständig lesen, dort steht die 17-teilige Abschnittsfolge. Die Datei entsteht direkt im Archivordner und bleibt dort, damit verlinkte Pfade halten.
- **Sichttests:** selbst testen, dann markierte Bilder oder einen Film zeigen ([Sichtprüfung](references/visual-review.de.md)).
- **Handoff-RTF:** Markdown ist die Quelle, das RTF das Antwortdokument des Nutzers. Nur mit `scripts/handoff-rtf.sh` erzeugen; vorher [RTF unter macOS](references/rtf-macos.de.md) lesen. Rendererprüfung, Tippen in TextEdit und Einfügen in fremde Apps sind drei getrennte Belege.

<!-- rule:WH-05 -->
## 5. Optionale Hilfen

Nur mit Erlaubnis einrichten: [Hooks](templates/hooks/README.de.md), die bei jedem Aufwachen ungelesene Zwischenrufe vorlegen und am Zugende einmal an offene erinnern, und [Context Mode](references/context-mode.de.md) für große Ausgaben. Kompaktieren, Wecker und Statuszeile beschreibt der [Claude-Code-Adapter](references/claude-code.de.md).

<!-- rule:WH-06 -->
## 6. Abschließen

1. Aktive Datei erneut lesen und `pruefen` ausführen. Im RTF steht oben wieder ein leeres Goldfeld.
2. Geforderte Prüfungen ausführen und genaue Ergebnisse festhalten.
3. In Git bestätigen, dass nur eigene Pfade geändert wurden.
4. Jede Erledigt-Aussage an Artefakt oder Kommando belegen ([Beleggrenzen](references/evidence-scope.de.md)); nicht ausgeführte manuelle Prüfungen bleiben offen.
5. Bericht schreiben: erledigt, offen, laufend, blockiert, nächster Einstieg.

Saubere Welle (alle Arbeiter fertig, blinde Prüfung bestanden, Vollsuite grün): ohne Rückfrage bauen, tauschen, veröffentlichen und das Handoff schreiben, soweit autorisiert. Offene Agentenmeldungen kommen unter „Laufend und offen“. Bei roten Tests, ungeklärtem Befund oder blockiertem Arbeiter nennst du die Lücke und schlägst den nächsten Schritt vor.
