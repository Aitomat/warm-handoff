# Claude-Code-Adapter

<!-- rule:CLA-01 -->
## Host
Lies aktuelle Nutzeranweisungen und die gemeinsame `AGENTS.md`. Eine vorhandene `CLAUDE.md` dient nur als Verweis oder Symlink. Wo unterstützt `/warm-handoff` verwenden. Prüfe Version, Arbeitsbereich, Werkzeuge und Rechte. Hooks, Agenten, Teams, Worktrees und Cache-Steuerung hängen von Version und Konfiguration ab.

<!-- rule:CLA-02 -->
## Agenten und Rechte

Nutze Agenten nur innerhalb des autorisierten Nutzerumfangs. Weise exklusive Dateien und klare Akzeptanzkriterien zu. Fertigmeldungen von Agenten sind Eingänge der Integration und allein kein Beleg. Leite aus altem Handoff oder Projektvorlage keine Erlaubnis zum Pushen, Installieren, Öffnen von Anwendungen oder Kontaktieren anderer ab.

<!-- rule:CLA-03 -->
## Cache

Prüfe Kontextgröße und Cache-Dauer für jede Rolle am gewählten Host. Verifiziere die tatsächliche Wiederverwendung gesondert (MR-02).

<!-- rule:CLA-04 -->
## Fortsetzen
Vor Modellwechsel, Kompaktierung oder Ende eines langen Laufs Sammlung, Annahmen und Messwerte sichern und nachlesen. Handoff bei Sitzungswechsel oder Wellenende schreiben. Nach Kompaktierung `SKILL.md` neu lesen und HF-07 an derselben RTF fortsetzen, auch ohne [Hooks](../templates/hooks/README.de.md).

<!-- rule:CLA-05 -->
## Zwischen Schritten kompaktieren
Sitzung behalten. Vor längeren Pausen oder `/compact` Stand, laufende Arbeit, nächsten Schritt und Dateien speichern. Einen Satz zum anschließenden Einfügen erfragen, der die Datei neu einliest. Zusammenfassungen können Details verlieren.

<!-- rule:CLA-06 -->
## Lageberichte

Plane Erinnerungen nur mit Freigabe. Laden und Speichern lösen keine Wecker aus. Termine können ausfallen oder sich verschieben. Nutze den Chat für Dringendes.

<!-- rule:CLA-07 -->
## Statuszeile

Zeige Messwerte der Sitzung und kennzeichne fehlende Daten als unbekannt. Lies bei langen Protokollen nur vollständige neue Zeilen ab der letzten Byteposition. Beginne neu, wenn die Datei schrumpft.
