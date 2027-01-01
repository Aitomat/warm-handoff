# Autorisierte Arbeitswellen

Reihenfolge einer Welle: Plan (WV-01) → Vorflug (WV-09) → Starts (WV-10, WV-14) → neue Wünsche (WV-13) → Abnahme (WV-15) → Abschluss (WV-12, WV-20, WV-21). Grenzwerte, die das Projekt festlegt, gehen vor.

<!-- rule:WV-01 -->
## Autorisierung und Plan

Eine Welle beginnt, wenn der Nutzer Ziel und Nebenwirkungen autorisiert hat und der Plan gespeichert ist. Je Paket: ID, Ergebnis, exklusive Pfade, Abhängigkeiten, Abnahmekriterien, Modell und Effort, Verbote, Berichtspfad.

- Geltende Nutzerregeln stehen auch in den Aufträgen; die Leitung schaltet keine still ab. Konflikte mit Hostrechten ausdrücklich nennen.
- Wellennummern sind eine gemeinsame Folge je Projekt über alle Hosts. Vergebene Nummern in Plänen, Berichten und Handoffs prüfen, die nächste freie im Plan reservieren. Fortsetzungen behalten ihre Nummer.

<!-- rule:WV-02 -->
## Kapazität und Besitz

Jeder beschreibbare Pfad gehört genau einem Agenten; wer einen fremden braucht, stoppt und meldet. Nach Dateien und unabhängig prüfbaren Ergebnissen teilen. Builds, gemeinsamen Testzustand, Dienste, Integration und Veröffentlichung nacheinander ausführen. Nie mehr Parallelität planen, als der Host hat.

<!-- rule:WV-03 -->
## Arbeiter und Wächter

Die Leitung entscheidet, erledigt Handgriffe und prüft Ergebnisse. Umfangreiches bei Freigabe einmal vergeben, bei Platzmangel einreihen. Direkte Arbeiter einsetzen, Wächter bei eigenem Koordinationsbedarf. In Plan und Bericht denselben Namen `A · Thema · Modell/Effort` verwenden.

Im Wächtermodus Recherche, Umsetzung, QA, Sichtprüfung, Berichte und Handoff vergeben. Gebündelt abnehmen. Automatische Fertigmeldungen nutzen, Status nur bei Bedarf erfragen.

Ein Ergebnisbericht nennt geänderte Pfade, Tests, Belege, Grenzen und offene Abhängigkeiten. Die Integration prüft den Diff und wiederholt die kleinste aussagekräftige Prüfung; eine Fertigmeldung allein belegt nichts.

<!-- rule:WV-04 -->
## Bausperre
Ohne abweichende Projektgrenze über eine Sperre im Testskript nur einen Bau zugleich zulassen. Auch ein pausierter Bau belegt Speicher. Im Vordergrund ohne Zwischenmeldung und zweiten Versuch warten. Nur freigegebene Sperren nachweislich beendeter Prozesse räumen. Vor dem Bericht eigene Warteschleifen und Hilfsprozesse beenden.

Je Thema baut der Verantwortliche einmal am Ende den integrierten Stand. Unterarbeiter prüfen höchstens die Syntax. Ab Testbeginn zählt der Bau. Frühere Abbrüche nach WV-17 wiederholen, nach weiteren Änderungen neu bauen. Alle Läufe melden.

<!-- rule:WV-05 -->
## Kommunikation

Der Eingang folgt HF-07 in [Handoff-Format](handoff-format.de.md). Dem Nutzer melden: Entscheidungen, echte Blocker, wesentliche Risiken, belegte Ergebnisse. Seine Anweisungen gehen allgemeinen Delegationsempfehlungen vor.

<!-- rule:WV-06 -->
## Rechte, die Bauagenten brauchen

Vor dem Start klären und in jeden Auftrag schreiben:

1. **Schreibrecht auf Werkzeug-Zwischenspeicher** außerhalb des Arbeitsordners, etwa `~/.cache` (Codex: `--add-dir`).
2. Bei fehlenden Rechten die betroffene Prüfung benennen und die Freigabe über den Host klären.
3. Zwischencommits nur bei Freigabe und mit ausdrücklicher Dateiliste.
4. **Lebensdauer:** Überlebt der Arbeiter einen Abbruch der Hauptsession?

<!-- rule:WV-07 -->
## Der Rechner gehört dem Nutzer

Begrenze die Parallelität passend zum Rechner. Miss die Last vor und nach der Welle. Wird die Bedienung spürbar langsamer, verschiebe weitere Starts und senke bei Freigabe die Priorität eigener Prozesse.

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

- Berücksichtige die Projektgrenzen und die gemeinsame Bausperre (WV-04). Prüfe Speicherdruck, Last und die Entwicklung der Swap-Nutzung.
- Fehlen notwendige Messwerte, verschiebe den Start. Zeitablauf allein gibt keinen Start frei.
- Miss an natürlichen Kontrollpunkten. Das Laden des Skills richtet weder Überwachung noch Wecker ein.

