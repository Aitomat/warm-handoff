/Users/pro16/Code/warm-handoff/references/wave-execution.de.md
Stand: 12.10.2026, 23:28

# Autorisierte Arbeitswellen

<!-- rule:WV-01 -->
## Autorisierung und Plan

Eine Welle beginnt erst, nachdem der Nutzer Ziel und Nebenwirkungen autorisiert hat. Speichere vor dem Start der Arbeiter einen Plan. Halte je Paket fest: ID, Ergebnis, exklusive Pfade, Abhängigkeiten, Akzeptanzkriterien, gegebenenfalls Modell oder Effort, verbotene Aktionen und Berichtspfad.

Arbeiteraufträge dürfen die geltenden Nutzerregeln nicht still einschränken. Engere Dateigrenzen sind möglich, das Abschalten einer Nutzerregel nicht; bei einem Konflikt mit Hostrechten die Regel und den offenen Schritt ausdrücklich nennen.

Vor dem Start Pläne, Berichte und Handoffs auf vergebene Wellennummern prüfen und die nächste freie Nummer im Plan reservieren. Je Projekt gilt eine gemeinsame Folge für alle Hosts und Sitzungen: „Welle 9“ und „Codex-Welle 9“ dürfen keine verschiedenen Wellen sein. Fortsetzungen derselben Welle behalten ihre Nummer; die Vergabe serialisieren.

<!-- rule:WV-02 -->
## Kapazität und Besitz

Lies die tatsächliche Agentenübersicht des Hosts und die Maschinengrenzen. Versprich nie mehr Parallelität als vorhanden. Jeder beschreibbare Pfad gehört genau einem Agenten. Teile nach Dateien und unabhängig prüfbaren Ergebnissen. Serialisiere Builds, gemeinsamen Testzustand, veränderliche Dienste, Integration und Veröffentlichung.

<!-- rule:WV-03 -->
## Direkte Arbeiter und optionaler Wächtermodus

Direkte Arbeiter eignen sich für unabhängige Pakete. Wächter eignen sich für Pakete mit Koordination, Review oder Integration. Füge keine Wächterschicht nur für Bezeichnungen hinzu.

Bezeichne jeden Agenten im Plan und im Bericht gleich: `A · Thema · Modell/Effort`.

Teure Builds und Tests laufen hinter einem gemeinsamen Projekt-Lock, gehalten von
der im Plan benannten Rolle. Ein Verzeichnis-Lock ist atomar; die PID darin macht
ein verwaistes Lock nach einem Absturz erkennbar, ohne dass jemand ein fremdes
laufendes Lock entfernt:

```sh
L=/tmp/<projekt>-build.lock
while ! mkdir $L 2>/dev/null; do
  P=$(cat $L/pid 2>/dev/null); [ -n "$P" ] && ! kill -0 $P 2>/dev/null && rmdir $L 2>/dev/null; sleep 30
done; echo $$ > $L/pid
… build/tests …; rm -f $L/pid; rmdir $L
```

**Warten heißt warten, nie melden.** Wer am Lock hängt, schreibt keinen
Zwischenbericht „blockiert" und startet keinen zweiten Versuch daneben. Tests
laufen über das Testskript des Projekts, nicht als roher Toolchain-Aufruf;
`TMPDIR=/tmp` setzen. **Ein Build je Themen-Wächter, ganz am Ende — nicht je
Arbeiter:** der Wächter sammelt die Arbeiterergebnisse ein und baut einmal über
den integrierten Stand. Wächter beenden ihre eigenen Warteschleifen und
Hintergrundprozesse, bevor sie den Bericht schreiben; ein Bericht neben einem
noch laufenden eigenen Hintergrundlauf ist kein Bericht.

Projekte können ausdrücklich den **Wächtermodus** wählen. Dann laufen substanzielle Recherche, Analyse, Umsetzung, QA, Sichtprüfung, Berichte und Handoff-Erstellung über einen Wächter mit seinen Arbeitern. Die Hauptsession beschränkt sich auf knappe Koordination, notwendige Entscheidungen und gebündelte Abnahme; sie dupliziert keine Detailarbeit parallel. Nutze kurze eigenständige Briefe und automatische Ergebniszustellung. Frage nicht vor 25 Minuten nach Status, außer es gibt einen echten Blocker. Fehlen Plätze, nenne die Hostgrenze und stelle die Arbeit an oder verkleinere die Welle, statt Doppelarbeit zu leisten.

<!-- rule:WV-04 -->
## Ein einziger Bau-Slot

Es läuft genau EIN Build gleichzeitig. Die Grenze ist der Speicher, nicht die
Zahl der Agenten: einmal gemessen auf einem speichergebundenen Laptop, machten
zwei gleichzeitige Builds eines kompilierten Projekts die Maschine für Stunden
unbenutzbar, während zehn denkende Agenten kaum auffielen. Frühere Fassungen
dieses Skills erlaubten zwei Slots; ein Slot ersetzt sie.

- **Die Sperre gehört in das Testskript des Projekts, nicht in den Auftrag des
  Arbeiters.** Ein Auftrag ist eine Bitte — in einer gemessenen Welle bauten
  trotzdem sechs von vierzehn Arbeitsverzeichnissen gleichzeitig. Ein Skript ist
  ein Tor, durch das jeder Arbeiter muss.
