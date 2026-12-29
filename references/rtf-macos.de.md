# RTF unter macOS

<!-- rule:RT-01 -->
## Sichere Erzeugung

RTF ist ein optionaler editierbarer Zwilling eines vom Agenten geschriebenen Markdown-Handoffs. Er benötigt macOS, Python 3, Bash und `textutil`.

Erzeuge angeforderte Handoff-RTFs ausschließlich über `scripts/handoff-rtf.sh`, aus dem Repository oder installierten Skillverzeichnis mit absoluten Quell-/Zielpfaden. Baue RTF nicht von Hand nach und rufe `render_rtf.py` nicht direkt auf; `textutil` dient nur dem Lesen und Prüfen.

Dateiname: `<projekt>/handoff-archiv/_handoff-<PROJEKT>-<datum>-<kennung>.md` und `.rtf`, Ordner mit `mkdir -p` anlegen (HF-04). Projektname GROSS.

```sh
scripts/handoff-rtf.sh /projekt/docs/handoff.md /projekt/handoff.rtf --project-root /projekt
```

Der Ausgabepfad muss neu sein. Der Renderer verweigert bestehende Dateien und Symlinks, schreibt über eine temporäre Datei, prüft Klartext und Hyperlinkfelder und veröffentlicht exklusiv. Relative Links werden gegen `--project-root`, sonst die nächste `.git`-Markierung, sonst das Markdown-Verzeichnis aufgelöst. Ausdrückliche fehlende Markdownlinks und lokale Pfade schlagen fehl, statt tote Links zu werden.

<!-- rule:RT-02 -->
## Wörtliche Eingänge und Links

Umschließe erhaltenen Nutzertext mit `<!-- user-original:start -->` und `<!-- user-original:end -->`. Sein sichtbarer Text bleibt wörtlich. Markdownlinks, unterstützte Dokumentmarker, URLs, Pfade in Inline-Code und echte absolute Pfade bleiben Linkkandidaten. Schrägstrich-Komposita wie `Root-/Arbeiterverbrauch` oder `Token-/Kosten-Telemetrie` sind Fließtext und dürfen nicht als Wurzelpfade gelesen werden.

Agententext setzt `**fett**` als Fettdruck; Markdown-Tabellen werden als beschriftete Zeilen mit umbrechenden Zellen ausgegeben. Nutzeroriginale, Antwortfelder und Code bleiben wörtlich.

<!-- rule:RT-03 -->
## Goldene Antwortfortsetzung

Zeilen, die mit `>>>` beginnen, und alle folgenden nichtleeren Fortsetzungszeilen sind goldene 18-Punkt-Antwortabsätze. Eine Leerzeile erhält ebenfalls Gold und beendet die Antwort; eine Überschrift, Codeblockgrenze oder `<!-- answer:end -->` beendet sie vor dem nächsten Absatz. Trenne Agententext immer durch eine dieser Grenzen. Für Nutzertext über Leerzeilen hinweg oder mit wörtlichem Markdown nutze einen `user-original`-Block: Jede Zeile darin ist golden. Eingabe in einem goldenen Absatz, Return, Speichern und erneutes Öffnen müssen den fortgesetzten Nutzertext golden und in 18 pt erhalten. Ein späterer Agentenabsatz darf keinen Antworthintergrund haben.

Der automatisierte AppKit-Test deckt diesen Ablauf beim Speichern und Neuladen ab. Eine manuelle TextEdit-Prüfung bleibt getrennt, weil Start oder Fokus des Editors den Desktop des Nutzers stören können.

Der **Dokumentstandard** trägt dasselbe 18 pt Gold, damit eingefügter Klartext
und getippter Text es erben und nicht auf den RTF-Urstandard 12 pt ohne
Hintergrund zurückfallen. Der Kopf setzt dafür einen `Normal`-Stylesheet-Eintrag
und denselben Zeichenzustand vor dem ersten Absatz; Agentenabsätze, Überschriften
und Codeblöcke setzen mit `\pard\plain\f0\cf2` zurück. Nutze den vollständigen
GOLD-Zustand unten für Cocoa-Zeichenschattierung; `\highlight` allein reicht nicht, und `\cb0` wird
als Schwarz gelesen statt als „kein Hintergrund"; `\plain` ist deshalb der
einzige saubere Reset. Beleg über `textutil -convert html -stdout DATEI.rtf`: die
Antwortklasse trägt 18 px Schrift und den goldenen Hintergrund, Agententext
keinen.

