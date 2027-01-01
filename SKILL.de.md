---
name: warm-handoff-de
description: Handoff, Welle, Zwischenrufe und sichere Wiederaufnahme. Nutzen beim Sessionstart, wenn der Nutzer „Handoff", „Welle", „Zwischenrufe", „weiter", „Sessionstart" sagt, ein gespeichertes Handoff (.md/.rtf) übergibt oder vor einer Pause; erhält Nutzereingaben wörtlich, führt ausdrücklich autorisierte Arbeitswellen mit Dateibesitz und providerneutralen Belegen aus und schreibt das nächste Handoff.
---

# Warm Handoff

## In jedem Zug

1. **Stempel.** Die erste Antwort auf jede neue Nutzernachricht beginnt mit `Name, TT.MM.JJJJ-HH:MM` aus `date "+%d.%m.%Y-%H:%M"`.
2. **Zwischenrufe-Schleife.** Solange eine Zwischenrufe-Datei läuft, bei jeder Nachricht und jedem Aufwachen:
   - `scripts/zwischenrufe.sh lesen DATEI`, bevor du handelst oder meldest.
   - `scripts/zwischenrufe.sh antworten DATEI ANTWORT.md [--offen OFFEN.md] [--tagebuch DATEI.md]`. Bei Exit 3 Ursache klären, neu lesen, Antwort ergänzen und wiederholen.
   - „Offen von dir“ (HF-07) enthält alle Nutzeraufgaben, Tests und Entscheidungen, einschließlich aller offenen Punkte aus dem Chat. Je Punkt angeben, was, warum, wo (klickbarer Link oder genauer Menüweg) und seit wann. Handoff erst bei Sitzungswechsel oder Wellenende. Nach jeder RTF-Antwort behält `kompakt` die drei jüngsten Antworten (HF-07).
   - „Bisher in dieser Welle“ je Thema kurz aktualisieren (HF-07).
   - `scripts/zwischenrufe.sh pruefen DATEI`. Der Zug endet erst mit Exit 0.

   Das Skript (im Skillverzeichnis) setzt „AB HIER NEUE ZWISCHENRUFE“ und `>>>`; schreibe Antworten und Marken nie von Hand hinein.
3. **Gespeichertes gilt.** Cmd-S ist die Freigabe im Rahmen der bestehenden Autorisierung. Offene Nutzerdokumente lässt du unberührt; nur `antworten` sichert und schließt genau die Zwischenrufe-Datei, damit Getipptes erhalten bleibt. Speichern weckt nichts: keine Dateiwächter.
4. **Nichts verlieren.** Beantwortete Handoffs nie überschreiben, statt `rm` mit `mv` archivieren.
5. **Kopf jedes Dokuments:** Zeile 1 der eigene absolute Pfad, Zeile 2 der Stand aus `date`.
6. **Ein Handoff dokumentiert Absicht** und erteilt keine Rechte.

<!-- rule:WH-01 -->
## 1. Umfang feststellen

Lies `AGENTS.md`, dann das jüngste gespeicherte Handoff und alle späteren Nachrichten als einen geordneten Eingangsstrom. Halte autorisierten Umfang, Verbote, Dateibesitz und geforderte Belege fest. Lade genau einen Adapter: [Codex](references/codex.de.md) oder [Claude Code](references/claude-code.de.md).

<!-- rule:WH-02 -->
## 2. Verlustfrei fortsetzen

Lies die gespeicherte Quelle vollständig, erste bis letzte Zeile, ohne Filter. Nutzertext bleibt wörtlich; Deutung und Antwort stehen getrennt. Prüfe Erledigt-Aussagen an Dateien, Git und Tests; der Rest ist unbekannt.

<!-- rule:WH-03 -->
## 3. Welle ausführen

Vor Planung oder Start [Wellen-Ausführung](references/wave-execution.de.md) lesen, zur Modellwahl [Modellrouting](references/model-routing.de.md). Immer gilt:

- Fragen des Nutzers sofort beantworten, im Chat und in der Zwischenrufe-Datei.
- **Neue Wünsche bündeln (WV-13).** Kleines sammeln; ab 3–5 Punkten übernimmt es ein Agent zusammen, sobald Platz ist, auch mehrmals je Welle. Eigene Agenten nur für große Themen. Gegen Wellenende und bei sehr Großem: Sammeldatei für die nächste Welle. Sofort und einzeln nur, wenn der Nutzer nicht weiterarbeiten kann, Datenverlust droht oder er „sofort“ sagt.
- Jeder Arbeiter hat exklusive Pfade und Abnahmekriterien; ein Bau gleichzeitig.
- Nach drei Fehlschlägen am selben Hindernis stoppen und mit Belegen melden (WV-17).

<!-- rule:WH-04 -->
## 4. Dokumente

- **Ein Eingang:** bis zum Wellenstart der Handoff-Fuß, danach eine beschreibbare Zwischenrufe-RTF pro Welle (HF-07). Anlegen mit `scripts/zwischenrufe.sh neu <Projektstamm>/_zwischenrufe-<PROJEKT>-<datum>-<welle>.rtf "Titel"`. Projektname GROSS.
- **Handoff schreiben:** zuerst [Handoff-Format](references/handoff-format.de.md) vollständig lesen. Die Datei entsteht direkt im Archivordner und bleibt dort.
- **Sichttests:** selbst testen, dann markierte Bilder oder einen Film zeigen ([Sichtprüfung](references/visual-review.de.md)).
- **Handoff-RTF:** nur mit `scripts/handoff-rtf.sh`; vorher [RTF unter macOS](references/rtf-macos.de.md) lesen.

<!-- rule:WH-05 -->
## 5. Optionale Hilfen

Nur mit Erlaubnis einrichten: [Hooks](templates/hooks/README.de.md), die ungelesene Zwischenrufe vorlegen und an offene erinnern, und [Context Mode](references/context-mode.de.md) für große Ausgaben.

<!-- rule:WH-06 -->
## 6. Abschließen

Eingang erneut lesen. Oben im RTF das leere Goldfeld prüfen. Geforderte Prüfungen ausführen und bestätigen, dass nur eigene Pfade geändert wurden. Dann Bericht schreiben: erledigt, offen, laufend, je mit Beleg ([Beleggrenzen](references/evidence-scope.de.md)) und nächstem Schritt.

Saubere Welle (alle Arbeiter fertig, blinde Prüfung bestanden, Vollsuite grün): ohne Rückfrage bauen, tauschen, veröffentlichen und das Handoff schreiben, soweit autorisiert. Offene Agentenmeldungen kommen unter „Laufend und offen“. Bei roten Tests, ungeklärtem Befund oder blockiertem Arbeiter nennst du die Lücke und schlägst den nächsten Schritt vor.
