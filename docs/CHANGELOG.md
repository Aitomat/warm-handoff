# Changelog

## v1.1.0 (unreleased / unveröffentlicht)

- “Offen von dir” now groups multiline tasks, tests and decisions. Missing items block updates until answered or explicitly removed with `--erledigt`. Handoffs can wait until a session change or wave end.
- „Offen von dir“ bündelt mehrzeilige Aufgaben, Tests und Entscheidungen. Fehlende Punkte blockieren Änderungen, bis sie beantwortet oder mit `--erledigt` entfernt wurden. Handoffs können bis zum Sitzungswechsel oder Wellenende warten.
- Handoff and interjections file names carry the project name in CAPITALS, so parallel projects are easy to tell apart.
- Handoff- und Zwischenrufe-Dateien tragen den Projektnamen in GROSSBUCHSTABEN, damit parallele Projekte leicht zu unterscheiden sind.
- `antworten --offen` keeps open questions at the top. After each RTF reply, `kompakt` keeps the newest three replies with their user text and archives everything below, including damaged separators and unpaired text. The optional grace period `WARM_HANDOFF_ARCHIVE_MINUTES` now defaults to 0.
- `antworten --offen` hält offene Fragen oben. Nach jeder RTF-Antwort behält `kompakt` die jüngsten drei Antworten samt Nutzertext und archiviert alles darunter, auch beschädigte Trennlinien und ungepaarten Text. Die optionale Schonfrist `WARM_HANDOFF_ARCHIVE_MINUTES` steht jetzt auf 0.
