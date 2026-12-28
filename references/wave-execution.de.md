# Autorisierte Arbeitswellen

Reihenfolge einer Welle: Plan (WV-01) → Vorflug (WV-09) → Starts (WV-10, WV-14) → neue Wünsche (WV-13) → Abnahme (WV-15) → Abschluss (WV-12, WV-20, WV-21). Grenzwerte, die das Projekt festlegt, gehen vor.

<!-- rule:WV-01 -->
## Autorisierung und Plan

Eine Welle beginnt, wenn der Nutzer Ziel und Nebenwirkungen autorisiert hat und der Plan gespeichert ist. Je Paket: ID, Ergebnis, exklusive Pfade, Abhängigkeiten, Abnahmekriterien, Modell und Effort, Verbote, Berichtspfad.

- Geltende Nutzerregeln stehen auch in den Aufträgen; ein Chef schaltet keine still ab. Konflikte mit Hostrechten ausdrücklich nennen.
- Wellennummern sind eine gemeinsame Folge je Projekt über alle Hosts. Vergebene Nummern in Plänen, Berichten und Handoffs prüfen, die nächste freie im Plan reservieren. Fortsetzungen behalten ihre Nummer.

<!-- rule:WV-02 -->
## Kapazität und Besitz

Jeder beschreibbare Pfad gehört genau einem Agenten; wer einen fremden braucht, stoppt und meldet. Nach Dateien und unabhängig prüfbaren Ergebnissen teilen. Builds, gemeinsamen Testzustand, Dienste, Integration und Veröffentlichung nacheinander ausführen. Nie mehr Parallelität planen, als der Host hat.

<!-- rule:WV-03 -->
## Arbeiter und Wächter

Direkte Arbeiter sind der Normalfall. Ein Wächter lohnt sich, wenn ein Thema eigene Koordination oder Integration braucht. Agenten heißen in Plan und Bericht gleich: `A · Thema · Modell/Effort`.

Wählt ein Projekt ausdrücklich den **Wächtermodus**, laufen Recherche, Umsetzung, QA, Sichtprüfung, Berichte und Handoff über Wächter; die Hauptsession koordiniert, entscheidet und nimmt gebündelt ab, ohne Detailarbeit zu doppeln. Ergebnisse kommen per automatischer Fertigmeldung; Statusfragen erst nach 25 Minuten, außer bei echten Blockern.

Ein Ergebnisbericht nennt geänderte Pfade, Tests, Belege, Grenzen und offene Abhängigkeiten. Die Integration prüft den Diff und wiederholt die kleinste aussagekräftige Prüfung; eine Fertigmeldung allein belegt nichts.

<!-- rule:WV-04 -->
## Ein Bau gleichzeitig

Der Arbeitsspeicher ist die Grenze, nicht die Agentenzahl.

- Die Sperre steckt im Testskript des Projekts, durch das jeder Bau muss; ein Satz im Auftrag genügt nicht.
- Je Thema baut der Verantwortliche einmal am Ende über den integrierten Stand. Unterarbeiter prüfen höchstens die Syntax.
- Ein Abschlussbau zählt, wenn er die Tests erreicht hat. Abbrüche davor im Rahmen von WV-17 wiederholen; nach späteren Änderungen erneut bauen. Alle Läufe stehen im Bericht.
- Auf die Sperre im Vordergrund warten, ohne Zwischenmeldung und ohne zweiten Versuch daneben. Vor dem Bericht eigene Warteschleifen und Hintergrundprozesse beenden.
- Ein pausierter Bau behält seinen Speicher; darum den zweiten gar nicht erst starten.

```sh
L=/tmp/<projekt>-build.lock
until mkdir "$L" 2>/dev/null; do
  P=$(cat "$L/pid" 2>/dev/null)
  if [ -n "$P" ] && ! kill -0 "$P" 2>/dev/null; then mv "$L" "<Löschbar-Ordner>/lock-$P-$$"; fi
  sleep 30
done
echo $$ > "$L/pid"; trap 'rm -f "$L/pid"; rmdir "$L"' EXIT
uptime; nice -n 10 <Bau und gezielte Tests>
```

Nur Sperren mit nachweislich totem Prozess räumen.

<!-- rule:WV-05 -->
## Kommunikation

Der Eingang folgt HF-07 in [Handoff-Format](handoff-format.de.md). Dem Nutzer melden: Entscheidungen, echte Blocker, wesentliche Risiken, belegte Ergebnisse. Seine Anweisungen gehen allgemeinen Delegationsempfehlungen vor.

<!-- rule:WV-06 -->
## Rechte, die Bauagenten brauchen

Vor dem Start klären und in jeden Auftrag schreiben:

