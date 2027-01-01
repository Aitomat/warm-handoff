# Handoff-Format

<!-- rule:HF-01 -->
## Ein Eingang
Neue datierte Revision anlegen, Beantwortetes bewahren. Ungesichertes als Lücke nennen und um Speichern bitten. Bis Wellenstart gilt nur der Handoff-Fuß, danach nur die RTF aus HF-07. Der andere Ort verweist darauf.

<!-- rule:HF-02 -->
## Inhalt der Kernabschnitte

- **Ziel und Autorisierung:** Ergebnis, erlaubte und verbotene Aktionen, Dateibesitz.
- **Verifizierter Stand:** Branch/HEAD, geänderte Dateien, bestandene Prüfungen, Belegpfade.
- **Laufend und offen:** gestartete Arbeit, Abhängigkeiten, Unbekanntes, echte Blocker, offene ältere Wünsche mit Quelle, Verweis auf die Sammeldatei (WV-13).
- **Entscheidungen und Fragen:** nur, was der Nutzer entscheiden muss; unter jeder Frage `>>>Userantwort:` und ein leerer goldener Absatz.
- **Gedächtnis:** wenige dauerhafte Regeln, getrennt von den nächsten Schritten.

<!-- rule:HF-03 -->
## Original und Deutung trennen

Wörtliche Blöcke stehen zwischen `<!-- user-original:start -->` und `<!-- user-original:end -->`, mit unveränderter Rechtschreibung und Reihenfolge. Antworten, Entscheidungen und Zusammenfassungen stehen außerhalb.

<!-- rule:HF-04 -->
## Beleg und Ablage
Dateien, Commits, Status oder Tests selbst prüfen (EV-03). Ausstehende Handprüfungen konkret nennen.

Markdown und RTF direkt in `<projekt>/handoff-archiv/` anlegen, damit Links halten. Ältere Dateien nach Übernahme der Antworten nur mit Freigabe und bei freiem Ziel dorthin verschieben. Den Eingang im Projektstamm räumt der Nutzer selbst weg.

<!-- rule:HF-05 -->
## Vorgänger vollständig lesen

Lies zuerst diese Referenz ganz, danach den gespeicherten Vorgänger vollständig (macOS `textutil -convert txt -stdout DATEI.rtf`). Dokumentiere bei langen Dateien Pfad und lückenlose Zeilenbereiche bis zum Ende. Filter und Vorschauen verlieren Wünsche. Gleiche jeden Abschnitt inhaltlich ab. Ausstehende Meldungen kommen ohne Warten unter „Laufend und offen“.

<!-- rule:HF-06 -->
## Verbindliche Abschnittsfolge

1. **Kopf mit Kopierzeile** (HF-09)
2. Bearbeitungshinweis
3. Der Stand in drei Sätzen
4. Ziel und Autorisierung
5. Verifizierter Stand
6. Laufend und offen
7. Sammlung des Nutzers, wörtlich, nach Quelle getrennt, nur neue Eingaben (HF-08)
8. Was ich daraus gemacht habe
9. Entscheidungen und Fragen mit `>>>Userantwort:`
10. Testliste mit `>>>Userantwort:` je Punkt (HF-11), Film oben (HF-12)
11. Der rote Faden
12. Kurz-Roadmap
13. Messung der Welle
14. Hauptdokumente und weitere Dokumente
15. Gedächtnis (Langzeit/Kurzzeit)
16. Logbuch
17. `SAMMLUNG FÜR DAS NÄCHSTE HANDOFF`

Setze für die Teile 2–17 Überschriften der zweiten Ebene, damit HF-09 die Reihenfolge prüfen kann.

<!-- rule:HF-07 -->
## Zwischenrufe-Datei

Zum Wellenstart `scripts/zwischenrufe.sh neu <Projektstamm>/_zwischenrufe-<PROJEKT>-<datum>-<welle>.rtf "Titel"` aufrufen (Projekt in Großbuchstaben). Für Hooks `ZWISCHENRUFE_DATEI` auf diesen Pfad setzen. Eine beschreibbare RTF, Neuestes oben. Nur das Skript setzt Marken und Antworten. Es erneuert unter Pfad, Stand und Titel die Marke `AB HIER NEUE ZWISCHENRUFE` und das leere goldene `>>> `.

