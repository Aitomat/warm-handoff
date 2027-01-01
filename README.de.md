# warm-handoff 🏄

**Hauptsprache: Englisch · [Vollständige englische Fassung](README.md)**

Warm Handoff erhält Nutzereingaben und belegten Projektstand über Pausen hinweg. Außerdem definiert der Skill sichere, belegorientierte Arbeitswellen für Codex und Claude Code, ohne einen Host zum Kernablauf zu machen.

Die gemeinsame `AGENTS.md` verweist auf die Regeln für Codex und Claude Code.

## Was es dir bringt

**Du bleibst kreativ, während die Agenten arbeiten.** Du musst nicht neben einem Chat sitzen und warten. Schreibe oder diktiere jede Idee, Korrektur oder Frage in ein Dokument und speichere. Der leitende Agent holt sie beim nächsten Aufwachen ab, beantwortet Fragen zuerst und gibt späte Ideen in Aufträge weiter, die noch nicht begonnen haben. Das Handoff trägt alles in die nächste Sitzung: was belegt ist, was noch läuft und was du entscheiden musst.

## Was ist neu?

Der Einstieg ist kürzer. Bis zum Wellenstart schreibst du ins Handoff, danach in eine einzige RTF. In dieser Lesefassung stehen offene Punkte oben, darunter die drei neuesten Antworten samt Originalen, am Ende das Tagebuch. Älteres wandert ins Archiv. Die Arbeit beginnt beim Lesen. Antworten kommen gesammelt, Dringendes und Chatfragen sofort.

**Kleiner Textvergleich.** Astra und Sol spielten jeweils zehn eigene Szenarien mit der alten und der überarbeiteten Anleitung gedanklich durch. Pro Fall gab es je 0–2 Punkte für Richtigkeit und Eindeutigkeit. Die Ergebnisse von 40 möglichen Punkten waren **Astra 26 → 40** und **Sol 22 → 37**. Diese kleine interne Stichprobe misst die Auslegung der Anleitung. Die Abläufe wurden dafür nicht in einer App ausgeführt.

## Ansehen statt Schritt für Schritt testen

Der Agent führt die Sichttests selbst aus und übergibt Bilder mit Nummer, Rahmen, Pfeil und einem Satz („Hier schauen: …“), zusammengefügt zu einem Film. Du schaust, hältst an und nennst nur, was dir auffällt; eine Zeitliste neben dem Film sagt dem Agenten, welchen Test du meinst. Farbe, Schrift und Texte sind einstellbar. Die Skripte brauchen macOS und `ffmpeg`. Siehe [Sichtprüfung](references/visual-review.de.md) und das [erfundene Beispiel](examples/visual-review/):

<img src="examples/visual-review/example-de.png" alt="Gezeichnetes Beispielfenster mit abgeschnittenem Knopf, markiert mit Nummer, Satz, Rahmen und Pfeil" width="640">

```sh
scripts/review-video.sh examples/visual-review/list.de.json examples/visual-review/ansehen.mp4
```

## Dynamische Wellen und blinde Abnahme

Vor jedem Start prüft die Leitung freie Plätze, Dateizuständigkeiten und aktuelle Last-, Speicher- und Swapwerte. Nur ein Build läuft zur selben Zeit.

Pflichtprüfer beginnen mit Nutzersoll und festgelegtem Kandidaten in frischem Kontext. Sie erhalten Fixberichte erst nach ihrem eigenen Erstbefund. Fehler, Fehlalarme und Messlücken werden getrennt geführt; fehlende Pflichtprüfung sperrt den Fertigabschluss. Siehe [WV-14 und WV-15](references/wave-execution.de.md).

## Lange Sitzungen

