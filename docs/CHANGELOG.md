# Changelog

## v1.1.0 (unreleased / unveröffentlicht)

- Handoff and interjections file names carry the project name in CAPITALS, so parallel projects are easy to tell apart.
- Handoff- und Zwischenrufe-Dateien tragen den Projektnamen in GROSSBUCHSTABEN, damit parallele Projekte leicht zu unterscheiden sind.
- `antworten --offen` keeps open questions at the top. After each RTF reply, `kompakt` keeps the newest three replies with their user text and archives everything below, including damaged separators and unpaired text. The optional grace period `WARM_HANDOFF_ARCHIVE_MINUTES` now defaults to 0.
- `antworten --offen` hält offene Fragen oben. Nach jeder RTF-Antwort behält `kompakt` die jüngsten drei Antworten samt Nutzertext und archiviert alles darunter, auch beschädigte Trennlinien und ungepaarten Text. Die optionale Schonfrist `WARM_HANDOFF_ARCHIVE_MINUTES` steht jetzt auf 0.