1. Bei jeder Nachricht, Agentenmeldung oder geplanten Weckzeit vor dem Handeln `lesen DATEI.rtf` aufrufen. Es merkt sich gespeicherte Änderungen an jeder Stelle und meldet geänderte Handoffs. `zeigen` dient nur der Vorschau. Keine Überwachung, Abfrageschleifen oder Speicher-Hooks. Jeden Punkt auch bei erneutem Lesen nur einmal zählen. Arbeit nach WV-13 starten, ohne auf das Antwortbündel zu warten.
2. Chatfragen sofort im Chat beantworten und im nächsten Bündel festhalten. Dringendes sofort behandeln. Sonst bei 5–10 Punkten, Themenwechsel oder Abschluss antworten. Keine Leerquittungen. Vor `antworten DATEI.rtf ANTWORT.md` neu lesen. Es sichert und schließt nur diese Datei, zitiert das Original, antwortet über dem bisherigen Verlauf und öffnet sie wieder (RT-07).
3. Nach Antworten und vor Abschluss `pruefen DATEI.rtf` aufrufen. Exit 0 bestätigt ein bereites Feld. Beim Sammeln bedeutet 5 gelesen und offen. Neue Eingaben (4) beim nächsten regulären Lesen berücksichtigen, zum Abschluss gleich neu lesen. Bei 6 Marke oder Feld prüfen. Zum Abschluss Reste beantworten und 0 verlangen.

**Offene Punkte.** Neue Fragen unten in der Antwort mit Zusammenhang stellen. Erst nach der nächsten Nutzereingabe, auch auf einem anderen Kanal, gespeicherte Felder, Verlauf, Handoff und Chat abgleichen. Wecker, erneutes Lesen und Agentenmeldungen zählen nicht. Im nächsten Bündel kommen nur unbeantwortete Fragen und ausstehende Nutzeraufgaben, Tests und Entscheidungen unter „Offen von dir“. Prüfe Inhalt und Zeitpunkt. Übernimm offene Fragen auch ohne weitere Eingabe ins Handoff. Das Skript erkennt eine identische neue Fragezeile mit `?` am Ende in beiden Bereichen. Nenne jeweils was, warum, wo (klickbarer Link oder genauer Menüweg) und seit wann.

- `--offen OFFEN.md` ersetzt die Liste. Ein Punkt je Zeile, Folgezeilen mindestens zwei Leerzeichen einrücken, `## ` für Gruppen. Ohne Option bleiben offene Punkte erhalten. Ausgefüllte Felder wandern samt Punkt ins Zitat. Leere Gruppen entfallen.
- Chatantworten mit `--erledigt "eindeutiger Markdown-Anfang"` je Punkt schließen. Zum Umformulieren zusätzlich den Ersatz eintragen. Fehlende offene Punkte (auch bei leerer Liste) oder erneut eingereichte erledigte Erstzeilen stoppen das Speichern mit Exit 3. Verschiedenen Anliegen verschiedene Erstzeilen geben.

**Tagebuch.** „Bisher in dieser Welle“ beginnt leer am Ende (Englisch mit `--lang en` nach dem Titel bei `neu`). Mit `--tagebuch NOTIZEN.md` beim Antworten pflegen oder bei gesichertem, abgearbeitetem Eingang separat mit `tagebuch DATEI.rtf NOTIZEN.md`. Je Thema eine Zeile wie `suche | läuft | Suche | Test offen`. Status ist `läuft`, `erledigt` oder `entschieden`. Gleicher Schlüssel aktualisiert den Eintrag mit Uhrzeit ganz oben. Gelöschte Schlüssel bleiben diese Welle in `format.json` gesperrt. Anmerkungen als Zwischenrufe behandeln.

**Lesefassung und Archiv.** Die aktive RTF ist zugleich die Lesefassung. `kompakt DATEI.rtf [--behalte N]` läuft automatisch nach jeder Antwort. Kopf, Eingabe, offene Liste, Tagebuch und die letzten drei Antworten samt Originalen bleiben. Antworten ohne Nutzertext zählen mit. Älteres wandert samt beschädigten oder ungepaarten Texten wörtlich in gleicher Reihenfolge oben ins `zwischenrufe-archiv/DATEI-archiv.rtf`. Null archiviert den ganzen Verlauf.

`kuerzen DATEI.rtf [--behalte N] [--sofort]` verschiebt nur vollständige Paare. Beide sichern den Eingang und prüfen das Archiv vor dem Ersetzen durch Rücklesen. Beide beachten `WARM_HANDOFF_ARCHIVE_MINUTES` (Vorgabe 0, bei `kuerzen` mit `--sofort` überspringen). Ungesicherte oder offene Eingaben stoppen das Kürzen (3).