- **Ein Abschlussbau zählt nur, wenn er die Tests erreicht hat.** Ein Lauf, der
  vor dem ersten Test abbricht (Werkzeug, Zwischenspeicher, Umgebung), ist kein
  Abschlussbau und wird innerhalb der Versuchgrenze aus WV-17 wiederholt; wer nach seinem Lauf noch etwas ändert, fährt
  einen zweiten. Beide Läufe gehören in den Bericht. Die Regel spart Last; sie
  darf nie Belege unterdrücken.
- **Ein Build je Themenverantwortlichem, ganz am Ende** — nicht je Arbeiter. Der
  Verantwortliche sammelt die Arbeiterergebnisse ein und baut einmal über den
  integrierten Stand. Arbeiter und Subagenten bauen nicht, höchstens eine
  Syntax- oder Parse-Prüfung.
- **Zahl gleichzeitiger Arbeiter begrenzen** nach echten Hostplätzen, Besitz und
  frischen Rechnerwerten (WV-14). Eine Laptop-Faustregel ist keine Hostgrenze.
- Ein pausierter Build behält seinen Speicher; Pausieren hilft der CPU, nicht dem
  RAM. Die Antwort ist, den zweiten Build gar nicht erst zu starten.

Der Slot selbst, genommen, sobald höchstens ein Vorgänger noch offen ist:

```sh
TRASH=<Löschbar-Ordner des Projekts>          # nie rm; Leichen hierher verschieben
M=/tmp/<welle>-fertig; VOR="a b"              # meine Vorgänger in der Baureihenfolge
while [ "$(for v in $VOR; do [ -f $M-$v ] || echo x; done | wc -l)" -gt 1 ]; do sleep 30; done
L=""; while [ -z "$L" ]; do
  for s in 1; do C=/tmp/<projekt>-build-$s.lock
    if mkdir $C 2>/dev/null; then L=$C; break; fi
    P=$(cat $C/pid 2>/dev/null); [ -n "$P" ] && ! kill -0 $P 2>/dev/null && rmdir $C 2>/dev/null
    [ -f $C ] && mv $C "$TRASH"/lock-leiche-$s-$$   # Datei-Leiche statt Verzeichnis
  done; [ -z "$L" ] && sleep 30
done; echo $$ > $L/pid; uptime
… Build + gezielte Tests …
rm -f $L/pid; rmdir $L; touch $M-<ich>
```

Ein Lock-Verzeichnis, dessen PID nicht mehr lebt, wird mit `rmdir` geräumt. Ein
Lock, das als DATEI statt als Verzeichnis existiert, ist eine Leiche: in den
Löschbar-Ordner des Projekts verschieben, nie `rm`. Warten im Vordergrund
(Wartebefehl wiederholen; Host-Timeout bis 600000 ms ist in Ordnung), nie
losgelöst, und nie vor dem Ende des Builds melden. Vor dem Build `uptime` ins
Log, und im Bericht Load-Average und Wanduhrzeit gegen die vorige Welle stellen.

## Ausführung und Integration

Starte unabhängige Pakete nur gemeinsam, wenn der Host es unterstützt. Arbeiter müssen stoppen, bevor sie fremde Dateien anfassen. Ein Ergebnisbericht nennt geänderte Pfade, Tests, Belege, Grenzen und ungelöste Abhängigkeiten. Die Integration prüft den Diff und führt die kleinsten aussagekräftigen Kombinationsprüfungen erneut aus. Eine Startmeldung oder Arbeiterbehauptung ist kein Abnahmebeleg.

<!-- rule:WV-05 -->
## Kommunikation

Beim Wellenstart die Zwischenrufe-Datei als `.md` im Projektstamm anlegen und in einem Editor öffnen, in den der Nutzer schreiben kann (macOS: `open -a TextEdit "<voller Pfad>"`, nie in einem reinen Lese-Viewer wie dem cmux-Markdown-Tab), nie als RTF-Eingang; sie ist bis zum nächsten Handoff der einzige Eingang. Nur gespeicherte Ergänzungen lesen; Antworten in dieselbe Markdown-Datei anhängen, mit `Neue Zwischenrufe gelesen: ja/nein`, `ZWISCHENRUFE BIS HIER BEARBEITET — <Uhrzeit>` und `AB HIER NEUE ZWISCHENRUFE` plus leerer `>>>`-Zeile. Bei ungespeichertem oder unbekanntem Editorstand das Anhängen zurückstellen; nie selbst speichern oder schließen. Nach HF-07.

Nutze die automatische Fertigmeldung des Hosts für Routineergebnisse. Melde echte Blocker, Entscheidungen mit Umfangsänderung oder wesentliche Risiken. Halte den Nutzerfaden auf Entscheidungen und belegte Ergebnisse ausgerichtet. Nutzeranweisungen haben für den jeweiligen Ablauf Vorrang vor allgemeinen Delegationsempfehlungen. Prüfe bei jedem Aufwachen der Hauptsession die Änderungszeit der Zwischenrufe-Datei und lies sie, wenn sie sich geändert hat, bevor du handelst oder meldest. Nie die Datei selbst überwachen: kein Monitor, kein Dateiwächter, kein Speicher-Hook darf die Session wecken, weil der Nutzer Cmd-S gedrückt hat — Speichern ist keine Anfrage und darf nichts kosten (Nutzerregel vom 23.09.2026). Nur bei einem ohnehin stattfindenden Aufwachen lesen.

<!-- rule:WV-06 -->
## Rechte, die Bauagenten wirklich brauchen (14.09.2026)

Ein Arbeiter, der nicht bauen darf, liefert ungeprüften Code — das ist teurer als
jede gesparte Freigabe. Kläre diese vier Punkte, BEVOR die Welle startet, und
schreibe sie in den Auftrag jedes Arbeiters:

