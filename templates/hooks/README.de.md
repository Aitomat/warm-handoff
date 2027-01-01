# Zwischenrufe-Hooks für Claude Code (optional)

<!-- rule:HK-01 -->
## Was sie tun

- `UserPromptSubmit` zeigt die Uhrzeit aus `date` und ungelesene Eingaben als Vorschau. Bei jedem regulären Aufwachen HF-07 befolgen, auch ohne Prompt-Ereignis. Speichern weckt niemanden.
- `Stop` blockiert nie. Höchstens eine `systemMessage` je Sitzung und Dateistand für Gelesenes oder eine fehlende Marke. Bei `stop_hook_active` und ungelesenen Änderungen bleibt er still.

<!-- rule:HK-02 -->
## Einschalten

Nur der Nutzer schaltet sie ein; das Laden des Skills tut es nie.

1. Die beiden Einträge aus [`settings-hooks.json`](settings-hooks.json) in `~/.claude/settings.json` (alle Projekte) oder `.claude/settings.json` (ein Projekt) einfügen. Vorhandene Einträge unter `UserPromptSubmit` und `Stop` behalten, die Listen ergänzen. Liegt der Skill woanders, den Pfad anpassen.
2. `/hooks` zeigt, ob beide geladen sind.
3. Arbeiter-Sitzungen im selben Ordner mit `WARM_HANDOFF_HOOKS=aus` starten, sonst bekommen auch sie die Zwischenrufe vorgelegt.

Setze `ZWISCHENRUFE_DATEI` auf die aktive RTF. Ohne Vorgabe sucht der Hook im Projektstamm nach `_zwischenrufe-*.rtf` und `_zwischenrufe-*.md`. Er ignoriert Symlinks und berücksichtigt Dateien, die höchstens 48 Stunden vor dem jüngsten Treffer gespeichert wurden. Bei einem Treffer zeigt er ungelesene Eingaben. Bei mehreren nennt er nur die Pfade, den jüngsten zuerst, und lässt die Stop-Erinnerung aus. Ein ungültiger vorgegebener Pfad deaktiviert die Suche. Zum Ausschalten die Einträge entfernen.

Hook-Format geprüft am 24.12.2026: [Claude-Code-Hooks](https://code.claude.com/docs/en/hooks).