Bei Exit 3 Ursache klären (Editor, Anhang, Liste oder neue Eingabe), neu lesen, ergänzen und erneut versuchen. Scheitert das Kürzen nach dem Schreiben, vor dem Wiederholen die gespeicherte Antwort prüfen, damit sie nur einmal erscheint.

Gespeichertes altes Markdown (`Neue Zwischenrufe gelesen: ja/nein`) einmal mit `umstellen ALT.md NEU.rtf [TITEL]` übernehmen. Original bewahren. Existiert das Ziel, beide Originale erhalten und prüfen, ob alles übernommen wurde. Bei Lücken eine neue Revision anlegen. Nur in der geprüften RTF fortfahren.

<!-- rule:HF-08 -->
## Nur neue Eingaben
Neuen Fuß-, Zwischenruf- und Chattext wörtlich übernehmen. Chat und Zwischenrufe samt Archiv getrennt vom Fuß nach HF-09 prüfen. Antworten aus Vorgängerfeldern nur unter „Was ich daraus gemacht habe“ zuordnen, je eine Zeile wie `F2 → gekürzt (Quelle: Dateiname, F2)`.

Nach HF-05 genügt `Ältere Originale: <absoluter Vorgängerpfad>, Abschnitt „<Name>“`. Ältere offene Wünsche mit Zeit und Quelle unter „Laufend und offen“ führen. Fehlt der Vorgänger, seine Originale erneut wörtlich übernehmen.

<!-- rule:HF-09 -->
## Kennung, Kopf und Nachträge

Kopf: Zeile 1 der eigene absolute Pfad, Zeile 2 `Stand:` aus `date`, dann als eine ungeteilte Zeile ohne `>>>` `Ich habe das Handoff bearbeitet: <eigener .rtf-Pfad>`, dann der Titel mit Projekt, Datum und Kennung. Im RTF ersetzt `handoff-rtf.sh` Zeile 1 durch den RTF-Pfad.

- Die Kennung ist in Dateiname, Titel, Kopierzeile und Bearbeitungshinweis dieselbe. Beim Kopieren einer Revision jeden Selbstverweis ersetzen.
- Nachträge kommen ins Markdown und werden eine neue Revision. Das RTF nie direkt ändern.
- Vor dem Rendern `scripts/handoff-pruefen.py NEU.md` und `scripts/sammlung-pruefen.sh NEU.md VORHER.rtf` ausführen. Den gespeicherten Vorgänger ausdrücklich angeben, damit die Prüfung bei fehlendem Markdown-Zwilling greift. Nach dem Rendern den ersten Befehl mit `--rtf NEU.rtf` wiederholen und `scripts/sammlung-pruefen.sh NEU.rtf VORHER.rtf` ausführen. Auch die Ausgabe auf alle 17 Teile prüfen.

<!-- rule:HF-10 -->
## Archiv
RTFs und Originale dauerhaft bewahren. Nur der Nutzer darf Markdown-Quellen entfernen. Nie `rm` für Handoffs verwenden.

<!-- rule:HF-11 -->
## Testliste als Vorab-Abnahme A/B/C

Ein Prüf-Agent sortiert die Tests vor; die Fragen bleiben unverändert im Handoff.

- **A, nur du:** braucht echte Hardware oder echtes Erleben. Pflicht-Tests zuerst, je Test `>>>Userantwort:`.
- **B, Bild genügt:** gerenderte Bilder in einer lokalen Galerie, je Bild ein Satz „worauf achten“, ein gemeinsames Antwortfeld „nur Abweichungen“.
- **C, belegt:** benannter Test oder geprüftes Bild; keine Aktion.

Im Zweifel A. Oben stehen Zahl je Gruppe und geschätzte Zeit. Prüfwerkzeuge ergänzen dem Prüfling nichts; fehlende Teile sind ein Befund. Die echte App des Nutzers bleibt ohne Computersteuerung. Die Vorab-Abnahme ist ein Begleitdokument mit eigenem RTF-Zwilling.

<!-- rule:HF-12 -->
## Film für die Sichttests

Ab etwa vier Tests in Gruppe B steht oben in der Testliste ein Film aus den markierten Bildern: absoluter Pfad, Länge, Bilderordner, dann das gemeinsame Antwortfeld „nur Abweichungen“. Jede Nummer im Film steht auch in der Testliste, mit ihrem Beleg (bedient oder gerendert). Ohne Antwort bleibt ein Test unbestätigt. Erzeugen und Datenschutzprüfung: [Sichtprüfung](visual-review.de.md).

Siehe [Wellen-Ausführung](wave-execution.de.md), [Beleggrenzen](evidence-scope.de.md) und [RTF unter macOS](rtf-macos.de.md).