- **Kompaktieren statt neu starten.** Eine Sitzung kann viele Wellen tragen. Vor `/compact` den Agenten fragen, was man danach eingibt; er schreibt einen Fortsetzungsblock in eine Datei und gibt dir einen Satz zum Einfügen.
- **Lageberichte** lassen sich mit Freigabe planen. Speichern weckt niemanden.
- **Blinde Gegenprüfung:** Ein frischer Prüfer, am besten ein anderes Modell, bekommt nur das Nutzersoll und den festgelegten Commit, nie die Fix-Erklärung; jeder Befund wird mit einem roten Test bewiesen, bevor er behoben wird.
- **Optionaler [Context Mode](references/context-mode.de.md)** hält große Protokolle und Testausgaben aus dem Gespräch heraus.

Details: [Claude-Code-Adapter](references/claude-code.de.md) (CLA-05 bis CLA-07), [Wellenausführung](references/wave-execution.de.md) (WV-14 bis WV-16).

## Meilensteine

- **Oktober 2026:** Eine Claude-Code-Hauptsitzung lief über 50 Stunden (57 h laut Sitzungsprotokoll gemessen) mit fünf Kompaktierungen statt Neustarts. Darin die bisher größte Welle: 57 Aufträge mit 60 Agenten in 5,5 Stunden, danach eine blinde Prüfung durch ein Zweitmodell, deren 24 Befunde jeweils mit rotem Test bewiesen und behoben wurden, bevor die Vollsuite grün lief.

<!-- section:SURFACES -->
## Oberfläche wählen

| Bedarf | Englisch | Deutsch | Installierbarer Einstieg |
|---|---|---|---|
| Routine mit wenig Kontext | [Kurzer Skill](SKILL.md) | [Installierbarer kurzer deutscher Skill](variants/compact-de/SKILL.md) | Paket `compact-en` oder `compact-de` |
| Einführung, Schulung, Audit | [Vollständiger Skill](variants/full/SKILL.md) | [Installierbarer vollständiger deutscher Skill](variants/full-de/SKILL.md) | Paket `full-en` oder `full-de` |
| Codex-Hostverhalten | [Codex-Adapter](references/codex.md) | [Codex-Adapter](references/codex.de.md) | bei Bedarf laden |
| Claude-Code-Verhalten | [Claude-Adapter](references/claude-code.md) | [Claude-Adapter](references/claude-code.de.md) | bei Bedarf laden |

Alle aktiven Dateien ohne Sprachzusatz sind Englisch. Jede aktive Anweisung hat eine semantische `.de.md`-Entsprechung in der [maschinenlesbaren Sprachmatrix](docs/language-matrix.json). Spanisch ist zurückgestellt. Audio, Video und Website-Material bleiben Zukunftsvorschläge.

<!-- section:INSTALLATION -->
## Eine Variante installieren

Prüfe ein bestehendes Ziel zuerst und bewahre es getrennt. Mische keine Dateien in ein belegtes Skillverzeichnis.

Wähle genau ein Paket aus `docs/language-matrix.json`. Kopiere dessen `entry` als `SKILL.md` in ein neues Ziel und dann nur die aufgeführten `resources` unter Erhalt ihrer relativen Pfade. Übliche Zielordner liegen unter `~/.codex/skills/` für Codex und `~/.claude/skills/` für Claude Code. Die vier Paket-IDs sind `compact-en`, `compact-de`, `full-en` und `full-de`; jedes installierte Paket hat einen eindeutigen Skillnamen.

| Paket | Als `SKILL.md` kopierter Einstieg | Skillname | Codex-Aufruf | Claude-Code-Aufruf |
|---|---|---|---|---|
| `compact-en` | `SKILL.md` | `warm-handoff` | `$warm-handoff` | `/warm-handoff` |
| `compact-de` | `variants/compact-de/SKILL.md` | `warm-handoff-de` | `$warm-handoff-de` | `/warm-handoff-de` |
| `full-en` | `variants/full/SKILL.md` | `warm-handoff-full` | `$warm-handoff-full` | `/warm-handoff-full` |
| `full-de` | `variants/full-de/SKILL.md` | `warm-handoff-full-de` | `$warm-handoff-full-de` | `/warm-handoff-full-de` |