<!-- rule:WV-13 -->
## Arbeit unabhängig vom Antworten starten
Wünsche bei jedem Lesen gleich einordnen. HF-07 bestimmt den Antwortzeitpunkt. Chatfragen nach aktuellem Wissen sofort beantworten, bei Bedarf weiter prüfen.

- Arbeitsstopp, Datenverlustgefahr oder „sofort“ haben Vorrang. Gleich einzeln behandeln.
- Noch nicht gestartete Aufträge um datierte wörtliche Quellzeile ergänzen. Laufende Briefe unverändert lassen, Ergänzungen separat behandeln.
- Solange Zeit bleibt, 3–5 Kleinigkeiten (je etwa zehn Minuten, bei großen Wellen etwa fünf Punkte) themenübergreifend an einen freien Arbeiter nach WV-14 geben. Während langer Arbeiten wiederholen. Große frühe Themen einzeln vergeben.
- Sehr große oder späte Wünsche bei den Projektplänen mit wörtlicher Quellzeile und Uhrzeit sammeln. Die Leitung schaltet um, wenn Arbeiter fast fertig sind oder der Schlussbau beginnt. Unter „Laufend und offen“ verlinken und jeden Punkt in den nächsten Plan übernehmen.

<!-- rule:WV-11 -->
## Die erste Vollsuite grün bekommen

- **Überholte Verträge vor dem Bau suchen.** Wer sichtbare Texte, Reihenfolgen, Maße oder die Anzahl eingebauter Dinge ändert, sucht im Testbaum nach dem alten Wert, nimmt die Treffer in seinen Filter und stellt sie gleich scharf um. Die Leitung wiederholt die Suche über alle Berichte.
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
Prüfe, ob alle Arbeiter fertig sind, WV-15 bestanden ist und die Vollsuite auf dem integrierten Stand grün beendet wurde. Dann im erlaubten Umfang ohne Rückfrage bauen, fertiges Artefakt selbst testen, Exit-Code direkt prüfen, installieren und veröffentlichen. Bei roten Tests, ungeklärtem Befund oder blockiertem Arbeiter keine Auslieferung. Mit Lücke und Vorschlag nachfragen.

Am Wellenende Handoff ohne Warten auf Meldungen schreiben und deren Stand aufnehmen. Im Fall WV-20 nur noch den Abschluss als neue Revision nachtragen.

<!-- rule:WV-20 -->
## Überlappende Wellen

Sind alle Themen gemergt und fehlen nur Vollsuite, Sichtprüfung und Paket:

1. Beim Übergang alle Fragen ins Handoff schreiben. Offene Prüfungen einschließlich laufender Suite nennen. Nach dem Paket folgt der Nachtrag (WV-12).
2. Die nächste Welle mit den Themen starten, die keine Antwort des Nutzers brauchen, gespeist aus der Sammeldatei (WV-13). Zum Start genau eine beschreibbare Zwischenrufe-RTF anlegen (HF-07). Zuvor den alten Eingang nach HF-07 abschließen.
3. Bis zum Paket im Merge-Ordner weder bauen noch mergen; die neue Welle arbeitet in eigenen Worktrees.

Arbeitsordner und Testkopien nur mit Freigabe und nach Prüfung auf offene Änderungen aufräumen.

<!-- rule:WV-16 -->
## Startskripte

Vor der Welle mit einem Probeauftrag prüfen, dass der Agent wirklich geantwortet hat; das Ende des Warteprozesses belegt das nicht. `set -u` behalten und `${NAME}` schreiben, sobald ein Nicht-ASCII-Zeichen folgt: Bash 3.2 unter macOS liest `$NAME“` sonst als anderen Namen.

<!-- rule:WV-17 -->
## Drei Fehlschläge am selben Hindernis

Nach drei gescheiterten Läufen desselben Schritts stoppen und als blockiert melden: Befehl, Fehler, Exit-Code, Revision, Hypothesen mit Beleggrad und die Messung, die sie unterscheidet. Die Leitung entscheidet weiter. Umbenannte Befehle oder andere Parameter setzen den Zähler nicht zurück; Warten auf eine belegte Sperre zählt nicht. Pflichtprüfungen bleiben offen.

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
## Veröffentlichung prüfen

Halte dich an die Freigabe und die Zweigregeln des Projekts. Prüfe für jedes betroffene Repository den Zielzweig und die tatsächlich veröffentlichte Revision. Melde lokale und veröffentlichte Änderungen getrennt. Ungeprüfte oder private Arbeit bleibt lokal.

Siehe [Codex](codex.de.md), [Claude Code](claude-code.de.md), [Modellrouting](model-routing.de.md) und [Beleggrenzen](evidence-scope.de.md).
