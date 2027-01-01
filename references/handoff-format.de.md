# Handoff-Format

<!-- rule:HF-01 -->
## Neue Revision, klarer Eingang

Jede Übergabe ist eine neue datierte Datei; eine beantwortete Quelle bleibt unverändert. Nur der gespeicherte Stand gilt. Ungespeichertes als Lücke benennen und um Speichern bitten.

Es gibt genau einen aktiven Eingang: bis zum Wellenstart den Sammlungsfuß des Handoffs, danach die Zwischenrufe-Datei. Der andere Ort verweist nur darauf.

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
## Erledigt braucht Belege; Ablage im Archiv

Erledigt ist, was Artefakt, Commit, Status oder Test belegt. „Gestartet“, „Datei vorhanden“ und Agentenmeldungen genügen nicht. Offene manuelle Prüfungen mit genauem Schritt nennen.

Markdown und RTF entstehen von Anfang an in `<projekt>/handoff-archiv/` und bleiben dort, damit verlinkte Pfade halten. Liegt ein älteres beantwortetes Handoff noch woanders, nach Übernahme der Antworten mit `mv` dorthin. Die Zwischenrufe-Datei liegt im Projektstamm; der Nutzer räumt sie selbst weg.

<!-- rule:HF-05 -->
## Vorgänger vollständig lesen

Vor dem Schreiben den Vorgänger von der ersten bis zur letzten Zeile lesen, große Dateien in Blöcken. Kürzen, Filtern oder nur nach `>>>Userantwort:` suchen lässt ganze Abschnitte verschwinden. Nicht auf weitere Agentenmeldungen warten: sie kommen unter „Laufend und offen“.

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

Das Handoff ist fertig, wenn alle 17 vorhanden sind; vor dem Rendern gegen die Datei prüfen.

<!-- rule:HF-07 -->
## Zwischenrufe-Datei

Pro Welle genau eine beschreibbare RTF im Projektstamm. Der Nutzer liest und schreibt in derselben Datei. Das Skript `scripts/zwischenrufe.sh` setzt Marken und Antworten. Direkt unter Pfad, Stand und Titel stehen `AB HIER NEUE ZWISCHENRUFE` und ein leeres goldenes `>>> `. Nach jeder Antwort erscheint dort ein frisches Feld.

| Zeitpunkt | Befehl | Wirkung |
| --- | --- | --- |
| Wellenstart | `neu DATEI.rtf "Titel"` | Datei anlegen und im Hintergrund öffnen |
| Jede Nachricht, jedes Aufwachen | `lesen DATEI.rtf` | Eingaben überall mit einer Zeile Umgebung zeigen, Stand merken, auf geändertes Handoff hinweisen |
| Vorschau | `zeigen DATEI.rtf` | Wie lesen, ohne den Stand zu merken |
| Nach dem Bearbeiten | `antworten DATEI.rtf ANTWORT.md` | Stand sichern und prüfen, Änderungen an Ort und Stelle übernehmen, oben antworten und wieder öffnen (RT-07) |
| Vor Zugende | `pruefen DATEI.rtf` | Erst bei Exit 0 ist alles gelesen und beantwortet und das Feld bereit |

„Offen von dir“ direkt unter dem Eingabefeld enthält alles, was der Nutzer noch tun, testen oder entscheiden muss, auch jeden im Chat genannten offenen Punkt. Beschreibe jeweils, was ansteht, warum, wo (klickbarer Link oder genauer Menüweg) und seit wann. Die Liste muss Stunden später ohne Chat verständlich sein. Darunter folgen die Zwischenrufe im Wortlaut, neueste zuerst, jeweils mit ihrer Antwort. Ein Handoff ist erst bei Sitzungswechsel oder Wellenende nötig.

`antworten DATEI.rtf ANTWORT.md --offen OFFEN.md` aktualisiert die Liste. Eine Zeile beginnt einen Punkt, mindestens zwei Leerzeichen rücken Folgezeilen ein. `## ` beginnt eine Zwischenüberschrift. Ohne `--offen` bleiben offene Punkte erhalten. Erst `lesen`, dann antworten. Ausgefüllte Felder wandern samt ganzem Punkt ins Zitat, leere Gruppen entfallen.

Fehlt eine bisher unbeantwortete erste Zeile, stoppt das Skript vor dem Speichern mit Exit 3. Zum Entfernen `--erledigt "eindeutiger Anfang der ersten Markdown-Zeile"` je Punkt angeben, zum Umformulieren zusätzlich den neuen Punkt in `--offen` eintragen. Das gilt auch beim Leeren der Liste.

Jede neue RTF beginnt mit einem leeren Abschnitt „Bisher in dieser Welle“ ganz unten. Für Englisch bei `neu` nach dem Titel `--lang en` angeben. Mit `antworten DATEI.rtf ANTWORT.md --tagebuch NOTIZEN.md` oder separat mit `tagebuch DATEI.rtf NOTIZEN.md` aktualisieren.