Kopiere nicht das gesamte Repository. Historische Belege, persönliche Helfer, Reviewartefakte, Tests und Dateien wie `docs/.sol-err`, `scripts/codex-limit.sh` oder `scripts/skills-uebersicht.sh` gehören nicht in ein aktives Paket. Das Paketmanifest enthält nur den gewählten Einstieg, dessen revisionsgleiche lokale Referenzen, die Renderer-, Prüf- und Antwortskripte und die passende Projektvereinbarung. Die Installation ändert keine globalen Einstellungen oder Projektanweisungsdateien.

RTF benötigt macOS, Bash, Python ab 3.9 und `textutil`. Für Zwischenrufe kommt TextEdit hinzu.

Erzeuge angeforderte Handoff-RTFs ausschließlich mit `scripts/handoff-rtf.sh`, mit absoluten Quell-/Zielpfaden und neuem Zieldateinamen. Text hinter `>>>` bleibt schwarz auf Gold in 18 pt. Siehe [RTF-Sicherheit](references/rtf-macos.de.md) für Steuerworte, Antwortgrenzen und Beleggrenzen.

Pro Welle gibt es **eine beschreibbare RTF** für Zwischenrufe und Antworten. Diktiere oben ins leere goldene `>>> ` und sichere mit Cmd-S. Darunter stehen dein Wortlaut und die Antwort, das Neueste zuerst. Auch Ergänzungen an älteren Stellen werden gelesen.

Verwende [`scripts/zwischenrufe.sh`](scripts/zwischenrufe.sh) mit `neu DATEI.rtf`, `lesen`, `zeigen`, `antworten` und `pruefen`. Ältere Markdown-Dateien mit `umstellen ALT.md NEU.rtf [TITEL]` übernehmen. Das Original bleibt erhalten. Bei Exit 3 Ursache klären und erneut lesen. Siehe HF-07 im [Handoff-Format](references/handoff-format.de.md). Die [optionalen Hooks für Claude Code](templates/hooks/README.de.md) zeigen Ungelesenes und erinnern, ohne den Abschluss zu blockieren. Setze `ZWISCHENRUFE_DATEI` auf die aktive RTF. Sonst listet der Hook bei mehreren Treffern im 48-Stunden-Fenster vor der jüngsten Speicherung die Pfade auf.

Cmd-S gibt gespeicherte Eingaben innerhalb bestehender Autorisierung frei. Neue Handoffs entstehen direkt in `<projekt>/handoff-archiv/` und bleiben dort; die Zwischenrufe-Datei liegt im Projektstamm. Führe die Tests unten aus dem Repository-Checkout aus; installierte Pakete enthalten keine Tests.

```sh
scripts/handoff-rtf.sh /projekt/handoff-archiv/_handoff-DEMO-a.md /projekt/handoff-archiv/_handoff-DEMO-a.rtf --project-root /projekt
python3 -m unittest discover -s tests -v
```

<!-- section:CODEX-START -->
## Mit Codex starten

### Kurzes Englisch (`compact-en`)

<!-- prompt:compact-en-codex -->
```text
$warm-handoff
Lies die geltenden AGENTS.md-Dateien und das vollständige gespeicherte Handoff unter <ABSOLUTE_HANDOFF_PATH>. Erhalte Nutzeroriginale, prüfe aktuellen Git- und Teststand und arbeite nur innerhalb der genannten Autorisierung weiter. Nutze den Codex-Adapter und schreibe vor Abschluss den geforderten dauerhaften Bericht.
```

### Kurzes Deutsch (`compact-de`)

<!-- prompt:compact-de-codex -->
```text
$warm-handoff-de
Lies die geltenden AGENTS.md-Dateien und das vollständige gespeicherte Handoff unter <ABSOLUTE_HANDOFF_PATH>. Arbeite auf Deutsch, erhalte Nutzeroriginale und bleibe in der genannten Autorisierung. Nutze den Codex-Adapter und schreibe vor Abschluss den geforderten dauerhaften Bericht.
```

### Vollständiges Englisch (`full-en`)