1. **Schreibrecht auf Werkzeug-Zwischenspeicher** außerhalb des Arbeitsordners, etwa `~/.cache` (Codex: `--add-dir`).
2. **Verschachtelte Sandbox:** Bei `sandbox_apply: Operation not permitted` die interne Sandbox des Werkzeugs per Option auslassen, nie die des Hosts. Solche Fehlstarts zählen nicht als Bau.
3. **Zwischencommits** nach jedem abgeschlossenen Punkt, mit ausdrücklicher Dateiliste.
4. **Lebensdauer:** Überlebt der Arbeiter einen Abbruch der Hauptsession?

<!-- rule:WV-07 -->
## Der Rechner gehört dem Nutzer

Je Bau höchstens ein Viertel der Kerne (`-j 3` bei zwölf) und `nice -n 10`. Last vor und nach der Welle messen; über der Kernzahl war sie zu breit. Wird der Rechner spürbar langsam: laufende Bauten mit `renice` herabstufen statt abbrechen und keine neuen Arbeiter starten.

<!-- rule:WV-08 -->
## Rauchtest

Vor der Welle macht EIN Arbeiter unter den Rechten aller den kleinsten echten Bau- und Testlauf, in einem Ordner, den sonst niemand benutzt. Belegt sein müssen: Schreiben im Werkzeug-Zwischenspeicher, Bau und Test, Überleben eines Abbruchs der Hauptsession. Bei neuem Host, Modell oder neuen Rechten wiederholen.

<!-- rule:WV-09 -->
## Vorflug-Liste

1. Werkzeug- und Compiler-Zwischenspeicher vorbereiten, damit nicht jeder Arbeiter eigene Pakete installiert.
2. Toolchain-Umgebung ausdrücklich setzen.
3. Rechte nach WV-06, Rauchtest nach WV-08, Startskript nach WV-16.
4. Eine versionierte Regeldatei für alle Aufträge führen und fortschreiben, statt sie zu kopieren.

<!-- rule:WV-10 -->
## Choreografie

- **Längstes zuerst.** Die längsten Themen starten zuerst und bekommen zuerst den Bau-Slot. Jeder Arbeiter startet, sobald seine eigene Vorarbeit steht.
- **Kurze Ketten:** höchstens vier bis fünf Aufträge hintereinander, lieber mehr Ketten nebeneinander.
- **Dateigrenzen in jedem Auftrag** („NICHT anfassen: …“). Teilen sich zwei Themen eine Datei, auf den Zweig des Vorgängers stapeln.
- **Gebaute Ordner weiterverwenden:** Folgeaufträge laufen inkrementell im Ordner des fertigen Vorgängers, nachdem dessen Restprozesse beendet sind.
- **Früh mergen, spät bauen.** Fertiges sofort in den Wellenzweig, mit ausdrücklicher Merge-Nachricht samt Pflicht-Trailern. Nie Quellen in einem Ordner ändern, in dem gerade gebaut wird.
- **Hängt ein Bau** (0 % CPU, Hauptthread schläft laut `sample`), den eigenen Hilfsprozess beenden und fortfahren. Schleift ein Arbeiter im Hintergrund, anhalten und seinen Abschlusstest selbst fahren.

<!-- rule:WV-14 -->
## Ein Start nach dem anderen

Hostplätze, Schreibpfade und Bau-Slot sind getrennte Grenzen. Vor JEDEM Start Besitz, Abhängigkeiten und frische Rechnerwerte prüfen, dann genau einen bereiten Arbeiter starten und neu messen.

- Ohne Projektgrenze: höchstens 5–6 Agenten, davon höchstens 4 mit Bau, Starts etwa alle 10 Minuten. Agenten ohne Bau (Recherche, Konzepte) füllen Lücken.
- Start nur bei normalem Speicherdruck, mindestens 25 % gemeldetem freiem Speicher, Ein-Minuten-Last unter der Kernzahl und ohne wachsenden Swap. Belegung UND Swap-out-Zähler vergleichen: drei Proben im Abstand von mindestens 30 Sekunden, keine älter als 120 Sekunden. Das sind Erprobungswerte.
- Fehlt ein Messwert, den Start zurückstellen. Zeitablauf gibt nie frei. Laufende Arbeiter bleiben.
- Nachts darf das Budget mit dokumentierter Freigabe höher sein, bei denselben Bedingungen.
- Messungen an natürlichen Kontrollpunkten. Das Laden des Skills richtet weder Überwachung noch Wecker ein.

<!-- rule:WV-13 -->
## Neue Wünsche während der Welle bündeln

Der Nutzer denkt weiter, während die Agenten arbeiten. Zuerst seine **Fragen** beantworten: was du selbst weißt, sofort, im Chat und in der Zwischenrufe-Datei; Tieferes liefert später ein Fachagent. Dann jeden **Wunsch** einordnen:

| Lage | Was geschieht |
| --- | --- |
| Nutzer kann nicht weiterarbeiten, Datenverlust droht oder er sagt „sofort“ | sofort und einzeln |
| Betrifft einen noch nicht gestarteten Auftrag | datierter Nachtrag mit wörtlicher Quellzeile in dessen Auftragsdatei |
| Klein (rund 10 Minuten), Welle läuft noch länger | sammeln; ab 3–5 Punkten, neben einer großen Welle ab etwa 5, übernimmt EIN Agent alle zusammen, auch aus verschiedenen Bereichen, sobald Platz ist (WV-14) |
| Großes Thema, Welle noch am Anfang | eigener Agent |
| Sehr groß, oder die Welle geht zu Ende | Sammeldatei für die nächste Welle |

- **Das Bündeln wiederholt sich.** Sind wieder genug Punkte da, startet der nächste Sammelagent. Die Welle wächst; das Paket entsteht erst, wenn alle fertig sind.
- **Wartezeit nutzen.** Läuft ein großer Auftrag noch lange, etwa zwei Stunden, erledigt ein Agent die gesammelten kleinen Punkte in dieser Zeit.
- **Umschalten.** Sind die Aufträge fast fertig oder läuft der Schlussbau, kommt alles Neue in die Sammeldatei. Den Zeitpunkt bestimmt der Chef.
- Aufträge laufender Arbeiter bleiben unverändert; Ergänzungen dazu sind neue Punkte.
- Die **Sammeldatei** liegt bei den Plänen des Projekts, je Punkt mit wörtlicher Quellzeile und Uhrzeit. Das Handoff verweist unter „Laufend und offen“ darauf, der nächste Plan übernimmt jeden Punkt.

<!-- rule:WV-11 -->
## Die erste Vollsuite grün bekommen

- **Überholte Verträge vor dem Bau suchen.** Wer sichtbare Texte, Reihenfolgen, Maße oder die Anzahl eingebauter Dinge ändert, sucht im Testbaum nach dem alten Wert, nimmt die Treffer in seinen Filter und stellt sie gleich scharf um. Der Chef wiederholt die Suche über alle Berichte.
- Außerhalb des Themenfilters geänderte Tests in die Merge-Notizen schreiben.
- Ein zweimal gefallener Test ist ein Befund, bis ein Wackler bewiesen ist. Nie auf einer roten Vollsuite installieren.
- „Nicht gefunden“ eines Agenten mit eigener Suche gegenprüfen.
- Bei Absturz oder Hänger zuerst Absturzbericht und Protokoll lesen; der Auftrag nennt die Ursache als bewiesen, wahrscheinlich oder vermutet.

<!-- rule:WV-15 -->
## Blinde Abnahme

Abnahmefälle stehen vor der Umsetzung fest, abgeleitet aus dem erwarteten Verhalten. Der Kandidat ist ein unveränderlicher Commit oder Hash.

- Ein **frischer Prüfer** bekommt Nutzersoll, synthetische Fälle, Kandidat und Lesewerkzeuge. Arbeitergespräch, Fixbeschreibung und fremde Befunde bekommt er erst nach seinem ersten eigenen Befund. Zuerst Verhalten, dann Code.
- **Ein Befund zählt mit rotem Test** oder dokumentierter Nachstellung; danach macht der Fix ihn grün. Der Rest ist Fehlalarm oder offene Messlücke. Alle drei getrennt führen, Doppelmeldungen zusammenlegen.
- Der Plan nennt die Pflichtprüfer, bei Schwierigem auch einen zweiten aus einer anderen Modellfamilie. Beide prüfen denselben Kandidaten getrennt. Fehlt einer oder widersprechen sie sich, bleibt die Abnahme offen; Mehrheit ersetzt keinen Test.
- Nach einem Fix den neuen Kandidaten festlegen und betroffene Prüfungen wiederholen. Ein Standbild belegt weder Animation noch Fokus noch mehrere Bildschirme.

<!-- rule:WV-12 -->
## Abschluss

Alle Arbeiter fertig, Pflichtprüfungen nach WV-15 bestanden und Vollsuite grün: ohne Rückfrage bauen, selbst testen, tauschen, veröffentlichen und Handoff schreiben, soweit autorisiert. Bei roten Tests, ungeklärtem Befund oder blockiertem Arbeiter entsteht kein Paket, sondern eine Frage mit Lücke und Vorschlag.

Den Selbsttest am fertigen Artefakt fahren, vor der Installation, und den Exit-Code direkt vom Lauf nehmen.

<!-- rule:WV-20 -->
## Überlappende Wellen

Sind alle Themen gemergt und fehlen nur Vollsuite, Sichtprüfung und Paket:

