# Changelog

## v1.1.0 (unreleased / unveröffentlicht)

- RTF inboxes keep unanswered questions at the top with `antworten --offen`. `kuerzen` verifies older exchanges in the archive and runs automatically above 12,000 characters.
- In der Zwischenrufe-RTF hält `antworten --offen` unbeantwortete Fragen oben. `kuerzen` prüft ältere Paare im Archiv und läuft über 12.000 Zeichen automatisch.
- Manual and automatic shortening now keep the three newest pairs and all replies up to three hours old. Tests can set `WARM_HANDOFF_ARCHIVE_MINUTES` (default 180, 0 skips the wait).
- Manuelles und automatisches Kürzen bewahrt jetzt die drei jüngsten Paare und alle bis zu drei Stunden alten Antworten. Tests können `WARM_HANDOFF_ARCHIVE_MINUTES` setzen (Vorgabe 180, 0 überspringt die Wartezeit).