<!-- prompt:full-en-codex -->
```text
$warm-handoff-full
Lies die geltenden AGENTS.md-Dateien und das vollständige gespeicherte Handoff unter <ABSOLUTE_HANDOFF_PATH>. Nutze den vollständigen englischen Ablauf, erhalte Nutzeroriginale und bleibe in der genannten Autorisierung. Nutze den Codex-Adapter und schreibe vor Abschluss den geforderten dauerhaften Bericht.
```

### Vollständiges Deutsch (`full-de`)

<!-- prompt:full-de-codex -->
```text
$warm-handoff-full-de
Lies die geltenden AGENTS.md-Dateien und das vollständige gespeicherte Handoff unter <ABSOLUTE_HANDOFF_PATH>. Nutze den vollständigen deutschen Ablauf, erhalte Nutzeroriginale und bleibe in der genannten Autorisierung. Nutze den Codex-Adapter und schreibe vor Abschluss den geforderten dauerhaften Bericht.
```

<!-- section:CLAUDE-START -->
## Mit Claude Code starten

### Kurzes Englisch (`compact-en`)

<!-- prompt:compact-en-claude -->
```text
/warm-handoff
Lies die geltenden AGENTS.md-Dateien und das vollständige gespeicherte Handoff unter <ABSOLUTE_HANDOFF_PATH>. Erhalte Nutzeroriginale, prüfe aktuellen Git- und Teststand und arbeite nur innerhalb der genannten Autorisierung weiter. Nutze den Claude Code-Adapter und schreibe vor Abschluss den geforderten dauerhaften Bericht.
```

### Kurzes Deutsch (`compact-de`)

<!-- prompt:compact-de-claude -->
```text
/warm-handoff-de
Lies die geltenden AGENTS.md-Dateien und das vollständige gespeicherte Handoff unter <ABSOLUTE_HANDOFF_PATH>. Arbeite auf Deutsch, erhalte Nutzeroriginale und bleibe in der genannten Autorisierung. Nutze den Claude Code-Adapter und schreibe vor Abschluss den geforderten dauerhaften Bericht.
```

### Vollständiges Englisch (`full-en`)

<!-- prompt:full-en-claude -->
```text
/warm-handoff-full
Lies die geltenden AGENTS.md-Dateien und das vollständige gespeicherte Handoff unter <ABSOLUTE_HANDOFF_PATH>. Nutze den vollständigen englischen Ablauf, erhalte Nutzeroriginale und bleibe in der genannten Autorisierung. Nutze den Claude Code-Adapter und schreibe vor Abschluss den geforderten dauerhaften Bericht.
```

### Vollständiges Deutsch (`full-de`)

<!-- prompt:full-de-claude -->
```text
/warm-handoff-full-de
Lies die geltenden AGENTS.md-Dateien und das vollständige gespeicherte Handoff unter <ABSOLUTE_HANDOFF_PATH>. Nutze den vollständigen deutschen Ablauf, erhalte Nutzeroriginale und bleibe in der genannten Autorisierung. Nutze den Claude Code-Adapter und schreibe vor Abschluss den geforderten dauerhaften Bericht.
```

<!-- section:REFERENCES -->
## Kernreferenzen

- [Handoff-Format](references/handoff-format.de.md)
- [Autorisierte Arbeitswellen](references/wave-execution.de.md)
- [RTF unter macOS](references/rtf-macos.de.md)
- [Sichtprüfung: Bilder und Film](references/visual-review.de.md)
- [Optionaler Context Mode](references/context-mode.de.md)
- [Claude-Code-Adapter](references/claude-code.de.md)
- [Modellrouting](references/model-routing.de.md)
- [Beleggrenzen](references/evidence-scope.de.md)

API-Spezifikationen, wirksame Hostgrenzen und gemessene Sitzungswerte bleiben getrennt.

## Danksagung und Lizenz

Entwickelt von Yasin Akgün in der täglichen Arbeit an Aitomat. Die Handoff-Struktur baut auf [Matt Pococks `/handoff`](https://www.aihero.dev/skills-handoff) und verwandten öffentlichen Umsetzungen auf. Beiträge auf Englisch oder Deutsch sind willkommen. Siehe [LICENSE](LICENSE).