1. **Schreibrecht auf die Werkzeug-Zwischenspeicher.** Compiler und Paketmanager
   schreiben außerhalb des Arbeitsverzeichnisses (z. B. `~/.cache`). Fehlt das
   Recht, stirbt jeder Testlauf vor der Übersetzung. Beim Host ausdrücklich
   mitgeben (bei Codex: `--add-dir`), nicht hoffen.
2. **Verschachtelte Sandkästen auflösen.** Läuft der Agent schon in einer
   Sandbox, kann ein Werkzeug darin keine zweite aufspannen. Typischer Beleg:
   `sandbox_apply: Operation not permitted`. Lösung ist die Option des
   Werkzeugs, seine eigene interne Prüfung auszulassen — nicht das Abschalten
   der Host-Sandbox. Diese Option gehört wörtlich in den Auftrag, mit dem
   Zusatz: fehlgeschlagene Versuche zählen nicht gegen die Einmal-Bau-Regel.
3. **Zwischencommits vorschreiben.** Arbeiter, die erst am Ende committen,
   verlieren bei jedem Abbruch die ganze Arbeit. Nach jedem abgeschlossenen
   Punkt committen; am Ende darf zusammengefasst werden.
4. **Prozesslebensdauer klären.** Hintergrundprozesse der Hauptsession können
   mit ihr sterben. Prüfe, ob die gestarteten Arbeiter einen Abbruch der
   Hauptsession überleben, und starte lange Läufe nicht neben Abbruch-gefährdeten
   Hintergrundbefehlen.

Belegt am 14.09.2026 in Welle 62: drei Arbeiter lieferten ungeprüften Code
(Punkt 2), drei weitere verloren je eine Viertelstunde Arbeit (Punkte 3 und 4).

<!-- rule:WV-07 -->
## Last begrenzen und messen (14.09.2026)

Bau-Slots begrenzen die Zahl der Builds, nicht die Zahl der Prozesse. Ein
einziger Build startet so viele Compilerprozesse, wie die Maschine Kerne hat —
zwei gleichzeitige Builds legen den Rechner des Nutzers lahm. Belegt am
14.09.2026 in Welle 62: zwei Bau-Slots auf zwölf Kernen ergaben sechzehn
Compilerprozesse und einen Load-Average von 104; der Nutzer konnte kaum noch
arbeiten.

Deshalb gilt zusätzlich zu den Slots:

1. **Jobzahl je Build begrenzen.** Höchstens ein Viertel der Kerne pro Build
   (bei zwölf Kernen `-j 3`), damit zwei Builds zusammen die Hälfte der Maschine
   frei lassen. Die Option gehört in den Auftrag jedes Arbeiters.
2. **Freundlich bauen.** Build und Tests mit niedriger Priorität starten
   (`nice -n 10`), damit die Oberfläche des Nutzers Vorrang behält.
3. **Vorher und nachher messen.** Load-Average vor dem Wellenstart und am Ende
   notieren und in die Messung der Welle schreiben. Steigt der Load über die
   Kernzahl, war die Welle zu breit — die nächste läuft mit weniger
   gleichzeitigen Arbeitern.
4. **Der Rechner gehört dem Nutzer.** Wird er spürbar langsam, ist das ein
   Blocker, kein Schönheitsfehler: laufende Builds herabstufen (`renice +15`)
   statt sie abzubrechen, und die Breite der Welle sofort reduzieren.

<!-- rule:WV-08 -->
## Ein Rauchtest vor der Welle (14.09.2026)

Bevor die Welle startet, lässt du EINEN Arbeiter den kleinsten echten Bau- und
Testlauf machen — nicht die Hauptsession, sondern einen Arbeiter unter genau den
Rechten, die alle bekommen werden. Erst wenn dessen Lauf kompiliert, starten die
übrigen.

Belegt am 14.09.2026: Ohne Rauchtest liefen vier Wächter los, alle vier
scheiterten an derselben Sandbox-Hürde, und die Ursache fiel erst nach einer
Stunde auf. Ein einzelner Rauchtest hätte sie in drei Minuten gezeigt. Dieselbe
Panne war schon in der Welle davor aufgetreten — in anderer Form, mit derselben
Wirkung: ungeprüfter Code.

Prüfe im Rauchtest drei Dinge und halte sie im Wellenplan fest: der Arbeiter
kann schreiben, wo das Werkzeug schreiben muss; er kann bauen und testen; sein
Prozess überlebt einen Abbruch der Hauptsession. Wiederhole den Rauchtest,
sobald sich Host, Modell oder Rechtevergabe ändern.

Zweite Lehre desselben Tages: Die Breite der Welle ist nicht das Problem, die
Last ist es. Mit begrenzter Jobzahl je Build (WV-07) laufen mehr Arbeiter
gleichzeitig, ohne den Rechner zu lähmen — zwölf Themen in drei Staffeln kosten
mehr Wanduhrzeit als zwölf in zwei.

<!-- rule:WV-09 -->
## Vorflug-Liste, bevor der erste Arbeiter startet

Diese Liste läuft einmal, bevor irgendein Arbeiter gestartet wird. Jeder Punkt
hat eine gemessene Welle Stunden gekostet, als er übersprungen wurde:

1. **Werkzeug-Zwischenspeicher vorbereiten.** Vorgebaute native Module, die die
   Agenten-CLI braucht, gehören vor der Welle in ihren Plugin-Zwischenspeicher;
   sonst stößt jeder Arbeiter seine eigene Paketinstallation an (einmal gemessen:
   rund 1500 Prozesse und ein Load-Average von 148). Dasselbe gilt für
   Compiler-Zwischenspeicher: überholte vorher umbenennen oder räumen, nicht
   mittendrin.
2. **Rauchtest in einem Verzeichnis, das kein Arbeiter benutzt.** Ändert ein
   Arbeiter die Datei, die der Rauchtest gerade übersetzt, ist der Rauchtest
   wertlos. Siehe WV-08.
3. **Die Toolchain-Umgebung ausdrücklich setzen**, vor dem Aufruf des Testskripts
   in zusätzlichen Arbeitsverzeichnissen, wo ein nackter Aufruf die falsche
   Toolchain erwischen kann.
4. **Die vier Rechtepunkte aus WV-06 klären** und in jeden Auftrag schreiben.
5. **Eine Regeldatei für die Arbeiter schreiben und versionieren** — die
   Wellennummer anhängen, die Datei nie kopieren. Eine kopierte Datei bringt
   Sätze zurück, die der Nutzer längst verboten hat. Arbeiter lassen fremde
   Restdateien liegen und committen immer mit ausdrücklicher Dateiliste, nie mit
   einem Sammel-Add.

<!-- rule:WV-10 -->
## Choreografie: je Thema starten, früh mergen, spät bauen

Warten kostet die Welle, nicht das Bauen. Gemessen mit einem Bau-Slot und zehn
Themen:

- **Jeden Arbeiter starten, sobald SEINE Vorarbeit fertig ist** (die
  Datei:Zeile-Liste seines Themas), nicht erst, wenn die ganze Welle geplant ist.
  Die Staffelung ergibt sich dann von selbst, und der erste Bau läuft nach
  wenigen Minuten.
- **Arbeiter bauen im Vordergrund und pollen nie im Hintergrund.** Die
  Bauwarteschlange ist stumm; ein Arbeiter, der Warteschleifen in den Hintergrund
  legt, weckt sich und seine Nachbarn immer wieder: Ein beobachteter Arbeiter
  erzeugte alle sechs Sekunden eine Schleife und trieb den Load über 40, ein
  fertiger Arbeiter wurde jedes Mal mit großem Kontext neu geweckt. Das Verbot
  gehört wörtlich in jeden Auftrag. Schleift ein Arbeiter trotzdem: anhalten,
  seine Schleifen beenden, seinen Abschlusstest selbst fahren — seine Commits
  sind sicher.
- **Gebaute Verzeichnisse wiederverwenden statt frischer Arbeitsverzeichnisse.**
  Ein kopiertes Bauverzeichnis wird an einem neuen Pfad nicht wiederverwendet
  (absolute Pfade darin), der erste Bau dort ist also ein Komplettbau — mit einem
  Slot sind fünf frische Arbeitsverzeichnisse Stunden Warteschlange. Ist ein
  Arbeiter fertig, das nächste Thema in SEINEM Verzeichnis abzweigen und
  inkrementell bauen. Ein Thema auf den Branch eines Vorgängers stapeln, wenn
  beide dieselbe Datei anfassen, und die Restprozesse des fertigen Arbeiters
  beenden, bevor sein Verzeichnis weitergenutzt wird (nach Shells suchen, deren
  Kommando seine Logdatei nennt, nicht nur nach dem Ordner).
- **Die Welle nach erwarteter Dauer ordnen, Längstes zuerst.** Beim Planen die
  Themendauer schätzen und die drei oder vier längsten Themen zuerst starten;
  kurze Themen einzeln über die übrigen freien Plätze nachziehen. Gib dem
  längsten Themen-Wächter zuerst den Bau-Slot, danach dem nächstgrößten.
- **Früh mergen, spät bauen.** Jedes fertige Thema sofort in den Wellen-Branch
  mergen, nur Merge, kein Bau; Konflikte zeigen sich dann einzeln. Merge-Nachricht
  ausdrücklich mitgeben: Die Standardnachricht verliert Pflicht-Trailer
  stillschweigend.
