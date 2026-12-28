# Zwischenrufe-Hooks für Claude Code (optional)

<!-- rule:HK-01 -->
## Was sie tun

- **`UserPromptSubmit`** legt Uhrzeit und ungelesene Zwischenrufe in den Kontext. Das Ereignis feuert auch, wenn ein Hintergrund-Agent meldet oder ein Wecker läuft, also bei jedem Aufwachen. Speichern allein weckt nichts.
- **`Stop`** erinnert höchstens einmal je Dateistand, wenn Gelesenes unbeantwortet ist oder die Eingangsmarke fehlt. Mit `stop_hook_active` endet er still, eine Schleife ist ausgeschlossen.

<!-- rule:HK-02 -->
## Einschalten

Nur der Nutzer schaltet sie ein; das Laden des Skills tut es nie.

1. Die beiden Einträge aus [`settings-hooks.json`](settings-hooks.json) in `~/.claude/settings.json` (alle Projekte) oder `.claude/settings.json` (ein Projekt) einfügen. Vorhandene Einträge unter `UserPromptSubmit` und `Stop` behalten, die Listen ergänzen. Liegt der Skill woanders, den Pfad anpassen.
2. `/hooks` zeigt, ob beide geladen sind.
3. Arbeiter-Sitzungen im selben Ordner mit `WARM_HANDOFF_HOOKS=aus` starten, sonst bekommen auch sie die Zwischenrufe vorgelegt.

Eingang ist `ZWISCHENRUFE_DATEI`, sonst die zuletzt geänderte `_zwischenrufe-*.rtf` oder `_zwischenrufe-*.md` (bei Gleichstand RTF) im Projektstamm. Zum Ausschalten die Einträge entfernen.

Hook-Format geprüft am 24.12.2026: [Claude-Code-Hooks](https://code.claude.com/docs/en/hooks).