<!-- rule:RT-03b -->
## Schwarz auf Gold, 18 pt, für Text hinter `>>>` (Beleg W58-E1, 13.09.2026)

Tippen oder Einfügen (Cmd-V) am Ende eines goldenen Antwortabsatzes muss
schwarze Schrift auf Gold in 18 pt bleiben. Cocoa färbt nur auf Zeichenebene,
der Renderer nutzt daher alles Folgende. Dies sind Prüfkriterien für den
mitgelieferten Renderer, keine Erlaubnis für einen anderen Erzeugungsweg:

- Farbtabelle `;gold;schwarz;` — Gold ist Eintrag 1 (`\red255\green231\blue153`),
  Schwarz ist Eintrag 2;
- `GOLD = \cb1\cbpat1\chshdng0\chcbpat1\highlight1\cf2` — `\chshdng0\chcbpat1`
  ist das Einzige, was Cocoa auf Zeichenebene färbt, und `\cf2` erzwingt
  schwarze Schrift, damit Nutzertext nie Gold auf Gold wird;
- `RESET = \plain\f0\cf2` — `\cb0` wird als Schwarz gelesen statt als „kein
  Hintergrund"; `\plain` ist deshalb der einzige saubere Reset;
- Antwortabsätze werden als `RESET + \fs36 + GOLD` geschrieben; `\fs36` = 18 pt.

Beleg W58-E1: Testdatei per osascript in TextEdit geöffnet, Cursor ans
Dokumentende, `keystroke "Test 123"`, gespeichert — das RTF am Einfügepunkt
lautet `\fs36 \cf0 \cb2 >>> … Test 123`, dabei `\cb2` das Gold
`\red255\green231\blue153` und `\cf0` auto/schwarz; `textutil -convert txt`
liefert den Text vollständig.

<!-- rule:RT-04 -->
## Drei Belegbereiche

- Renderer-Roundtrip: erzeugter Text und Hyperlinkfelder.
- TextEdit-/AppKit-Fortsetzung: Eingabe und Absatzstil nach Speichern/Neuladen.
- Einfügen in Anwendung: Verhalten in der Zielanwendung.

Leite keinen Bereich aus Belegen eines anderen ab. Dateien öffnen, Tabs zusammenführen oder TextEdit-Fenster steuern ist nur mit autorisierter UI-Steuerung erlaubt. Überschreibe nie das beantwortete Handoff-RTF des Nutzers.

<!-- rule:RT-05 -->
## Pfadzeile ganz oben in jedem Dokument

Jedes Dokument, das entsteht oder überarbeitet wird — Plan, Bericht, Konzept,
Roadmap, Handoff, Zwischenrufe-Datei —, beginnt mit **seinem eigenen absoluten
Pfad** als allererster Zeile, davor nichts, auch keine Überschrift. Darunter das
Stand-Datum, dann erst die Überschrift:

```markdown
/absoluter/pfad/zum/dokument.md
Stand: TT.MM.JJJJ, HH:MM

# Überschrift des Dokuments
```

Der Sinn: Der Nutzer kann die oberste Zeile kopieren und hat den Pfad gleich
mit, statt ihn zu suchen; wird ein Dokument verschoben, zieht die Zeile mit. Aus
demselben Grund stehen Pfade in Antworten immer vollständig ab der Wurzel.

<!-- rule:RT-06 -->
## Geöffnete Dokumente nach dem Ändern schließen und neu öffnen

Handoffs offen lassen und nur den gespeicherten Stand lesen. Für Zwischenrufe übernimmt ausschließlich `antworten` das Sichern, Schließen und erneute Öffnen (RT-07). Andere Dokumente bleiben unberührt.

### In der Tabinsel öffnen statt auf dem aktuellen Schreibtisch (Nutzerregel, 14.10.2026)