- **Dateigrenzen in jedem Auftrag nennen** („NICHT anfassen: …"). Sechs parallele
  Themen mit klaren Grenzen ergaben null Konflikte.
- **Nie Quellen in einem Verzeichnis ändern, in dem gerade ein Bau läuft.** Eine
  späte Korrektur kommt in ein freies gebautes Verzeichnis auf eigenem Branch und
  wird nach der Suite gemergt.

<!-- rule:WV-11 -->
## Die erste Vollsuite grün bekommen

Eine Welle ist nur so schnell wie ihre erste Vollsuite; in einer gemessenen Welle
waren sechs Themen in einer halben Stunde gebaut und gemergt und brauchten danach
vier Vollsuiten bis Grün. Die Hebel:

- **Vor dem Bau nach überholten Verträgen suchen.** Wer sichtbare Texte,
  Menütitel, Meldungen, Layout-Reihenfolgen, Asset-Maße oder die ANZAHL
  eingebauter Dinge ändert, durchsucht VOR dem Bau den Testbaum nach der alten
  Zeichenkette oder Bezeichnung, nimmt jeden Treffer in seinen Testfilter und
  stellt ihn auf den neuen, gleich scharfen Vertrag um. Der Chef wiederholt die
  Suche über alle Arbeiterberichte vor der ersten Vollsuite. Überholte Verträge in
  alten Tests sind die häufigste Ursache zusätzlicher Suiten.
- **Ein Test, der zweimal fällt, ist kein „Wackler unter Last", bis es bewiesen
  ist.** Ein wiederholt fallender Test entpuppte sich als echte Kollision in einem
  kurzen Zufallssuffix. Nie auf einer roten Vollsuite installieren, wie plausibel
  die Ausrede auch klingt.
- **Ein Themenfilter deckt ältere Tests nicht ab, die ein Arbeiter außerhalb
  davon geändert hat.** Sie gehören in die Merge-Notizen; die Vollsuite ist ihr
  erster echter Lauf.
- **Jedes „nicht gefunden" eines Agenten mit einer eigenen Suche gegenprüfen**,
  bevor darauf gehandelt wird.
- **Beweis vor Auftrag.** Bei Absturz oder Hänger zuerst den Absturzbericht und
  das Diagnoseprotokoll der Anwendung lesen; der Auftrag nennt die Ursache dann
  als bewiesen, wahrscheinlich oder vermutet. Themen, die auf Vermutungen liefen,
  kosteten ganze Wellen; ein bewiesener Backtrace war in Minuten behoben.

<!-- rule:WV-12 -->
## Eine Welle abschließen

Das Fertiggate umfasst die erforderlichen unabhängigen Prüfungen nach WV-15. Fehlt deren Abnahme, bleibt die Welle offen.

Alle Arbeiter fertig **und** Vollsuite grün heißt: ohne Rückfrage abschließen —
bauen, selbst testen, tauschen, veröffentlichen und das Handoff schreiben.
Gefragt wird nur beim unsauberen Abschluss — rote Tests, ungeklärter Befund, ein
blockiert gemeldeter Arbeiter —; dann kein Artefakt, sondern die Frage, mit dem,
was fehlt, und einem Vorschlag.

Den Selbsttest am fertigen Artefakt selbst fahren, nicht am Arbeitsstand, bevor
es installiert wird, und den Exit-Code direkt aus dem Lauf abgreifen statt aus
einer Zusammenfassungszeile, die abgeschnitten oder umgeschrieben sein kann.

Der Eingang folgt derselben Uhr wie die Welle: Zwischen Handoff und Wellenstart
ist das Handoff der einzige Eingang; die Zwischenrufe-Datei als `.md` entsteht mit dem
Wellenstart und ist bis zum nächsten Handoff der einzige Eingang.

<!-- rule:WV-20 -->
## Überlappende Wellen: Handoff vor der Vollsuite, Rechner nie leer (Nutzer, 06.12.2026)

Sobald alle Themen gemergt sind und nur noch Vollsuite, Sichtprüfung und Bundle
fehlen, wartet der Chef nicht darauf. Die Reihenfolge:

1. **Handoff zuerst.** Das Handoff mit allen Fragen an den Nutzer entsteht, während
   die Vollsuite läuft. Vollsuite, Sichtprüfung und Bundle stehen darin unter
   „Laufend und offen“. Nach dem Bundle kommt nur ein kurzer Nachtrag dazu, etwa
   Version, Tausch und Testpunkte.
2. **Nächste Welle sofort.** Gleich danach startet die nächste Welle mit den Themen,
   die nicht von den Antworten des Nutzers abhängen. Damit beginnt auch die neue
   Zwischenrufe-Datei. Themen, die auf Antworten warten, werden nachgeschoben,
   sobald die Antworten da sind.
3. **Keine Bauten im Merge-Ordner, solange die Vollsuite läuft.** Die neue Welle
   arbeitet in eigenen Worktrees und testet auf den anderen Rechnern. Gemergt wird
   erst nach Vollsuite und Bundle.

Wörtlich (20:30): „aktuell stehen die beiden MacBook eher still und das muss ja
eigentlich nicht sein, wenn du jetzt schon die nächste Welle eigentlich klar
hättest“.

**Arbeitsordner sofort aufräumen.** Ist ein Auftrag gemergt und sein Ordner sicher
nicht mehr nötig, kommt er sofort in den Löschbar-Ordner des jeweiligen Rechners.
Das gilt für den Worktree auf dem Bau-Rechner und für die Testkopien auf den
Testrechnern. Bei Fernzugriff werden absolute Pfade verwendet. Ein Ordner, der
später noch gebraucht wird, bleibt liegen. Grund: Der Nutzer leert Löschbar und
den Papierkorb, wenn die Rechner gerade ruhig sind.

<!-- rule:WV-13 -->
## Zwischenrufe in der Welle: Fragen zuerst, Nachtrag, Kleine-Aufgaben-Spur (Nutzer, 08.10.2026)

Der Sinn der Zwischenrufe-Datei: Der Nutzer bleibt stundenlang kreativ, während die Agenten arbeiten. Drei Regeln verhindern, dass das ins Stocken gerät:

- **Fragen zuerst.** Liest der Chef ein beantwortetes Handoff oder neue Zwischenrufe, filtert er zuerst alle NEUEN Fragen des Nutzers heraus. Was er selbst beantworten kann, beantwortet er sofort, parallel zum Wellenstart: im Chat und als Kopie in der Zwischenrufe-Datei unter `Antworten zu deinen Fragen A, B, C …`. Tiefere Antworten liefern später die Fachagenten. In seinen Worten (22:50): „sobald dann so eine Zeit vergeht dazwischen vergisst man schon wieder was man gefragt hat“.
- **Nachtrag oder Folgeauftrag.** Ein Zwischenruf zu einem noch nicht gestarteten Auftrag kommt als datierter `Nachtrag` mit der wörtlichen Quellzeile in dessen Auftragsdatei. Einer zu einem laufenden Auftrag wird ein Folgeauftrag; den Auftrag eines laufenden Arbeiters nie ändern.
- **Kleine-Aufgaben-Spur.** Von N gleichzeitigen Agentenplätzen bekommt einer nur kleine Aufgaben, eine nach der anderen (Fragen, kleine Fixes), damit Kleines nicht bis zum Wellenende wartet. Lange und schwierige Aufträge starten zuerst auf den übrigen Plätzen (WV-10).

Siehe [Codex](codex.de.md), [Claude Code](claude-code.de.md), [Modellrouting](model-routing.de.md) und [Beleggrenzen](evidence-scope.de.md).

<!-- rule:WV-14 -->
## Dynamische Starts innerhalb harter Hostgrenzen

Agentenplätze, Schreibspuren und Bau-Slots sind getrennte Grenzen. Tatsächliche Gesamtplätze des Hosts (einschließlich Chef und Prüfern), aktuelle Agentenübersicht, freigegebene Schreibpfade, bereite Abhängigkeiten und den einzigen Build-Lock festhalten. Prozessnamenzähler sind Beobachtungen, keine Agentenübersicht. Der Nachtwunsch nach acht oder neun Arbeitern erweitert weder Hostkapazität noch Rechte.

Vor JEDEM Start und nach einer Fertigmeldung mit bereitem Folgeauftrag zeitgestempelte Rechnerwerte erfassen und den Besitz erneut prüfen. Originalwerte, Einheiten, Messalter, Lesefehler und Entscheidung aufzeichnen. Ein autorisierter macOS-Adapter kann memory_pressure, vm_stat, vm.swapusage und Last lesen; ein freier Prozentwert allein belegt weder Druckzustand noch genaue physische RAM-Belegung. Swapbelegung UND Swap-out-Zähler vergleichen: Sinkende Swapbelegung kann weitere Swap-outs verdecken. Fehlende oder veraltete Messung heißt zurückstellen, nicht null.

Projektschwellen ausdrücklich festlegen. Konservativer Erprobungsvorschlag: normaler Druck, gemeldeter freier Prozentwert mindestens 25, Ein-Minuten-Last unter logischer CPU-Zahl, kein Wachstum von Swapbelegung oder Swap-outs in zwei aufeinanderfolgenden Intervallen. Zwei Intervalle benötigen drei echte Proben. Vorgeschlagene Frischegrenze 120 Sekunden und Mindestintervall 30 Sekunden verhindern, dass alte oder beinahe gleichzeitige Proben als nachhaltige Erholung gelten; das sind Erprobungswerte, keine Betriebssystemstandards. Warnung/kritischer Druck, zu wenig Reserve, wachsender Swap, fehlende Messung oder kein freier Hostplatz heißt kein neuer Start. Laufende Arbeiter werden nicht beendet. Ein Zeitlimit lässt die Entscheidung offen und erzwingt nie den Start.

Sind alle Gates frei, EINEN bereiten Arbeiter starten und vor einem weiteren erneut messen. Längste bereite Aufgabe bevorzugen; Kleine-Aufgaben-Spur nur innerhalb derselben Gates. Tag-/Nachtbudgets nur mit dokumentierter Freigabe und vergleichbaren Messbelegen ändern. Mehr Speicherauslastung als Wunsch erlaubt kein Umgehen von Druck-, Swap-, CPU-, Host- oder Dateigates. Ein Bau gleichzeitig bleibt unabhängig von der Arbeiterzahl.

An natürlichen Kontrollpunkten messen. Ein Minutentakt braucht einen tatsächlich unterstützten, autorisierten Scheduler; sonst Messlücken dokumentieren. Laden des Skills installiert keine Überwachung und erzeugt keine Pollschleifen, Weckaufträge oder Cache-Warmhaltejobs. Token-, Quoten-, Cache- oder Kostenersparnis nur mit zuordenbaren Messungen und vergleichbarer Baseline behaupten.

**Beispiel aus einer gemessenen Welle** (Laptop mit 18 GB RAM und 12 Kernen, 57 Aufträge, 60 Agenten in 5,5 Stunden, gemessen vor jedem Start, nicht minütlich):

| Messgröße | Wert |
| --- | --- |
| Gleichzeitige Agenten | Spitze 11–12, meist 4–6 |
| Gemeldeter freier Speicher | 32–72 % |
| Swap | 3,5 GB am Start, Spitze 7,9 GB, als mehrere Bauten zusammenfielen |
| Ein-Minuten-Last | meist 4–7, Spitze 12,95 |
| Startbremse auf Halt | 7 Messungen in 5 Phasen, zusammen etwa 3,5 Minuten, nie länger als 90 s |

Die Lehre: Der Speicher hat diese Welle kaum gebremst, die langen Ketten schon — am Ende arbeiteten nur noch 1–3 Agenten, weil der Rest in Neuner-Ketten wartete. Ketten mit höchstens vier bis fünf Aufträgen planen, mehr Ketten parallel, die längsten zuerst. Dreimal wuchsen die Swap-out-Zähler, während die Swap-Belegung sank; also beide prüfen. Nachts darf das Budget höher liegen als tagsüber, weil der Nutzer dann nicht am Rechner arbeitet, es durchläuft aber dieselben Gates. Ein Bau gleichzeitig bleibt.

<!-- rule:WV-15 -->
## Unabhängige Abnahme vor einer Fertigmeldung

Abnahmefälle aus dem erwarteten Nutzerverhalten vor der Umsetzung schreiben. Lieferung durch unveränderlichen Commit oder Dateihashes festlegen; synthetische Bildschirmbelege enthalten Modus, Akzent, Maße und Aufnahmezeit. Ein frischer Prüfer erhält Nutzersoll, sichere synthetische Fälle, exakten Kandidaten und erlaubte Lesewerkzeuge. Vor seinem ersten Befund bekommt er weder Arbeitergespräch, vermutete Ursache, Fixbeschreibung, Umsetzungsbericht noch frühere Prüferbefunde. Leeren Kontext nutzen, keinen Fork mit der vollständigen Vorgeschichte. Zuerst Verhalten prüfen; nötige Codeeinsicht folgt nach den unabhängig dokumentierten Beobachtungen.

**Ein Befund zählt erst mit rotem Test.** Bevor jemand ihn behebt, wird er als fehlschlagender (roter) Test oder dokumentierte Nachstellung bewiesen; erst dann macht der Fix ihn grün. Was sich nicht rot machen lässt, ist Fehlalarm oder Messlücke, nie ein stiller Fix.

Jeden Befund als bestätigten Fehler, widerlegte Behauptung (Fehlalarm) oder offene Messlücke mit Nachstellung und Beleg führen. Fehlender Bericht heißt unbekannt, nicht null Fehler. Eindeutige Fehler von Doppelmeldungen und Testumgebungsfehlern trennen. Bestätigte Fehler und Fehlalarme auf alle entschiedenen Befunde beziehen; offene Befunde und Abdeckung ausweisen. Ein Standbild belegt weder Animation noch Fokus- oder Mehrbildschirmverhalten.

Der Projektplan bestimmt die Pflichtprüfer. Beispiel aus einem Projekt: jedes Paket bekommt einen frischen Prüfer aus einer zweiten Modellfamilie mit hohem Effort; schwierige oder unsichere Pakete und ausdrücklich markierte Zeilen zusätzlich einen unabhängigen dritten Prüfer. Verfügbarkeit prüfen; keine Providerbrücke voraussetzen. Beide prüfen denselben Kandidaten und liefern getrennt vor dem Vergleich. Fehlender Pflichtprüfer oder ungeklärter Widerspruch sperrt die Abnahme; Mehrheit ersetzt keinen Test.

Nach einem Fix den neuen Kandidaten festlegen, passende Prüfungen wiederholen und betroffenes Verhalten erneut abnehmen. Integration, Vollsuite sowie native oder Web-Abnahme binden an den finalen Kandidaten. Vor einem fertigen Handoff Pflichtprüfungen und kritische Belege abgleichen. Offene Meldungen beim Abschluss dokumentieren erlaubt einen ehrlichen Zwischenstand, kein Überspringen von Pflichtgates oder Fertigmarkieren einer offenen Welle. Bau, Tausch, Veröffentlichung und Push brauchen weiterhin ihre bestehende Freigabe.

<!-- rule:WV-16 -->
## Startskripte: vor der Welle mit einem Probeauftrag prüfen

Ein Startskript, das viele Agenten startet, scheitert für alle gleichzeitig. In einer Welle kostete ein Tippfehler alle Starts des Zweitmodells in den ersten 51 Minuten: Ein typografisches Anführungszeichen stand direkt hinter einem Variablennamen, und unter `set -u` meldete Bash `unbound variable`. Das Standard-Bash 3.2 unter macOS liest das erste Byte eines Nicht-ASCII-Zeichens hinter `$NAME` als Teil des Namens (nachstellbar: `bash -uc 'RUN=x; echo "$RUN“"'` scheitert, `${RUN}“` funktioniert).

- `${NAME}` schreiben, sobald hinter einer Variable etwas anderes als ein Leerzeichen oder einfache ASCII-Satzzeichen folgt; immer vor Anführungszeichen, Umlauten oder anderem Nicht-ASCII-Text.
- `set -u` in Startskripten behalten: Es macht den Fehler sofort sichtbar statt zu einem leeren Wert.
- Vor der Welle das Startskript einmal mit einem trivialen Probeauftrag laufen lassen und prüfen, dass der Agent wirklich gerechnet hat (eine Logzeile mit seiner Antwort), nicht nur, dass der Warteprozess endete. „Beendet“ von einem Warter belegt nicht, dass der Arbeiter lief.

<!-- rule:WV-17 -->
## Drei Fehlschläge am selben Hindernis

Nach drei gescheiterten Läufen desselben Schritts am selben Hindernis (Test, Fehler oder Abhängigkeit) den Schritt stoppen: kein vierter Versuch, auch nicht als umbenannter Befehl oder weitere blinde Variante. Vollständigen relevanten Fehler, Befehl, Exitstatus und geprüfte Revision im Bericht erhalten. Belege von Hypothesen trennen und deren Beleggrad nennen; den nächsten Messschritt angeben, der sie unterscheidet. Den betroffenen Auftrag als blockiert melden. Der Chef entscheidet nächste Aktion oder Modellwechsel innerhalb der bestehenden Autorisierung. Eine geänderte Ursache braucht neue Belege; eine Parameteränderung setzt den Zähler nicht zurück. Reguläres Warten auf eine belegte Sperre ist kein Fehlversuch. Pflichtprüfungen bleiben offen; die Versuchgrenze macht kein ungeprüftes Ergebnis fertig.

<!-- rule:WV-18 -->
## Tempo: vor der Optimierung messen

Gesamtdauer von Anforderung bis abgenommener Änderung erfassen, soweit verfügbar Sperrwartezeit, Bau, Tests und Nacharbeit getrennt. Gemessene Zeitstempel/Dauern verwenden; Quelle, Einheiten, Stichprobenzahl, Cache-Zustand und Fehlversuche erhalten. Fehlende Messwerte bleiben unbekannt. Planungsschätzungen als Schätzungen kennzeichnen, nie in gemessene Einsparungen umdeuten.

Den größten belegten Engpass nach erwartetem Gewinn, Aufwand und Risiko wählen. Gültige Belege und vorhandene Projekt-Runner wiederverwenden; kleinste vollständige Änderung ohne automatische Werkzeugergänzung. Dieselbe Aufgabe und Abnahme vorher/nachher vergleichen; bei Baumessungen kalt, warm, unverändert und repräsentative kleine Änderung unterscheiden. Relevante gezielte Prüfungen und alle Pflichtgates für Integration/Review ausführen. Spätere relevante Änderungen entwerten betroffene Belege. Sind sie grün und keine relevanten Befunde offen, zusätzliche Prüfungen beenden und nächsten gemessenen Engpass nennen. Die Regel erlaubt keine Bauten, Überwachung, Abhängigkeiten oder Veröffentlichung über den Auftrag hinaus.

<!-- rule:WV-19 -->
## Ketten fortführen: lauter Stopp und unabhängiger Start

Bei autorisierter Kettenarbeit vor dem Start jeden Folgeauftrag und seine lokalen Abhängigkeiten speichern (zum Beispiel in einem `ketten-nach`-Manifest). Einen vom koordinierenden Workflow-Agenten unabhängig lebenden, vom Host unterstützten Kettenstarter verwenden; diese Lebensdauer im Trockenlauf/Probeauftrag prüfen. Ein toter Koordinator darf bereite Nachfolger nicht still liegen lassen. Unabhängige Ketten behalten ihre eigenen Gates; die betroffene Kette hält nicht die ganze Welle auf.

- **Lauter Stopp.** Eine nachweislich tote oder angehaltene Kette schreibt `⛔ Kette tot` mit Uhrzeit, Run-ID, Kette/Auftrag, Versuch, Ursache und nächster Aktion ins Wellenlog. Unbekannter Prozesszustand wird als unbekannt gemeldet, nie als tot behandelt.
- **Nachfolger prüfen.** Am natürlichen Statuskontrollpunkt einen abgenommenen Vorgänger ohne gestarteten Nachfolger seit mehr als 15 Minuten markieren. Aktuellen Bericht/Exit, Prozesszustand, lokale Abhängigkeiten, nötige Freigabe und Kapazität prüfen. Die Schwelle löst eine Untersuchung aus; sie beendet keinen Agenten und erlaubt keinen Neustart. Reguläres Lock-Warten ist keine tote Kette. Diese Ausnahme betrifft den Kettenfortgang, keine routinemäßigen Arbeiterfragen vor 25 Minuten (WV-03).
- **Pfade im Trockenlauf.** Jeden angegebenen Arbeitsordner/Worktree und jede nötige Quelle auf tatsächliche Existenz, erwartete Basis/Branch und Zugriff prüfen. Ein fehlender Pfad lässt die Vorprüfung scheitern; keinen Ersatz-Worktree still anlegen oder ähnlich benannten Ordner nutzen.
- **Vollständiger Brief.** Absolute Arbeits-/Lese-/Schreib-/Berichtspfade einschließlich fremder Repositories, nötige Werkzeuge und freigegebenen Zugangsweg, Hostrechte, Modell/Effort, Verbote und Abnahmegates mitgeben. Zugangsbedarf beschreiben, keine Anmeldedaten kopieren. Fehlenden Zugriff ausdrücklich offenhalten.

Status und Abschlussbelege an Run + Auftrag + Versuch binden; alte Blockiert-/Fertigmarker entscheiden keinen neuen Versuch. Diese Regel erzeugt beim Laden keinen Scheduler, Monitor, Agenten oder Skripttausch. Bestehende autorisierte Kontrollpunkte nutzen; Aktivierung und Laufzeitabnahme bleiben beim Chef.

## Gestaffelter Betrieb: 5–6 Agenten, Bau-Schlange, Kleine-Spur (Nutzer, 21.10.2026)

> „Ja mit fünf bis sechs Agenten gleichzeitig arbeiten, aber … dass die nicht alle gleichzeitig bauen oder alle gleichzeitig anfangen, sondern eben so hintereinander und eben zwischendrin die kleineren Agenten, die andere Sachen machen“ (Nutzer, 21.10.2026)

- **Grenze:** höchstens 5–6 Agenten gleichzeitig, davon höchstens 4 Bau-Agenten.
- **Gestaffelt starten:** etwa alle 10 Minuten ein Start, nie alle auf einmal.
- **Bau-Sperre als Schlange:** Bauten laufen nacheinander durch eine Sperre; der Nächste wartet, statt abzubrechen.
- **Kleine-Spur:** daneben Agenten ohne Bau (Konzepte, Web, Recherche) für die Lücken.
- **Im Vordergrund warten:** Ein Bau-Agent wartet im Vordergrund auf die Sperre und beendet seinen Zug nie im Wartezustand.
- **Hänger-Diagnose:** Hilfsprozess bei 0 % CPU und Hauptthread schläft im Run-Loop (per `sample` prüfen) → Hilfsprozess beenden, dann weiter.
- **Folgeaufträge stapeln:** Ein Folgeauftrag läuft im selben, schon gebauten Ordner auf dem Zweig seines Vorgängers.
