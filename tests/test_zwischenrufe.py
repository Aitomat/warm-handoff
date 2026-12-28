"""Zwischenrufe-Skript und Hook-Vorlage; osascript und open sind Attrappen."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKRIPT = ROOT / "scripts/zwischenrufe.sh"
HOOK = ROOT / "templates/hooks/zwischenrufe-hook.py"
MARKE = "AB HIER NEUE ZWISCHENRUFE"


class Basis(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="zwischenrufe-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.projekt = self.root / "Projekt für Übung"
        self.projekt.mkdir()
        self.datei = self.projekt / "_zwischenrufe-Prüfung mit Leerzeichen.md"
        self.calls = self.root / "calls.txt"
        self.calls.write_text("")
        bin_ = self.root / "bin"
        bin_.mkdir()
        # Snapshot before save. A successful Apple event need not persist the text.
        (bin_ / "osascript").write_text(
            r'''#!/bin/bash
if [[ "$*" == *"is running"* ]]; then echo "${LAEUFT:-true}"; exit; fi
script="$(cat)"
printf '%s\nosascript %s\n' "$script" "$*" >> "$CALLS"
if [ -n "${EDITOR_STATE:-}" ]; then echo "$EDITOR_STATE"; exit; fi
if [ -n "${EDITOR_FILE:-}" ]; then
    cat "$EDITOR_FILE" > "$3"
elif [[ "$2" == *.rtf ]]; then
    /usr/bin/textutil -convert txt -stdout "$2" > "$3"
else
    cat "$2" > "$3"
fi
if [ -n "${GETIPPT:-}" ]; then
    printf '%s\n' "$GETIPPT" >> "$3"
    if [[ "$script" == *"save d"* && -z "${SAVE_IGNORED:-}" ]]; then
        printf '%s\n' "$GETIPPT" >> "$2"
    fi
fi
echo erfasst
''')
        (bin_ / "open").write_text('#!/bin/bash\nprintf "open %s\\n" "$*" >> "$CALLS"\n')
        for attrappe in bin_.iterdir():
            attrappe.chmod(0o755)
        self.env = {**os.environ, "PATH": f"{bin_}:{os.environ['PATH']}", "CALLS": str(self.calls),
                    "WARM_HANDOFF_STATE": str(self.root / "stand"), "CLAUDE_PROJECT_DIR": str(self.projekt)}
        self.env.pop("ZWISCHENRUFE_DATEI", None)
        self.env.pop("WARM_HANDOFF_HOOKS", None)

    def ruf(self, befehl, *extra, stdin="", **env):
        return subprocess.run(["bash", str(SKRIPT), befehl, str(self.datei), *extra], input=stdin,
                              env={**self.env, **env}, capture_output=True, text=True, timeout=60)

    def schreibe(self, text):
        with self.datei.open("a", encoding="utf-8") as f:
            f.write(text)

    def neu(self):
        lauf = self.ruf("neu", "Welle 7")
        self.assertEqual(lauf.returncode, 0, lauf.stderr)

    def antworte(self, text="Geplant als Thema X.", **env):
        return self.ruf("antworten", "-", stdin=text, **env)

    def check_ignored_save(self):
        self.neu()
        self.calls.write_text("")
        before = self.datei.read_bytes()
        env = dict(GETIPPT="Noch offen 🐝", SAVE_IGNORED="1")
        for action in ("zeigen", "lesen"):
            result = self.ruf(action, **env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn(env["GETIPPT"], result.stdout)
            self.assertIn("ungesicherte", result.stderr.lower())
            self.assertEqual(len(result.stderr.splitlines()), 1)
        calls = self.calls.read_text()
        for operation in ("save d", "close d", "open -g"):
            self.assertNotIn(operation, calls)
        self.calls.write_text("")
        for i in (1, 2):
            result = self.antworte(**env)
            self.assertEqual(result.returncode, 3, result.stderr)
            self.assertEqual(self.datei.read_bytes(), before)
            copies = list(Path(self.env["WARM_HANDOFF_STATE"]).rglob("editortext-*.txt"))
            self.assertEqual(len(copies), i)
            self.assertTrue(any(str(p) in result.stderr for p in copies))
            for copy in copies:
                self.assertTrue(copy.read_text().endswith(env["GETIPPT"]+"\n"))
                self.assertEqual(copy.stat().st_mode & 0o777, 0o600)
        calls = self.calls.read_text()
        self.assertLess(calls.index("text of d"), calls.index("save d"))
        self.assertLess(calls.index("save d"), calls.index("close d saving yes"))
        self.assertTrue(calls.rstrip().endswith(f"open -g -a TextEdit {self.datei}"))

    def endmarke_am_schluss(self):
        return self.datei.read_text(encoding="utf-8").rstrip().endswith(f"{MARKE}\n\n>>>")


class SkriptTests(Basis):
    def test_editor_meldet_erfolg_ohne_zu_sichern(self):
        self.check_ignored_save()

    def test_editor_zeilenenden_und_geschuetzte_leerzeichen(self):
        self.neu()
        self.schreibe("Doppelt hier\nDoppelt hier\n")
        snapshot = self.root / "editor"
        snapshot.write_bytes(self.datei.read_text().replace(" ", "\xa0").replace("\n", "\r").encode())
        self.assertFalse(self.ruf("lesen", EDITOR_FILE=str(snapshot)).stderr)
        self.assertEqual(self.antworte(EDITOR_FILE=str(snapshot)).returncode, 0)
        self.assertEqual(self.antworte(GETIPPT="Doppelt hier", SAVE_IGNORED="1").returncode, 3)

    def test_neu_legt_kopf_und_endmarke_an_und_ueberschreibt_nie(self):
        self.neu()
        text = self.datei.read_text(encoding="utf-8")
        self.assertEqual(text.splitlines()[0], str(self.datei))
        self.assertTrue(text.splitlines()[1].startswith("Stand: "))
        self.assertTrue(self.endmarke_am_schluss())
        self.assertIn(f"open -g -a TextEdit {self.datei}", self.calls.read_text())
        self.assertEqual(self.ruf("pruefen").returncode, 0)
        self.assertEqual(self.ruf("neu").returncode, 2)
        self.assertEqual(self.datei.read_text(encoding="utf-8"), text)

    def test_runde_lesen_antworten_pruefen(self):
        self.neu()
        self.schreibe("Größerer Knopf für Übersicht\n")
        self.assertEqual(self.ruf("pruefen").returncode, 4)
        self.assertEqual(self.ruf("lesen").stdout.strip(), ">>> \nGrößerer Knopf für Übersicht")
        self.assertEqual(self.ruf("pruefen").returncode, 5)
        lauf = self.antworte("Um ZEITMARKE geplant.")
        self.assertEqual(lauf.returncode, 0, lauf.stderr)
        text = self.datei.read_text(encoding="utf-8")
        self.assertIn("Größerer Knopf für Übersicht", text)
        self.assertNotIn("ZEITMARKE", text)
        self.assertIn("Neue Zwischenrufe gelesen: ja", text)
        self.assertIn("ZWISCHENRUFE BIS HIER BEARBEITET — ", text)
        self.assertTrue(self.endmarke_am_schluss())
        self.assertEqual(self.ruf("pruefen").returncode, 0)
        self.assertEqual(self.ruf("lesen").stdout.strip(), "Keine neuen Zwischenrufe.")

    def test_neues_zwischen_lesen_und_antworten_bricht_ab(self):
        self.neu()
        self.schreibe("Erstens\n")
        self.ruf("lesen")
        self.schreibe("Zweitens\n")
        vorher = self.datei.read_bytes()
        lauf = self.antworte()
        self.assertEqual(lauf.returncode, 3)
        self.assertIn("Zweitens", lauf.stdout)
        self.assertEqual(self.datei.read_bytes(), vorher)
        self.assertEqual(self.antworte().returncode, 3, "Abbruch gilt nicht als Lesen")
        self.ruf("lesen")
        self.assertEqual(self.antworte().returncode, 0)

    def test_ungesichert_getipptes_wird_gesichert_und_vorgelegt(self):
        self.neu()
        self.ruf("lesen")
        lauf = self.antworte(GETIPPT="Noch im Editor")
        self.assertEqual(lauf.returncode, 3)
        self.assertIn("Noch im Editor", lauf.stdout)
        self.assertIn("Noch im Editor", self.datei.read_text(encoding="utf-8"))
        self.assertNotIn("Geplant als Thema X.", self.datei.read_text(encoding="utf-8"))
        self.assertTrue(self.calls.read_text().rstrip().endswith(f"open -g -a TextEdit {self.datei}"))

    def test_ohne_lesen_und_bei_unklarem_editor_wird_nichts_angehaengt(self):
        self.datei.write_text(f"Alt\n\n{MARKE}\n\n>>> Frage\n", encoding="utf-8")
        vorher = self.datei.read_bytes()
        self.assertEqual(self.antworte().returncode, 3)
        self.ruf("lesen")
        self.assertEqual(self.antworte(EDITOR_STATE="unklar").returncode, 3)
        self.assertEqual(self.antworte(LAEUFT="unklar").returncode, 3)
        self.assertEqual(self.datei.read_bytes(), vorher)

    def test_geschlossenes_dokument_bleibt_geschlossen(self):
        self.neu()
        self.calls.write_text("")
        self.assertEqual(self.antworte(EDITOR_STATE="nicht offen").returncode, 0)
        self.assertNotIn("open -g", self.calls.read_text())
        self.assertIn("Neue Zwischenrufe gelesen: nein", self.datei.read_text(encoding="utf-8"))

    def test_text_oberhalb_der_marke_wird_gefunden(self):
        self.neu()
        self.antworte("Antwort eins.")
        text = self.datei.read_text(encoding="utf-8")
        self.datei.write_text(text.replace("Antwort eins.", "Antwort eins.\nNein, bitte anders."), encoding="utf-8")
        self.assertEqual(self.ruf("pruefen").returncode, 4)
        self.assertIn("Nein, bitte anders.", self.ruf("lesen").stdout)

    def test_zitierte_marke_verdeckt_keinen_text(self):
        self.neu()
        self.schreibe(f"Davor\nEr schreibt „{MARKE}“ nicht hin\n{MARKE}\nDanach\n")
        gelesen = self.ruf("lesen").stdout
        self.assertIn("Davor", gelesen)
        self.assertIn("Danach", gelesen)

    def test_pruefen_meldet_fehlende_endmarke(self):
        self.datei.write_text("Kopf\n\nZWISCHENRUFE BIS HIER BEARBEITET — 10:00\n", encoding="utf-8")
        self.ruf("lesen")
        self.datei.write_text(f"{MARKE}\n\n>>>\n\nZWISCHENRUFE BIS HIER BEARBEITET — 10:00\n", encoding="utf-8")
        self.assertIn("Endmarke", self.ruf("pruefen").stdout)

    def test_symlink_rtf_und_leere_antwort_werden_abgelehnt(self):
        self.neu()
        echt = self.datei
        vorher = echt.read_bytes()
        self.assertEqual(self.antworte("  \n").returncode, 2)
        self.datei = self.projekt / "alias.md"
        self.datei.symlink_to(echt)
        self.assertEqual(self.antworte().returncode, 2)
        self.datei = self.projekt / "eingang.rtf"
        self.datei.write_text("RTF")
        self.assertEqual(self.antworte().returncode, 2)
        self.assertEqual(echt.read_bytes(), vorher)

    def test_geaendertes_handoff_rtf_wird_einmal_gemeldet(self):
        self.neu()
        archiv = self.projekt / "handoff-archiv"
        archiv.mkdir()
        (archiv / "_handoff-projekt-1.rtf").write_text("a")
        self.assertIn("Handoff-RTF", self.ruf("lesen").stderr)
        self.assertNotIn("Handoff-RTF", self.ruf("lesen").stderr)
        (archiv / "_handoff-projekt-1.rtf").write_text("b")
        self.assertIn("Handoff-RTF", self.ruf("lesen").stderr)

    def test_alter_name_verweist_auf_das_neue_skript(self):
        self.neu()
        self.schreibe("Wunsch\n")
        self.ruf("lesen")
        lauf = subprocess.run(["bash", str(ROOT / "scripts/zwischenrufe-antwort.sh"), str(self.datei),
                               "Alt aufgerufen.", "--keine-neuen"], env=self.env, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(lauf.returncode, 0, lauf.stderr)
        self.assertIn("Alt aufgerufen.", self.datei.read_text(encoding="utf-8"))
        self.assertTrue(self.endmarke_am_schluss())


class HookTests(Basis):
    def hook(self, art, sitzung="s1", aktiv=False, **env):
        lauf = subprocess.run(["python3", str(HOOK), art], env={**self.env, **env}, capture_output=True, text=True,
                              input=json.dumps({"session_id": sitzung, "stop_hook_active": aktiv}), timeout=60)
        self.assertEqual(lauf.returncode, 0)
        self.assertEqual(lauf.stderr, "")
        return json.loads(lauf.stdout) if lauf.stdout.strip() else None

    def kontext(self, **env):
        return self.hook("prompt", **env)["hookSpecificOutput"]["additionalContext"]

    def test_prompt_legt_ungelesenes_vor_ohne_es_abzuhaken(self):
        self.assertIn("Uhrzeit: ", self.kontext())
        self.neu()
        self.assertNotIn("Zwischenrufe", self.kontext())
        self.schreibe("Bitte größer\n")
        self.assertIn("Bitte größer", self.kontext())
        self.assertEqual(self.ruf("pruefen").returncode, 4)

    def test_stop_erinnert_genau_einmal(self):
        self.neu()
        self.schreibe("Bitte größer\n")
        self.assertIsNone(self.hook("stop"), "Ungelesenes, das niemand vorgelegt bekam, hält nicht auf")
        self.ruf("lesen")
        self.assertIsNone(self.hook("stop", aktiv=True))
        meldung = self.hook("stop")
        self.assertEqual(meldung["decision"], "block")
        self.assertIn("antworten", meldung["reason"])
        self.assertIsNone(self.hook("stop"))
        self.antworte()
        self.assertIsNone(self.hook("stop"))

    def test_stop_erinnert_an_vorgelegtes_und_fehlende_endmarke(self):
        self.neu()
        self.schreibe("Bitte größer\n")
        self.kontext()
        self.assertIsNone(self.hook("stop", sitzung="andere"))
        self.assertEqual(self.hook("stop")["decision"], "block")
        self.datei.write_text("Von Hand beantwortet\n\nZWISCHENRUFE BIS HIER BEARBEITET — 10:00\n", encoding="utf-8")
        self.assertIn("Endmarke", self.hook("stop")["reason"])

    def test_abschaltbar_und_still_bei_fehlern(self):
        self.neu()
        self.schreibe("Text\n")
        self.assertIsNone(self.hook("prompt", WARM_HANDOFF_HOOKS="aus"))
        lauf = subprocess.run(["python3", str(HOOK), "stop"], env=self.env, input="kein json",
                              capture_output=True, text=True, timeout=60)
        self.assertEqual((lauf.returncode, lauf.stdout), (0, ""))

    def test_vorlage_ist_gueltiges_json_mit_beiden_ereignissen(self):
        hooks = json.loads((ROOT / "templates/hooks/settings-hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(set(hooks), {"UserPromptSubmit", "Stop"})


if __name__ == "__main__":
    unittest.main()