Wer seine Handoffs und Zwischenrufe als Tab-Sammlung auf einem eigenen
Schreibtisch hält, will nicht, dass ein neu geöffnetes Dokument als einzelnes
Fenster auf dem Arbeits-Schreibtisch auftaucht. Das regelt macOS, nicht der Agent:

1. **Einmal vom Nutzer:** Dock → Rechtsklick auf TextEdit → Optionen →
   „Zuordnen zu: Dieser Schreibtisch“ — auf dem Schreibtisch mit der Tabinsel.
2. Systemeinstellungen → Schreibtisch & Dock → „Tabs beim Öffnen von Dokumenten
   bevorzugen: Immer“ (`defaults read -g AppleWindowTabbingMode` → `always`).
3. **Agent öffnet immer im Hintergrund:** `open -g -a TextEdit "<voller pfad>"` —
   `-g` aktiviert TextEdit nicht, der Nutzer bleibt auf seinem Schreibtisch, das
   Dokument landet als neuer Tab in der Tabinsel.

Nie `open` ohne `-g` und nie `activate` an TextEdit senden — beides holt das
Fenster nach vorn oder wechselt den Schreibtisch.

### Fenster nach einem Neustart behalten (Nutzerregel, 01.12.2026)

Nach einem Neustart stellt TextEdit die offenen Handoffs und Zwischenrufe-Dateien
nur wieder her, wenn macOS die Fenster behalten soll. **Einmal vom Nutzer:**
Systemeinstellungen → Schreibtisch & Dock → Abschnitt „Fenster“ → **„Fenster beim
Beenden einer App schließen“ ausschalten**. Sonst ist nach dem Neustart alles zu,
und die Tabinsel muss von Hand neu aufgebaut werden. „Fragen, ob Änderungen beim
Schließen von Dokumenten beibehalten werden sollen“ steht im selben Abschnitt
ebenfalls auf aus.

<!-- rule:RT-07 -->
## Eine beschreibbare Zwischenrufe-RTF

Für HF-07 verwaltet `scripts/zwischenrufe.sh` dieselbe RTF mit Modus `0644` über die ganze Welle. Nur diese Datei zum Lesen und Schreiben öffnen. Die Markdown-Quelle, Linkziele, Lesestand und die letzte Sicherung `vorher.rtf` liegen intern unter `WARM_HANDOFF_STATE` (sonst `$XDG_STATE_HOME/warm-handoff` oder `~/.local/state/warm-handoff`).

Bei RTF und Markdown warnen `lesen` und `zeigen` vor ungesichertem Text in TextEdit und lassen das Dokument unberührt. Bevor `antworten` genau dieses Dokument ausdrücklich sichert und schließt, erfasst es den Editortext. Weichen die gespeicherten Zeilen ab, stoppt das Skript mit Exit 3, öffnet das Dokument erneut und nennt die separate Sicherung `editortext-*.txt` im Zustandsordner. Diese Kopie vor dem Fortsetzen abgleichen.

Auch bei neuen Eingaben oder unklarem Editor stoppt die Antwort mit Exit 3. Das Skript vergleicht den gespeicherten Text samt Linkzielen mit `lesen`, prüft die erzeugte RTF, sichert die bisherigen Bytes, vergleicht direkt vor dem atomaren Austausch erneut und öffnet mit `open -g -a TextEdit` auch eine zuvor geschlossene RTF.

Das Eingabefeld enthält zwei Leerzeilen. Eingaben, `❗ ` am Zeilenanfang und `>>>Userantwort:` bleiben schwarz auf Gold in 18 pt. Jeder Austausch zeigt vor der Antwort den Wortlaut in normaler Schrift. In „Offen von dir“ (HF-07) unterstützen Zwischenüberschriften, Punkte und Folgezeilen Fettschrift und Links wie die Antworten. Pro Punkt folgt nach allen Folgezeilen genau ein `>>>Userantwort:`-Feld. Überschriften haben keines. Erkannte Webadressen und vorhandene lokale Pfade, auch in `⟦…⟧`, bleiben anklickbar. Fremde Schrift und Tabellenlayout dürfen sich ändern. Bei Bildern, `.rtfd` oder unlesbaren Feldern anhalten und melden. Original behalten und Anhänge vor dem Fortsetzen als Pfad oder Text sichern.