1. Das Handoff mit allen Fragen schreiben, während die Vollsuite läuft; das Fehlende steht unter „Laufend und offen“. Nach dem Paket folgt ein kurzer Nachtrag.
2. Die nächste Welle mit den Themen starten, die keine Antwort des Nutzers brauchen, gespeist aus der Sammeldatei (WV-13). Zum Start genau eine beschreibbare Zwischenrufe-RTF anlegen (HF-07). Vor Abschluss die aktive Datei mit `pruefen` kontrollieren.
3. Bis zum Paket im Merge-Ordner weder bauen noch mergen; die neue Welle arbeitet in eigenen Worktrees.

Sicher erledigte Arbeitsordner und Testkopien sofort in den Löschbar-Ordner ihres Rechners verschieben, bei Fernzugriff mit absoluten Pfaden.

<!-- rule:WV-16 -->
## Startskripte

Vor der Welle mit einem Probeauftrag prüfen, dass der Agent wirklich geantwortet hat; das Ende des Warteprozesses belegt das nicht. `set -u` behalten und `${NAME}` schreiben, sobald ein Nicht-ASCII-Zeichen folgt: Bash 3.2 unter macOS liest `$NAME“` sonst als anderen Namen.

<!-- rule:WV-17 -->
## Drei Fehlschläge am selben Hindernis

Nach drei gescheiterten Läufen desselben Schritts stoppen und als blockiert melden: Befehl, Fehler, Exit-Code, Revision, Hypothesen mit Beleggrad und die Messung, die sie unterscheidet. Der Chef entscheidet weiter. Umbenannte Befehle oder andere Parameter setzen den Zähler nicht zurück; Warten auf eine belegte Sperre zählt nicht. Pflichtprüfungen bleiben offen.

<!-- rule:WV-18 -->
## Tempo

Dauer von der Anforderung bis zur abgenommenen Änderung messen, getrennt nach Sperrwartezeit, Bau, Tests und Nacharbeit, mit Quelle, Stichprobe, Cache-Zustand und Fehlversuchen. Fehlendes ist unbekannt, Schätzungen heißen Schätzung. Den größten belegten Engpass mit der kleinsten vollständigen Änderung beheben und dieselbe Aufgabe vorher und nachher vergleichen. Sind Abnahme und Pflichtprüfungen grün und kein Befund offen, ist Schluss mit Prüfen.

<!-- rule:WV-19 -->
## Ketten

Folgeaufträge mit Abhängigkeiten vor dem Start speichern. Der Kettenstarter lebt unabhängig vom koordinierenden Agenten; das mit einem Probeauftrag belegen.

- **Lauter Stopp:** Eine nachweislich tote Kette schreibt `⛔ Kette tot` mit Uhrzeit, Lauf, Auftrag, Versuch, Ursache und nächster Aktion ins Wellenlog. Unbekannter Zustand heißt unbekannt.
- **Nachfolger prüfen:** Ist ein Vorgänger über 15 Minuten abgenommen und kein Nachfolger gestartet, Bericht, Prozess, Abhängigkeiten und Kapazität untersuchen. Die Frist allein erlaubt keinen Neustart.
- **Trockenlauf:** Jeder genannte Ordner, Zweig und Zugang existiert unter den echten Rechten; fehlt etwas, scheitert die Vorprüfung, ohne stillen Ersatz.
- **Vollständiger Brief:** absolute Arbeits-, Lese-, Schreib- und Berichtspfade auch in fremden Repositories, Werkzeuge, Rechte, Modell und Effort, Verbote, Abnahme. Zugangsbedarf nennen, keine Zugangsdaten.

Status und Belege gelten je Lauf, Auftrag und Versuch.

<!-- rule:WV-21 -->
## Arbeit, die auf GitHub zählt

GitHub zählt einen Commit im Profil erst, wenn er im Hauptzweig des Projekts liegt und die Autor-Adresse zum Konto gehört. Commits auf Arbeitszweigen bleiben unsichtbar, bis sie eingemischt sind; danach erscheinen sie an ihrem ursprünglichen Tag.

- **Nach jedem geprüften Zwischenstand** und vor jedem Handoff die Arbeitszweige in den Hauptzweig bringen und pushen, soweit freigegeben. Nicht auf die Veröffentlichung am Wellenende warten.
- **Am Tagesende prüfen** und die Zahl melden: `git fetch`, dann `git log origin/HAUPTZWEIG --since="JJJJ-MM-TT 00:00" --oneline | wc -l` gegen dieselbe Zählung mit `--all`. Eine große Lücke heißt, dass fertige Arbeit auf Zweigen festhängt.
- Alle Projekte des Vorhabens einbeziehen, auch Website, Plugin und Skill.
- Ungeprüftes oder Privates bleibt auf seinem Zweig. Commits nie aufteilen oder erfinden, um die Zahl zu erhöhen.

Siehe [Codex](codex.de.md), [Claude Code](claude-code.de.md), [Modellrouting](model-routing.de.md) und [Beleggrenzen](evidence-scope.de.md).
