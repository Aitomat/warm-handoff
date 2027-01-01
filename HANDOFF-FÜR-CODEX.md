# HANDOFF FÜR CODEX — die Checkliste zum Abarbeiten

Wer einen Handoff schreibt —
Codex, Claude oder ein Wächter —, geht diese Checkliste von oben nach unten durch.

Es ist eine Kurzfassung, kein Ersatz. Die verbindlichen Texte sind
[SKILL.de.md](SKILL.de.md), [Handoff-Format](references/handoff-format.de.md),
[RTF unter macOS](references/rtf-macos.de.md) und
[Wellen-Ausführung](references/wave-execution.de.md).
Englische Fassung: [HANDOFF-FOR-CODEX.md](HANDOFF-FOR-CODEX.md).

Sprache deutsch. Zeitstempel überall als `TT.MM.JJJJ, HH:MM`.

## 0. Harte Regeln — jedes Kästchen abhaken

Genau diese Punkte hat ein Codex-Chef schon übersprungen. Die Checkliste steht im
[Codex-Adapter](references/codex.de.md) (Regel CDX-05); kurz:

- [ ] Zeitstempel aus `date`, nie geschätzt.
- [ ] Erste Zeile = absoluter Pfad des Dokuments, zweite Zeile = Stand.
- [ ] Neues Handoff direkt im Archivordner; nie verschieben, nie ein beantwortetes überschreiben.
- [ ] Ein Eingang: bis Wellenstart der Handoff-Fuß, danach eine beschreibbare Zwischenrufe-RTF pro Welle.
- [ ] Zuerst das [Handoff-Format](references/handoff-format.de.md) vollständig öffnen.
- [ ] Den Vorgänger ungefiltert lesen, erste bis letzte Zeile.
- [ ] Abschluss und Veröffentlichung nur im erlaubten Umfang nach WV-12 und WV-21.

## 1. Vorher lesen — vollständig, nicht geraten

- Den **benannten** Vorgänger-Handoff, nicht den mit dem neuesten Änderungsdatum.
- Die RTF-Antworten: `textutil -convert txt -stdout DATEI.rtf`.
- Die Zwischenrufe-Datei und die Chat-Steuerung.
- **Nur der gespeicherte Stand zählt. Cmd-S ist die Freigabe innerhalb bestehender Autorisierung.** Was in einem
  Editor ungespeichert offen liegt, ist nicht gelesen: entweder um das Speichern
  bitten oder die Lücke im Handoff ausdrücklich als Lücke benennen. Niemals die
  Antwortdatei des Nutzers zum Einlesen speichern, schließen oder neu erzeugen.
- `[Pasted text]` / `Pasted Content` ist **kein Inhalt**. Die zugehörige Datei
  öffnen; fehlt sie, den Eingang ausdrücklich offenlassen.
- Nutzeroriginale wörtlich übernehmen; Deutung und Antwort in eigene Abschnitte.
- **Ungefiltert lesen (14.09.2026).** Den Vorgänger-Handoff von der ersten bis
  zur letzten Zeile lesen. Nie lange Zeilen abschneiden, nie nur nach
  `>>>Userantwort:` greppen, nie „zum Token-Sparen" filtern — genau so sind
  roter Faden, Roadmap, Messung, Hauptdokumente, Gedächtnis und Logbuch schon
  einmal aus der Nachfolgerevision verschwunden. Zu große Dateien in Blöcken
  lesen, aber vollständig.
- **Die Referenz öffnen**, bevor geschrieben wird: `references/handoff-format.de.md`
  im Skill-Repo (Regeln HF-05 und HF-06). „Ich kenne das Format" zählt nicht.

## 2. Aufbau und Zwischenrufe

Prüfe alle 17 Teile nach HF-06 im [Handoff-Format](references/handoff-format.de.md). Gleiche die neuen Eingaben aus Fußbereich, Zwischenrufen, Archiv und Chat einzeln ab. Verweise auf ältere offene Wünsche und nenne ausstehende Berichte unter „Laufend und offen“.

Nutze [zwischenrufe.sh](scripts/zwischenrufe.sh) nach HF-07. Prüfe vor dem Wechsel, ob alle Antworten gesichert sind und `pruefen` mit 0 endet. Übernimm offene Fragen auch ohne weitere Eingabe ins Handoff.

## 3. Die vier Skripte

Immer benutzen, nie von Hand nachbauen.