Je Zeile etwa `suche | läuft | Suche | Test offen`. Status ist `läuft`, `erledigt` oder `entschieden`. Derselbe Schlüssel ersetzt den Eintrag und setzt ihn mit aktueller Uhrzeit nach oben. Gelöschte Schlüssel bleiben in `format.json` für die Welle gesperrt. Anmerkungen als Zwischenrufe lesen und beantworten. Ungesicherte oder offene Eingaben blockieren den Einzelbefehl `tagebuch`. Beide Archivbefehle lassen das Tagebuch stehen.

`kompakt DATEI.rtf [--behalte N]` läuft nach jeder RTF-Antwort. Es bewahrt Kopf, Eingabefeld, „Offen von dir“ und die jüngsten N Antworten (Vorgabe 3) samt Nutzertext. Antworten ohne Nutzertext zählen mit. Alles darunter wandert wörtlich und in gleicher Reihenfolge oben ins Archiv `zwischenrufe-archiv/DATEI-archiv.rtf`, auch beschädigte Trennlinien und ungepaarter Text. `--behalte 0` archiviert den ganzen Verlauf.

`kuerzen DATEI.rtf [--behalte N] [--sofort]` verschiebt nur vollständige Paare. Beide Befehle beachten `WARM_HANDOFF_ARCHIVE_MINUTES` (Vorgabe 0, `--sofort` überspringt die Frist), sichern den Eingang und lesen das Archiv vor dem Ersetzen zur Prüfung zurück. Ungesicherte, ungelesene oder unbeantwortete Eingaben stoppen das Kürzen (Exit 3).

Bei Exit 3 gibt es keine neue Antwort. Editorzustand oder Anhänge klären, neu lesen, Antwort ergänzen und erneut versuchen. Exit 4 bedeutet ungelesen, 5 gelesen und unbeantwortet, 6 fehlende Marke.

Laufende `.md` behalten den bisherigen Ablauf mit angehängter Antwort, `Neue Zwischenrufe gelesen: ja/nein` und Endmarke. Zur Umstellung zuerst speichern, dann `umstellen ALT.md NEU.rtf [TITEL]`. Die alte Datei bleibt unberührt. Die RTF enthält die bisherigen Blöcke im Wortlaut, neueste zuerst. Nur dort weiterarbeiten.

- Kurzes sofort beantworten, den Rest nach WV-13 einordnen und das in der Antwort sagen.
- Speichern ist keine Anfrage: keine Dateiwächter, keine Speicher-Hooks. Gelesen wird bei jedem ohnehin stattfindenden Aufwachen.

<!-- rule:HF-08 -->
## Nur neue Eingaben wörtlich

Die Sammlung enthält wörtlich, was der Nutzer seit dem Vorgänger neu eingegeben hat: dessen Sammlungsfuß, die Zwischenrufe-Datei und die Chatnachrichten der Welle. Antworten aus den Antwortfeldern des Vorgängers erscheinen nur unter „Was ich daraus gemacht habe“, eine Zeile je Punkt:

`F2 → Skill gekürzt (Quelle: _handoff-<projekt>-<datum>-CL, F2)`

Ältere Originale ersetzt eine Zeile: `Ältere Originale: <absoluter Pfad des Vorgängers>, Abschnitt „<Name>“`. Drei Bedingungen halten das verlustfrei:

1. Jeder noch offene ältere Wunsch steht mit Quelle und Uhrzeit unter „Laufend und offen“.
2. Der Vorgänger wird trotzdem vollständig gelesen (HF-05).
3. Ist der Vorgänger nicht auffindbar, werden seine Originale noch einmal wörtlich übernommen.

`scripts/sammlung-pruefen.sh` prüft das gegen den direkten Vorgänger.

<!-- rule:HF-09 -->
## Kennung, Kopf und Nachträge

Kopf: Zeile 1 der eigene absolute Pfad, Zeile 2 `Stand:` aus `date`, dann als eine ungeteilte Zeile ohne `>>>` `Ich habe das Handoff bearbeitet: <eigener .rtf-Pfad>`, dann der Titel mit Projekt, Datum und Kennung. Im RTF ersetzt `handoff-rtf.sh` Zeile 1 durch den RTF-Pfad.

- Die Kennung ist in Dateiname, Titel, Kopierzeile und Bearbeitungshinweis dieselbe. Beim Kopieren einer Revision jeden Selbstverweis ersetzen.
- Nachträge kommen ins Markdown und werden eine neue Revision. Das RTF nie direkt ändern.
- Vor und nach dem Rendern `scripts/handoff-pruefen.py <handoff.md>` ausführen, dazu `scripts/sammlung-pruefen.sh` mit dem beantworteten Vorgänger als gespeichertem RTF.

**Stempel:** Die erste Antwort auf jede neue Nutzernachricht, auch auf einen Zwischenruf, beginnt mit `Name, TT.MM.JJJJ-HH:MM` aus `date`; Zwischenmeldungen derselben Kette tragen keinen. Der Nutzer zählt daran seine Anfragen.

<!-- rule:HF-10 -->
## Archiv

RTF-Handoffs bleiben dauerhaft im Archiv. Markdown-Quellen darf der Nutzer löschen; der Agent löscht kein Handoff. Die wörtliche Sammlung bleibt neben der Deutung bestehen.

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
