# Modellrouting

<!-- rule:MR-01 -->
## Nach Aufgabe und Beleg routen

Wähle ein Modell nach benötigter Denktiefe, Latenz, Werkzeugnutzung und belegter Verfügbarkeit. Nutze für begrenzte Umformungen ein schnelleres Modell und für mehrdeutige Integration oder Review ein stärkeres Modell nur, wenn der Host es anbietet. Schreibe keine persönliche Modellaufstellung als allgemeine Regel fest.

<!-- rule:MR-02 -->
## Drei Bereiche trennen

1. **API-Spezifikation:** veröffentlichtes Modell-Kontextfenster, Funktionen und unterstützte Werkzeuge.
2. **Client- oder Hostgrenze:** Modelle, Reasoning-Einstellungen, Kontext, Caching und Werkzeuge des aktuellen Produkts.
3. **Sitzungsmessung:** Anfragen, Token, Cacheverhalten oder Laufzeit dieses Laufs.

Übertrage keinen Bereich ohne direkten Beleg auf einen anderen. Unbekannte wirksame Grenzen bleiben unbekannt.

<!-- rule:MR-04 -->
## Vergabe
Ausschlüsse aus Projekt oder Gedächtnis gelten auch für Vorgaben und Ersatzmodelle. Nur der Nutzer kann je Aufgabe eine Ausnahme machen. Beachte die Projektvorgaben in AG-03. Verfügbarkeit prüfen und Wahl im Plan belegen. Effort im Brief ist eine Bitte. Hostwert prüfen oder mit unterstütztem `--effort` starten. Themenwächter verantworten Beleg, Bau, Tests und Bericht. Gemeinsame Prüfung per Merge-Suite, standardmäßig ohne weitere Wächter.

<!-- rule:MR-05 -->
## Verfügbarkeit prüfen

Prüfe vor jedem Start die tatsächliche Verfügbarkeit. Bei Stillstand zuerst Protokoll und Ausgaben prüfen. Starte erst dann einen Ersatz, wenn die Schreibrechte eindeutig zugeordnet sind und der vorige Lauf beendet ist.

<!-- rule:MR-03 -->
## An der Quelle prüfen
Veränderliche Plattformzahlen für gewähltes Produkt und Modell mit Prüfdatum an der Primärdokumentation prüfen (EV-02). Die tatsächliche Sitzung getrennt messen.
