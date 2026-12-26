# Sichtprüfung: Bilder und Film

Der Agent testet und liefert markierte Bilder und daraus einen Film. Der Mensch schaut, hält an und sagt nur, was ihm auffällt.

<!-- rule:VR-01 -->
## Selbst testen, bevor du fragst

Führe jeden Test aus, den du selbst ausführen kannst, und sieh dir jedes Ergebnisbild an, bevor du es zeigst. Dem Menschen bleibt nur, was seine Hardware, sein Konto oder sein Erleben braucht (Gruppe A in HF-11). Ein gefundener Fehler geht in die Reparatur oder steht klar als offen benannt im Film; nie den Menschen selbst darauf stoßen lassen.

<!-- rule:VR-02 -->
## Bild oder Film

- **Bild:** ein Zustand, den man mit einem Blick beurteilt. Ein bis drei Tests brauchen keinen Film.
- **Film aus Bildern:** ab etwa vier Tests, damit einmal Ansehen eine Schrittliste ersetzt.
- **Bildschirmaufnahme:** Bewegung, Zeitverhalten, Fokus, Ton oder eine Schrittfolge. Ein Standbild belegt nichts davon, ein Film aus Standbildern auch nicht.

<!-- rule:VR-03 -->
## Ein Bild je Test

- Jeder Test hat eine Nummer, ein Bild und einen kurzen Satz, worauf zu achten ist. Nummer und Wortlaut stimmen mit der Testliste des Handoffs überein.
- Rahmen und Pfeil zeigen genau auf die fragliche Stelle, höchstens zwei Stellen je Bild.
- Alle Bilder liegen in **einem** Ordner, mit sprechenden Dateinamen in der Reihenfolge des Ansehens: `03-export-knopf-vollstaendig.png`, nicht `shot7.png`. Film und Zeitliste liegen dort oder direkt daneben.
- Zeige den Stand, der getestet wurde, möglichst aus einer Testinstanz mit erfundenen Daten.

<!-- rule:VR-04 -->
## Privates vor dem Zeigen prüfen

Sieh jedes Original in voller Größe an: Namen, Adressen, Nachrichten, Kundendaten, Schlüssel, Pfade, andere Fenster, Mitteilungen. Nimm das Bild ohne sie neu auf. `crop` schneidet die Umgebung weg, das Original bleibt aber im Ordner. Markieren verdeckt nichts. Ohne ausdrückliche Erlaubnis wird nichts hochgeladen oder veröffentlicht.

<!-- rule:VR-05 -->
## Bilder und Film erzeugen

`scripts/review-video.sh LISTE.json FILM.mp4` schreibt die markierten Bilder, den Film und `FILM.json` mit Start und Ende jedes Tests in Sekunden. `scripts/mark-image.swift LISTE.json` schreibt nur die Bilder; `--help` nennt alle Felder.

```json
{
  "language": "de",
  "source": "originale",
  "output": "markiert",
  "title": "Zwei Tests zum Ansehen",
  "subtitle": "Anhalten und sagen, was auffällt",
  "color": "#FF1493",
  "images": [
    {"number": 1, "file": "speichern.png", "text": "Der Speichern-Knopf ist vollständig",
     "boxes": [[425, 205, 180, 54]], "output": "01-speichern-knopf-vollstaendig.png"}
  ]
}
```

- `boxes` sind `[x, y, Breite, Höhe]` in Pixeln des Originals, Ursprung oben links. Pfade gelten relativ zur Liste.
- `prefix` ersetzt „Hier schauen:“, `font`, `textColor` und `background` ändern das Aussehen.
- Große Fenster mit kleinem Ziel bekommen im Bild eine Lupe und im Film eine Fahrt zum Ziel; `zoom` setzt das je Bild außer Kraft.
- Danach jedes markierte Bild und mindestens ein Filmbild je Test ansehen: Sitzt der Rahmen richtig, ist der Text lesbar?

**Plattform:** geprüft unter macOS mit den Xcode-Kommandozeilenwerkzeugen und einem `ffmpeg` mit `libx264`. Beide Skripte brauchen macOS, weil sie mit AppKit zeichnen; unter Linux gibt es kein Markieren, keine Fahrt und keine Zeitliste. Dort die Bilder mit einem anderen Werkzeug markieren und zusammenfügen, je fünf Sekunden (Befehl nur unter macOS ausprobiert):

```sh
ffmpeg -framerate 1/5 -pattern_type glob -i 'markiert/*.png' -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,format=yuv420p" -r 30 ansehen.mp4
```

<!-- rule:VR-06 -->
## Antwort nur bei Abweichungen

Film, Bilderordner und Länge stehen oben in der Testliste, mit einem gemeinsamen Antwortfeld „nur Abweichungen“. Eine Nummer, eine Zeit im Film oder ein Satz genügt; `FILM.json` übersetzt eine Zeit in den Test. Schweigen ist keine Abnahme: Ohne Antwort gilt der Test als gezeigt, nicht als bestätigt.

<!-- rule:VR-07 -->
## Sagen, was wirklich geprüft wurde

Nenne zu jedem Test den Beleg: im laufenden Programm **bedient**, aus einer Ansicht oder einem Test **gerendert** oder als Veranschaulichung **gezeichnet**. Gerendert ist nicht bedient, und ein Film belegt nur, dass es diese Bilder gibt. Nichts als geprüft ausgeben, was nur gerendert ist; Ungeprüftes steht als offen da.

Siehe [Handoff-Format](handoff-format.de.md) (HF-11, HF-12) und [Beleggrenzen](evidence-scope.de.md).
