# Beleggrenzen

<!-- rule:EV-01 -->
## Belegklassen

- **Quellenfakt:** genauer Nutzertext, Repository-Inhalt oder offizielle Dokumentation.
- **Beobachteter Stand:** aktuelles Kommando-, Werkzeug-, UI- oder Testergebnis mit Datum und Umgebung.
- **Schluss:** aus Quellenfakten oder Beobachtungen abgeleitete Aussage.
- **Unbekannt:** ein Wert, den die vorhandenen Belege nicht bestimmen.

Kennzeichne Schlüsse ausdrücklich. Nutze für veränderliche Plattformaussagen bevorzugt Primärdokumentation.

<!-- rule:EV-02 -->
## Zeit- und Produktgrenzen

Nenne bei Aussagen zu Modellen, Caching und Produktfunktionen ein Prüfdatum. Benenne die Oberfläche: API, Desktop-Client, CLI, Abonnement oder aktuelle Host-Sitzung. Ein Fakt aus einer Oberfläche gilt nicht automatisch für eine andere.

Stemple auf Wunsch nur die erste Antwort je Anfrage oder Bündel. Rufe `date` beim Schreiben auf, auch nach einem langen Arbeitsschritt.

<!-- rule:EV-03 -->
## Abschlussbelege

Passe Prüfung und Aussage aneinander an. Ein Renderertest belegt erzeugte RTF-Struktur; ein AppKit-Fortsetzungstest belegt Stil nach Speichern/Neuladen; ein manueller Test in der Zielanwendung belegt Einfügeverhalten. Eine vorhandene Datei beweist keinen Inhalt, und ein Arbeiterbericht ersetzt keine Integrationsprüfung.

Zähle an der Quelle (alle Seiten, auch wenn die Vorschau vier zeigt). Nenne Artefakt oder Befehl, geprüften Stand und endgültigen Exit-Code dieses Laufs. Bis dahin läuft die Prüfung oder ihr Stand ist unbekannt. Benenne fehlende Prüfungen.
