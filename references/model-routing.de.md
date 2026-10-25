# Modellrouting

<!-- rule:MR-01 -->
## Nach Aufgabe und Beleg routen

Wähle ein Modell nach benötigter Denktiefe, Latenz, Werkzeugnutzung und belegter Verfügbarkeit. Nutze für begrenzte Umformungen ein günstigeres oder schnelleres Modell und für mehrdeutige Integration oder Review ein stärkeres Modell nur, wenn der Host es anbietet. Schreibe keine persönliche Modellaufstellung als allgemeine Regel fest.

<!-- rule:MR-02 -->
## Drei Bereiche trennen

1. **API-Spezifikation:** veröffentlichtes Modell-Kontextfenster, Funktionen und API-Preise.
2. **Client- oder Hostgrenze:** Modelle, Reasoning-Einstellungen, Kontext, Kontingente, Caching und Werkzeuge des aktuellen Produkts.
3. **Sitzungsmessung:** Anfragen, Token, Cacheverhalten, Laufzeit oder Kosten dieses Laufs.

Übertrage keinen Bereich ohne direkten Beleg auf einen anderen. Unbekannte wirksame Grenzen bleiben unbekannt.

<!-- rule:MR-04 -->
## Ausschlüsse des Nutzers und echter Effort

Schließt der Nutzer ein Modell aus, wird es für keine Aufgabe eingesetzt, auch nicht als Unteragent-Vorgabe oder als Ausweichweg. Ausnahme ist nur, wenn er es für eine bestimmte Aufgabe ausdrücklich wieder nennt. Die Ausschlussliste gehört ins Gedächtnis oder in die Projektanweisungen, nicht in diesen Skill. Eine Effort-Stufe gilt nur dann als vergeben, wenn der Host sie wirklich setzt. Übernimmt ein Unteragenten-Werkzeug die Stufe der Hauptsitzung, steht „low/medium/high“ im Auftrag nur als Bitte. Das wird so gemeldet, und für echte Stufen dient ein Start mit ausdrücklichem Parameter, zum Beispiel ein Kommandozeilen-Agent mit `--effort`. Zusätzliche Wächter über Themen-Wächtern sind kein Standard: Jeder Themen-Wächter beweist, baut, testet und berichtet selbst, und die Vollsuite beim Merge ist die gemeinsame Prüfung.

Standardbesetzung (Nutzerentscheidung 27.09.2026; in den Projektanweisungen ersetzen, wenn deine abweicht): Chef und Wächter laufen auf Claude Opus 5.5 mit Effort medium. Schwieriges eskaliert zu Opus mit Effort high oder zu Codex GPT-6 Astra mit Effort medium. Fable nur, wenn der Nutzer es für die Aufgabe nennt. Das Agent-Werkzeug übernimmt den Effort der Hauptsitzung; eine echte Stufe braucht deshalb einen eigenen Start: `claude -p --model opus --effort high` (oder `medium`).

<!-- rule:MR-05 -->
## Kontingent-Wache für Agenten bei Zweit-Anbietern

Konten mit Nutzungsfenster (zum Beispiel das 5-Stunden-Fenster von Codex) können mitten in der Welle leerlaufen; ein Agent auf einem erschöpften Konto steht dann stundenlang still, während der Chef ihn für tätig hält. Deshalb:

- Vor jedem Start auf einem solchen Konto den aktuellen Verbrauch lesen. Ab etwa 85 % dort keinen neuen Lauf starten: die Aufgabe einem anderen Modell geben oder bis zum Reset warten.
- Das Startskript sperrt selbst, statt sich aufs Gedächtnis zu verlassen. Beispiel: ein Bau-Startskript im Projekt ruft zuerst `scripts/codex-limit.sh --kurz` auf und endet oberhalb der Schwelle mit Exit-Code 4 und einer Zeile im Wellenlog.
- Bei jedem Lagebericht und jedem Aufwachen laufende Läufe auf Stillstand prüfen: Änderungszeit von Log und Ausgabe sowie Limit- oder Kapazitätsmeldungen darin. Ein Lauf, der am Kontingent hängt, wird ersetzt, nicht abgewartet.
- Den Stand der Nutzungsfenster je Anbieter in der Token-Übersicht des Handoffs nennen.

<!-- rule:MR-03 -->
## Aktuell geprüfte Hinweise

Am 11.09.2026 ausschließlich anhand offizieller Primärdokumentation geprüft:

- OpenAI-API-Seiten nennen für GPT-6 Astra und GPT-5.6 Sol Kontextfenster von 1.050.000 Token. Das bestimmt keine Codex-Hostgrenze.
- OpenAI dokumentiert beim API-Prompt-Caching für GPT-5.6 und neuer mindestens beziehungsweise standardmäßig 30 Minuten Aufbewahrung und automatisches Caching geeigneter Präfixe ab 1.024 sichtbaren Eingabetoken. Das bestimmt weder Cacheverhalten noch Abrechnung eines Codex-Abonnements.
- Anthropic dokumentiert modellabhängige Claude-Kontextfenster bis zu 1 Mio. Token und getrennte Claude-Code-Cache-Standards für Hauptgespräche im Abonnement und andere Interaktionen. Das belegt weder Cache noch Kontingent der laufenden Sitzung.

Quellen: [GPT-6 Astra](https://developers.openai.com/api/docs/models/gpt-6-astra), [GPT-5.6 Sol](https://developers.openai.com/api/docs/models/gpt-5.6-sol), [OpenAI-Prompt-Caching](https://developers.openai.com/api/docs/guides/prompt-caching), [Claude-Kontextfenster](https://platform.claude.com/docs/en/build-with-claude/context-windows), [Claude-Code-Prompt-Caching](https://code.claude.com/docs/en/prompt-caching).