| Skript | Wofür | Aufruf |
| --- | --- | --- |
| [`handoff-rtf.sh`](scripts/handoff-rtf.sh) | Markdown → RTF-Zwilling: klickbare Linkfelder, 18 pt, goldene Antwortabsätze | `scripts/handoff-rtf.sh docs/handoff-neu.md /projekt/handoff-neu.rtf --project-root /projekt` |
| [`handoff-inputs.py`](scripts/handoff-inputs.py) | Momentaufnahme der gespeicherten Quellen mit Hash und Zeitpunkt, bevor gelesen und geschrieben wird | `python3 scripts/handoff-inputs.py …` |
| [`handoff-pruefen.py`](scripts/handoff-pruefen.py) | **Pflichtschritt vor und nach dem Rendern:** Pfad- und Standzeile, Kennung im Titel, Kopierzeile, Selbstverweise im Kopf, Abschnittsfolge HF-06; mit RTF-Zwilling auch dessen Kopf | `python3 scripts/handoff-pruefen.py docs/handoff-neu.md` |
| [`sammlung-pruefen.sh`](scripts/sammlung-pruefen.sh) | **Vor und nach dem Rendern** verlangt den letzten Sammlungsfuß des direkten Vorgängers wörtlich, prüft den Verweis auf dessen Antwortfelder und meldet wörtlich wiederholte Antworten (HF-08) | `scripts/sammlung-pruefen.sh NEU.md ALT.rtf` und `scripts/sammlung-pruefen.sh NEU.rtf ALT.rtf` — beantwortete Vorgänger als gespeichertes RTF übergeben |

`sammlung-pruefen.sh` ist eine Heuristik, kein Vollständigkeitsbeweis. Antworten
außerhalb erkannter Abschnitte zusätzlich Punkt für Punkt abgleichen.

## 4. Der RTF-Zwilling

Das Markdown ist die Agentenquelle, die **RTF ist die Datei, in der der Nutzer antwortet**. Vollständig in [RTF unter macOS](references/rtf-macos.de.md).

- Handoff-RTF **immer** über `scripts/handoff-rtf.sh` erzeugen. Direktes `textutil` dient
  nur dem Lesen und Prüfen, nie dem Erzeugen.
- Der Renderer **verweigert jedes vorhandene Ziel**, auch Symlinks. Eine neue
  Version bekommt einen neuen Dateinamen; die beantwortete Datei bleibt unberührt.
- `--project-root` angeben, wenn die Projektwurzel bekannt ist.
- Pfade mit Leerzeichen als `[Label](<docs/Offene Fragen.md>)`, in Backticks
  oder als `⟦Screenshot: /absoluter/Pfad mit Leerzeichen.png⟧`.
- Hinter `>>>` bleibt eingefügter und getippter Text schwarz auf Gold in 18 pt, einschließlich Fortsetzung und Dokumentstandard. Agententext setzt den Hintergrund zurück; die exakten Steuerworte und Beleggrenzen stehen in RT-03/RT-03b der oben verlinkten RTF-Referenz.
- **Beantwortete Handoffs nach `handoff-archiv/`** des Projekts ablegen
  (HF-04, HF-10).
- Nach dem Erzeugen `grep -c "file://" DATEI.rtf`: > 0, sobald das Dokument
  lokale Verweise enthält.
- Textroundtrip und HYPERLINK-Prüfung laufen automatisch. Sie belegen **nicht**
  Lesbarkeit, Linkklicks oder das Verhalten beim Einfügen in eine fremde
  Anwendung — diese drei Beleggrenzen sauber trennen und Offenes offen nennen.
- Regressionen: `TMPDIR=/tmp python3 -m unittest discover -s tests -v`.

## 5. Vor der Übergabe

- `handoff-pruefen.py` und `sammlung-pruefen.sh` gelaufen und sauber.
- Alle Quellen erneut auf Nachträge geprüft, Originale Punkt für Punkt abgeglichen.
- Lokale Links geprüft; echte Commit-/Push-Belege im Bericht, keine erfundenen Hashes.
- Sichttests selbst ausgeführt, markierte Bilder in einem Ordner, Film und Länge
  oben in der Testliste, private Inhalte geprüft, Gerendertes nie als geprüft
  ausgegeben (HF-12, [Sichtprüfung](references/visual-review.de.md)).
- Nur eigene Pfade geändert.
- Bei Wellenarbeit: eigene Warteschleifen und Hintergrundprozesse beendet, teure
  Builds hinter dem gemeinsamen Projekt-Lock, ein Build je Themen-Wächter ganz am
  Ende. Siehe [Wellen-Ausführung](references/wave-execution.de.md).
- Offene Reste ausdrücklich benannt, statt sie stillschweigend als erledigt zu führen.
