"""RTF-Eingang. Editor und Öffnen sind ausschließlich die Attrappen aus Basis."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

from test_zwischenrufe import Basis, HOOK, MARKE

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from render_rtf import Paragraph, inbox_read, rtf
from zwischenrufe_archiv import split_compact, split_history


class RtfTests(Basis):
    def setUp(self):
        super().setUp()
        self.env.pop("WARM_HANDOFF_ARCHIVE_MINUTES", None)
        self.alt = self.datei
        self.datei = self.alt.with_suffix(".rtf")
        self.state = Path(self.env["WARM_HANDOFF_STATE"])

    def text(self):
        return subprocess.check_output(["textutil", "-convert", "txt", "-stdout", self.datei], text=True)

    def ersetze(self, alt, neu):
        raw = self.datei.read_text()
        self.assertIn(alt, raw)
        self.datei.write_text(raw.replace(alt, neu, 1))

    def antwort(self, text, **env):
        result = self.antworte(text, **env)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_editor_meldet_erfolg_ohne_zu_sichern(self):
        self.check_ignored_save()

    def test_oben_neu_und_drei_antworten(self):
        self.neu()
        self.assertEqual(self.ruf("neu").returncode, 2)
        for i in range(3):
            lines = self.text().splitlines()
            self.assertEqual(lines[0], str(self.datei))
            self.assertTrue(lines[1].startswith("Stand: "))
            self.assertEqual([x for x in lines[2:] if x.strip()][:3], ["Welle 7", MARKE, ">>> "])
            self.assertEqual(self.datei.stat().st_mode & 0o777, 0o644)
            self.ersetze(">>> ", f">>> Wunsch {i}")
            self.assertIn(f"Wunsch {i}", self.ruf("zeigen").stdout)
            self.assertEqual(self.ruf("pruefen").returncode, 4)
            self.assertIn(f"Wunsch {i}", self.ruf("lesen").stdout)
            self.assertEqual(self.ruf("pruefen").returncode, 5)
            before = self.datei.read_bytes()
            self.antwort(f"Ergebnis {i} ZEITMARKE")
            self.assertIn(before, [p.read_bytes() for p in self.state.rglob("*.rtf")])
            self.assertEqual(self.ruf("pruefen").returncode, 0)
        text = self.text()
        self.assertNotIn("ZEITMARKE", text)
        self.assertEqual(text.count(MARKE), 1)
        self.assertLess(text.index(">>> "), text.index("Wunsch 2"))
        for i in (2, 1):
            self.assertLess(text.index(f"Ergebnis {i}"), text.index(f"Wunsch {i-1}"))
            self.assertLess(text.index(f"Wunsch {i}"), text.index(f"Ergebnis {i-1}"))
        self.assertEqual(list(self.projekt.iterdir()), [self.datei])

    def test_mitten_im_text_geaendert_geloescht_und_userantwort(self):
        self.neu()
        self.antwort("Vorne\nAlt\nHinten\nZu entfernen\nFrage\n>>>Userantwort: \nEnde")
        self.ersetze("Alt", r"Alt plus\par **Bitte**")
        self.ersetze("Zu entfernen\\par", "\\par")
        self.ersetze("Userantwort: ", "Userantwort: Ja!")
        gelesen = self.ruf("lesen").stdout
        for wort in ("Vorne", "Alt plus", "**Bitte**", "Hinten", "Ja!"):
            self.assertIn(wort, gelesen)
        self.antwort("Auswertung")
        self.antwort("Nachtrag")
        for text in (self.text(), next(self.state.rglob("*.md")).read_text()):
            self.assertIn("Vorne\nAlt plus\n**Bitte**\nHinten\n\nFrage\n>>>Userantwort: Ja!\nEnde", text)
            self.assertLess(text.index("**Bitte**"), text.index("Auswertung"))
            self.assertNotIn("Zu entfernen", text)
        self.assertEqual(self.ruf("lesen").stdout.strip(), "Keine neuen Zwischenrufe.")

    def test_neues_beim_sichern_und_editor_unklar(self):
        self.neu()
        saved = self.datei.read_bytes()
        for env in (dict(EDITOR_STATE="?"), dict(LAEUFT="?")):
            self.assertEqual(self.antworte(**env).returncode, 3)
            self.assertEqual(saved, self.datei.read_bytes())
        self.ersetze(">>> ", ">>> Hallo")
        self.assertEqual(self.antworte().returncode, 3)
        self.ruf("lesen")
        fake = self.root / "bin/osascript"
        fake.write_text(fake.read_text().replace('script=', '''sed 's/Hallo/Hallo Zusatz/' "$2" > "$2.tmp"
mv "$2.tmp" "$2"
script='''))
        lauf = self.antworte()
        self.assertEqual(lauf.returncode, 3)
        self.assertIn("Zusatz", lauf.stdout)
        self.assertNotIn("Geplant", self.text())
        self.assertIn("close d saving yes", self.calls.read_text())
        self.assertEqual(self.antworte().returncode, 3)

    def test_auch_geschlossen_im_hintergrund_oeffnen(self):
        self.neu()
        for env in (dict(LAEUFT="false"), dict(EDITOR_STATE="nicht offen")):
            self.calls.write_text("")
            self.antwort("Antwort", **env)
            self.assertIn(f"open -g -a TextEdit {self.datei}", self.calls.read_text())

    def test_links_gold_sonderzeichen_und_fremde_schrift(self):
        self.neu()
        bild = self.projekt / "Bild eins.png"
        bild.touch()
        original = f"Grüße 👩🏽‍💻 ⟦Screenshot: {bild}⟧ ⟦Kopie: „**ja**“⟧ https://example.org/a"
        data = subprocess.check_output(["textutil", "-convert", "rtf", "-format", "txt", "-stdin", "-stdout"],
                                       input=self.text().replace(">>> ", ">>> "+original).encode())
        self.datei.write_bytes(data)
        self.assertIn(original, self.ruf("lesen").stdout)
        self.antwort("❗ Prüfen\n>>>Userantwort: \n[Beleg](https://example.org/b)")
        self.ersetze("Userantwort: ", r"Userantwort: {\fs12 winzig} {\field{\*\fldinst{HYPERLINK "
                     r'"https://example.org/c"}}{\fldrslt hier}}')
        self.assertIn("winzig hier", self.ruf("lesen").stdout)
        self.antwort("OK")
        self.assertIn(original, self.text())
        raw = self.datei.read_text()
        for target in [bild.as_uri(), *("https://example.org/"+x for x in "abc")]:
            self.assertIn(f'HYPERLINK "{target}"', raw)
        quote = next(s for s in raw.splitlines() if "Kopie" in s)
        self.assertIn(r"\fs36", quote)
        self.assertNotIn(r"\chcbpat1", quote)
        for word in (">>> ", "winzig", "Pr\\u252?fen"):
            line = next(s for s in raw.splitlines() if word in s)
            for code in (r"\fs36", r"\chcbpat1", r"\cf2"):
                self.assertIn(code, line)

    def test_rtfd_und_bild_stoppen(self):
        self.neu()
        bundle = self.datei.with_suffix(".rtfd")
        bundle.mkdir()
        self.assertIn("rtfd", self.ruf("lesen").stderr.lower())
        self.assertNotEqual(self.antworte().returncode, 0)
        bundle.rmdir()
        self.ersetze(">>> ", r">>> {\pict\pngblip 0000}")
        vorher = self.datei.read_bytes()
        self.assertNotEqual(self.ruf("lesen").returncode, 0)
        self.assertNotEqual(self.antworte().returncode, 0)
        self.assertEqual(self.datei.read_bytes(), vorher)

    def test_umstellen_und_unbeantwortetes(self):
        ziel, self.datei = self.datei, self.alt
        self.neu()
        for i in range(2):
            self.schreibe(f"Frage {i} **wörtlich**\n")
            self.ruf("lesen")
            self.antwort(f"Antwort {i} 🐝")
        self.schreibe("Noch offen\n")
        vorher = self.alt.read_bytes()
        lauf = self.ruf("umstellen", str(ziel), "Weiter")
        self.assertEqual(lauf.returncode, 0, lauf.stderr)
        bestand = ziel.read_bytes()
        self.assertEqual(self.ruf("umstellen", str(ziel)).returncode, 2)
        self.assertEqual(ziel.read_bytes(), bestand)
        self.assertEqual(vorher, self.alt.read_bytes())
        self.datei = ziel
        text = self.text()
        self.assertLess(text.index("Antwort 1"), text.index("Antwort 0"))
        for line in vorher.decode().splitlines():
            self.assertIn(line, text)
        self.assertIn("Noch offen", self.ruf("lesen").stdout)
        self.assertEqual(self.ruf("kompakt").returncode, 3)
        # Edit the legacy marker before the first reply archives the imported history.
        raw = self.datei.read_text()
        pos = raw.rindex(MARKE)
        self.datei.write_text(raw[:pos]+raw[pos:].replace(MARKE, MARKE+r"\par Sp\u228?ter", 1))
        self.assertIn("Später", self.ruf("lesen").stdout)
        self.antwort("Verstanden")
        self.assertEqual(self.ruf("pruefen").returncode, 0)
        self.assertIn("Später", self.text())
        archiv = "\n".join(row.text for row in inbox_read(self.archiv.read_bytes())[3:])
        self.assertIn(MARKE+"\nSpäter", archiv)
        for line in vorher.decode().splitlines():
            self.assertIn(line, archiv)

    def test_umstellen_bei_nur_einer_schlussmarke(self):
        ziel, self.datei = self.datei, self.alt
        first = "---\nFrage eins\nAntwort eins\n"
        second = "---\nFrage zwei\nAntwort zwei\n"
        old = "# Alt\n"+first+second+MARKE+"\n>>> \n"
        self.datei.write_text(old)
        result = self.ruf("umstellen", str(ziel))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.datei = ziel
        text = self.text()
        self.assertLess(text.index(second), text.index(first))
        self.assertLess(text.index(second), text.rindex(MARKE))
        self.assertEqual(self.alt.read_text(), old)

    def test_fremde_rtf_bleibt_offen_und_unveraendert(self):
        data = rb"{\rtf1\ansi Other\par}"
        self.datei.write_bytes(data)
        self.assertNotEqual(self.antworte().returncode, 0)
        self.assertEqual(self.calls.read_text(), "")
        self.assertEqual(self.datei.read_bytes(), data)

    def test_cocoa_tabelle_und_veraendertes_linkziel(self):
        self.neu()
        self.antwort("Siehe [Details](https://example.org/alt)")
        self.ersetze(">>> ", r">>> \par \trowd\cellx2000\cellx4000\intbl Links\cell Rechts\cell\row\pard Ende")
        saved = subprocess.check_output(["textutil", "-convert", "rtf", "-format", "rtf",
                                         "-stdout", self.datei])
        self.datei.write_bytes(saved)
        self.assertIn("Links\nRechts", self.ruf("lesen").stdout)
        self.ersetze("example.org/alt", "example.org/neu")
        self.assertEqual(self.antworte().returncode, 3)
        self.assertIn("example.org/neu", self.ruf("lesen").stdout)
        self.antwort("Neu verlinkt")
        self.assertIn("Links\nRechts", self.text())
        self.assertIn('HYPERLINK "https://example.org/neu"', self.datei.read_text())

    def test_zeilenumbruch_oben_und_ersetzter_text_mit_gleichen_zeilen(self):
        self.neu()
        self.antwort("Rand\n" + "Wiederholt\n"*500 + "Schluss")
        self.ersetze(">>> ", r">>> \par Nach Return")
        lauf = self.ruf("lesen")
        self.assertIn("Nach Return", lauf.stdout)
        self.assertNotIn("Schluss", lauf.stdout)
        self.antwort("Oben")
        self.assertEqual(self.text().count("Nach Return"), 1)
        self.ersetze("Rand", "Korrektur")
        self.assertNotIn("Schluss", self.ruf("lesen").stdout)
        self.antwort("Mitte")
        self.assertEqual(self.text().count("Wiederholt"), 500)

    def test_marke_entfernt_und_wiederhergestellt(self):
        self.neu()
        self.ersetze(MARKE, "Mein Text")
        self.assertIn("Mein Text", self.ruf("lesen").stdout)
        self.assertEqual(self.ruf("pruefen").returncode, 6)
        self.antwort("Gelesen")
        self.assertIn("Mein Text", self.text())
        self.assertEqual(self.ruf("pruefen").returncode, 0)

    def test_hook_nur_aktive_rtf(self):
        self.neu()
        self.ersetze(">>> ", ">>> RTFneu")
        self.alt.write_text(MARKE+"\n>>> MDneu")
        andere = self.projekt / "_zwischenrufe-andere.rtf"
        andere.write_bytes(self.datei.read_bytes())
        for pfad in ("", str(self.alt), str(self.datei)):
            env = dict(self.env, ZWISCHENRUFE_DATEI=pfad)
            result = subprocess.check_output(["python3", HOOK, "prompt"], env=env, input=b"{}")
            text = json.loads(result)["hookSpecificOutput"]["additionalContext"]
            self.assertNotIn("MDneu", text)
            self.assertEqual("RTFneu" in text, pfad == str(self.datei))

    def test_sammeln_bis_fuenf(self):
        self.neu()
        for i in range(1, 6):
            self.ersetze(">>> ", f">>> Punkt {i} ")
            vorher = self.datei.read_bytes()
            for _ in range(2):
                gelesen = self.ruf("lesen").stdout
                for j in range(1, i+1):
                    self.assertEqual(gelesen.count(f"Punkt {j}"), 1)
            self.assertEqual(self.ruf("pruefen").returncode, 5)
            self.assertEqual(self.datei.read_bytes(), vorher)
        self.antwort("Alle fünf bearbeitet.")
        self.assertEqual(self.ruf("pruefen").returncode, 0)
        text = self.text()
        self.assertEqual(text.count("Antwort · "), 1)
        self.assertEqual(text.count("Punkt "), 5)

    def test_erneut_lesen_nach_nachtrag(self):
        self.neu()
        self.ersetze(">>> ", ">>> Erstes Thema")
        self.ruf("lesen")
        self.ersetze("Erstes Thema", r"Erstes Thema\par Zweites Thema")
        original = self.datei.read_bytes()
        self.assertEqual(self.antworte("Nur eins").returncode, 3)
        self.assertEqual(self.datei.read_bytes(), original)
        self.assertIn("Zweites Thema", self.ruf("lesen").stdout)
        self.antwort("Beide Themen")
        self.assertEqual(self.ruf("pruefen").returncode, 0)
        text = self.text()
        self.assertEqual(text.count("Antwort · "), 1)
        self.assertIn("Erstes Thema\nZweites Thema", text)

    def test_frage_erst_unten_bis_nutzer_schreibt(self):
        self.neu()
        feld = self.root / "frage.md"
        feld.write_text("Welche Farbe?")
        vorher = self.datei.read_bytes()
        self.assertEqual(self.ruf("antworten", "-", "--offen", feld,
                                  stdin="Zum Export\nWelche Farbe?").returncode, 3)
        self.assertEqual(self.datei.read_bytes(), vorher)
        self.antwort("Welche Farbe?")
        self.ruf("lesen")
        self.assertNotIn("Offen von dir", self.text())
        self.ersetze(">>> ", ">>> Neues Thema")
        self.assertIn("Neues Thema", self.ruf("lesen").stdout)
        self.assertEqual(self.offen("Welche Farbe?").returncode, 0)
        text = self.text()
        self.assertLess(text.index("Offen von dir"), text.index("Dein Zwischenruf"))
        self.assertEqual(text.count(">>>Userantwort:"), 1)

    def test_frage_ohne_folgeeingabe_ins_handoff(self):
        self.neu()
        self.antwort("Welche Farbe?")
        self.assertEqual(self.ruf("pruefen").returncode, 0)
        self.assertNotIn("Offen von dir", self.text())
        frage, = [z for z in self.text().splitlines() if z.endswith("?")]
        # Die offene Frage geht in den Entwurf.
        md = self.root / "_handoff-test.md"
        md.write_text(f"## Entscheidungen und Fragen\n{frage}\n>>>Userantwort:\n")
        renderer = Path(__file__).resolve().parents[1] / "scripts/handoff-rtf.sh"
        subprocess.run(["bash", renderer, md], check=True, env=self.env, capture_output=True)
        text = subprocess.check_output(["textutil", "-convert", "txt", "-stdout",
                                        md.with_suffix(".rtf")], text=True)
        self.assertEqual(text.count("Welche Farbe?"), 1)
        self.assertIn("Welche Farbe?\n>>>Userantwort:", text)

    def test_veraltete_liste_nach_feld_und_chat(self):
        self.neu()
        liste = "Farbe?\nOrt?\nZeit?"
        self.assertEqual(self.offen(liste).returncode, 0)
        self.ersetze("Userantwort: ", "Userantwort: Blau")
        self.ruf("lesen")
        vorher = self.datei.read_bytes()
        for alt in (liste, "Ort?\nZeit?"):
            self.assertEqual(self.offen(alt, "--erledigt", "Ort").returncode, 3)
            self.assertEqual(self.datei.read_bytes(), vorher)
        self.assertEqual(self.offen("Zeit?", "--erledigt", "Ort").returncode, 0)
        self.assertIn("Userantwort: Blau", self.text())
        self.assertEqual(self.ruf("kompakt", "--behalte", "0").returncode, 0)
        for alt in ("Farbe?", "Ort?"):
            self.assertEqual(self.offen("Zeit?\n"+alt).returncode, 3)
        self.assertEqual(self.offen("Zeit?\nNeue Farbe?").returncode, 0)

    def test_aenderung_waehrend_der_rueckpruefung(self):
        self.neu()
        vorher = self.datei.read_bytes()
        fake = self.root / "bin/textutil"
        fake.write_text("""#!/bin/bash
if [ ! -e "$RACE" ]; then
    touch "$RACE"
    sed 's/>>> />>> Parallel/' "$INBOX" > "$INBOX.tmp"
    mv "$INBOX.tmp" "$INBOX"
fi
exec /usr/bin/textutil "$@"
""")
        fake.chmod(0o755)
        result = self.antworte(RACE=str(self.root/"race"), INBOX=str(self.datei))
        self.assertEqual(result.returncode, 3)
        self.assertEqual(self.datei.read_bytes(), vorher.replace(b">>> ", b">>> Parallel"))
        fake.unlink()
        self.assertIn("Parallel", self.ruf("lesen").stdout)

    def test_klartext_import_verliert_keine_bestehenden_linkziele(self):
        self.neu()
        self.ersetze(">>> ", r'>>> {\field{\*\fldinst HYPERLINK "https://example.org/a"}{\fldrslt Hier}}')
        self.ruf("lesen")
        self.antwort("Erste Antwort")
        data = subprocess.check_output(["textutil", "-convert", "rtf", "-format", "txt", "-stdin", "-stdout"],
                                       input=self.text().replace(">>> ", ">>> Zweite Frage", 1).encode())
        self.datei.write_bytes(data)
        gelesen = self.ruf("lesen").stdout
        self.assertNotIn(str(self.datei), gelesen)
        self.antwort("Zweite Antwort")
        self.assertIn('HYPERLINK "https://example.org/a"', self.datei.read_text())
        self.assertEqual(self.text().count("Hier"), 1)

    def test_langer_absatz(self):
        self.neu()
        lang = "x"*150000
        self.ersetze(">>> ", ">>> "+lang)
        start = time.monotonic()
        self.assertIn(lang, self.ruf("lesen").stdout)
        self.antwort("Erhalten")
        self.assertLess(time.monotonic()-start, 3)
        self.assertIn(lang, self.text())

    def test_format_und_linkziele_nach_zehn_runden(self):
        self.env["WARM_HANDOFF_ARCHIVE_MINUTES"] = "180"
        self.neu()
        original = ">>> **wörtlich** [Beleg](https://example.org/user)\n# Original\n\n- `code`\n---"
        targets = []
        for i in range(10):
            # Exercise both Cocoa saves and a plain-text copy without fields.
            text = self.text()
            self.assertEqual(text.splitlines()[4:7], [">>> ", "", ""])
            if i in (0, 5):
                new = text.replace(">>> ", original if not i else ">>> Mitte", 1)
                data = subprocess.check_output(["textutil", "-convert", "rtf", "-format", "txt",
                                                "-stdin", "-stdout"], input=new.encode())
            else:
                data = subprocess.check_output(["textutil", "-convert", "rtf", "-format", "rtf",
                                                "-stdout", self.datei])
                self.datei.write_bytes(data)
                self.ersetze(">>> ", f">>> Wunsch {i}")
                data = self.datei.read_bytes()
            self.datei.write_bytes(data)
            result = self.ruf("lesen")
            self.assertEqual(result.returncode, 0, result.stderr)
            expected = {0: "wörtlich", 5: "Mitte"}.get(i, f"Wunsch {i}")
            self.assertIn(expected, result.stdout)
            self.assertNotIn("Ergebnis", result.stdout)
            target = f"https://example.org/{i}?x=1&y=2"
            targets.insert(0, target)
            self.antwort(f"# Ergebnis {i}\n- **fett** [Beleg]({target})\n1. `code`\n---\nEnde")
            raw = self.datei.read_text()
            self.assertEqual(re.findall(r'HYPERLINK "(https://example.org/\d+[^"]*)"', raw), targets)
            self.assertEqual(self.ruf("pruefen").returncode, 0)
        md = next(self.state.rglob("eingang.md")).read_text()
        text = self.text()
        for content in (md, text):
            self.assertEqual(content.count(original), 1)
            self.assertEqual(content.count("Dein Zwischenruf"), 10)
            self.assertEqual(content.count("Antwort · "), 10)
        for i, url in enumerate(reversed(targets)):
            self.assertIn(f"# Ergebnis {i}\n- **fett** [Beleg]({url})", md)
            self.assertIn(f"Ergebnis {i}\n• fett Beleg\n1. code\n\nEnde", text)
            self.assertNotIn(url, text)
        self.assertEqual(raw.count(r"\b fett"), 10)
        self.assertEqual(raw.count(r"\f1 code"), 10)
        self.assertEqual(raw.count(r"\li720\fi-360"), 20)
        self.assertEqual(raw.count(r"\b Antwort "), 10)
        self.assertEqual(raw.count(r"\b Ergebnis "), 10)
        self.assertEqual(raw.count(r"\sb360"), 10)
        self.assertLess(text.index("Dein Zwischenruf"), text.index("Wunsch 9"))
        self.assertLess(text.index("Wunsch 9"), text.index("Antwort · "))
        self.assertLess(text.index("Antwort · "), text.index("Ergebnis 9"))
        self.assertEqual(self.ruf("zeigen").stdout.strip(), "Keine neuen Zwischenrufe.")

    def test_pfade_webadressen_und_fehlende_ziele(self):
        self.neu()
        absolute = self.root / "Dokument.md"
        local = self.root / "Bild eins.png"
        tilde = self.root / "Notiz.txt"
        for path in (absolute, local, tilde):
            path.touch()
        self.antwort(f"{absolute}, ~/Notiz.txt ⟦Beispiel: {local}⟧ https://example.org/test.\n"
                     f"[**Datei**](<{local}>) [Fehlt](weg.md) /fehlt/weg.md",
                     HOME=str(self.root))
        raw = self.datei.read_text()
        self.assertEqual(raw.count("HYPERLINK"), 6)
        for path in (absolute, local, tilde):
            self.assertIn(path.as_uri(), raw)
        self.assertIn('HYPERLINK "https://example.org/test"', raw)
        self.assertIn("Datei Fehlt /fehlt/weg.md", self.text())
        self.assertNotIn("file:///fehlt", raw)

    def test_goldfeld_mit_zwei_leerzeilen(self):
        self.neu()
        self.antwort("Erste Antwort")
        raw = self.datei.read_text().splitlines()
        start = next(i for i, line in enumerate(raw) if ">>> " in line)
        self.assertEqual(self.text().splitlines()[4:7], [">>> ", "", ""])
        for line in raw[start:start+3]:
            self.assertIn(r"\fs36", line)
            self.assertIn(r"\chcbpat1\highlight1\cf2", line)
        self.assertNotIn(r"\chcbpat1", raw[start+3])

    def test_absatz_im_leeren_goldfeld_mit_appkit(self):
        from test_rtf_typing_continuation import SWIFT_PROBE
        self.neu()
        self.antwort("Agentenantwort")
        probe, saved = self.root / "probe.swift", self.root / "saved.rtf"
        probe.write_text(SWIFT_PROBE)
        result = subprocess.run(["swift", probe, self.datei, saved, ">>> "],
                                capture_output=True, text=True, env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        observed = json.loads(result.stdout)
        self.assertEqual(observed["fontSize"], 18)
        for channel in observed["foreground"]:
            self.assertTrue(0 <= channel < 0.2, observed)
        self.assertGreater(observed["red"], 0.95)
        self.assertTrue(0.88 < observed["green"] < 0.95)
        self.assertTrue(0.55 < observed["blue"] < 0.7)
        self.assertFalse(observed["agentHasBackground"])
        self.datei.write_bytes(saved.read_bytes())
        self.assertIn("Erster Absatz\nFortsetzung", self.ruf("lesen").stdout)
        self.antwort("Verstanden")
        self.assertEqual(self.text().count("Erster Absatz\nFortsetzung"), 1)

    def test_diktat_in_leerzeile_mit_absatzpause(self):
        self.neu()
        lines = self.datei.read_text().splitlines(keepends=True)
        index = next(i for i, line in enumerate(lines) if ">>> " in line) + 1
        lines[index] = lines[index].replace(r"\par}", r"Eins\par \par Zwei\par}")
        self.datei.write_text("".join(lines))
        self.assertIn("Eins\n\nZwei", self.ruf("lesen").stdout)
        self.antwort("Drei")
        self.assertIn("Eins\n\nZwei", self.text())

    def test_ein_verlorenes_feld_neben_aktivem_link(self):
        self.neu()
        self.antwort("[Hier](https://example.org/a) und [Hier](https://example.org/b)")
        self.ersetze(r'{\field{\*\fldinst HYPERLINK "https://example.org/a"}{\fldrslt Hier}}', "Hier")
        self.ersetze(">>> ", ">>> Weiter")
        self.assertIn("Weiter", self.ruf("lesen").stdout)
        self.antwort("Ergänzung")
        self.assertIn("Hier und Hier", self.text())
        for suffix in "ab":
            self.assertEqual(self.datei.read_text().count(f'HYPERLINK "https://example.org/{suffix}"'), 1)

    @property
    def archiv(self):
        return self.projekt / "zwischenrufe-archiv" / (self.datei.stem+"-archiv.rtf")

    def paare(self, anzahl):
        self.neu()
        for i in range(anzahl):
            self.ersetze(">>> ", rf">>> Bitte {i}\par \par **Original** {i}")
            self.assertIn(f"Bitte {i}", self.ruf("lesen").stdout)
            self.antwort(f"Ergebnis {i} 🐝\n[Quelle](https://example.org/{i})")

    @patch.dict(os.environ, WARM_HANDOFF_ARCHIVE_MINUTES="180")
    def test_kuerzen_zaehlt_nur_die_verifizierte_antwortzeit(self):
        rows = []
        for stamp in ("01.01.2026, 00:01", "31.12.2025, 23:59", "31.02.2025, 12:00", "unbekannt"):
            rows.extend([Paragraph("─", role="rule"), Paragraph("Dein Zwischenruf", role="label"),
                         Paragraph("Antwort · 01.01.2000, 00:00", role="quote"),
                         Paragraph("Antwort · " + stamp, role="label"),
                         Paragraph(stamp, role="reply"), Paragraph("", role="end")])

        def archived(now, immediate=False):
            return [r.text for r in split_history(rows, set(), 0, now, immediate)[2]
                    if r.role == "reply"]

        self.assertEqual(archived("01.01.2026, 02:59"), [])
        self.assertEqual(archived("01.01.2026, 03:00"), ["31.12.2025, 23:59"])
        self.assertEqual(archived("01.01.2026, 03:00", True),
                         ["01.01.2026, 00:01", "31.12.2025, 23:59"])

    def test_kuerzen_archiviert_ganze_paare_und_ergaenzt_oben(self):
        self.env["WARM_HANDOFF_ARCHIVE_MINUTES"] = "180"
        self.paare(4)
        vorher = self.datei.read_bytes()
        original = self.text()
        for args in [(), ("--behalte", "0")]:
            self.assertEqual(self.ruf("kuerzen", *args).returncode, 0)
            self.assertEqual(self.datei.read_bytes(), vorher)
            self.assertFalse(self.archiv.exists())
        for args, behalten in [(("--sofort",), 3), (("--behalte", "0", "--sofort"), 0)]:
            lauf = self.ruf("kuerzen", *args)
            self.assertEqual(lauf.returncode, 0, lauf.stderr)
            archiv = subprocess.check_output(["textutil", "-convert", "txt", "-stdout", self.archiv],
                                             text=True)
            self.assertEqual(archiv.splitlines()[0], str(self.archiv))
            self.assertEqual(self.archiv.stat().st_mode & 0o777, 0o644)
            self.assertEqual(self.text().count("Dein Zwischenruf"), behalten)
            aktiv = self.text().splitlines()
            self.assertEqual(aktiv[-1], "Bisher in dieser Welle")
            self.assertEqual(aktiv[7:-1]+archiv.splitlines()[3:]+aktiv[-1:],
                             original.splitlines()[7:])
            for i in range(4-behalten):
                self.assertIn(f'HYPERLINK "https://example.org/{i}"', self.archiv.read_text())
            self.assertEqual(next(self.state.rglob("vorher.rtf")).read_bytes(), vorher)
            vorher = self.datei.read_bytes()
            self.assertEqual(self.ruf("pruefen").returncode, 0)
            self.assertEqual(self.ruf("lesen").stdout.strip(), "Keine neuen Zwischenrufe.")
        stand = self.archiv.read_bytes()
        self.assertEqual(self.ruf("kuerzen").returncode, 0)
        self.assertEqual(self.archiv.read_bytes(), stand)

    def test_kuerzen_stoppt_ohne_sichern_bei_eingaben(self):
        self.paare(1)
        self.calls.write_text("")
        for env in [dict(GETIPPT="Ungesichert"), dict(EDITOR_STATE="?"), {}, {}]:
            if not env:
                if "Neu" in self.text():
                    self.ruf("lesen")
                else:
                    self.ersetze("Ergebnis", "Neu")
            vorher = self.datei.read_bytes()
            for command in ("kuerzen", "kompakt"):
                self.assertEqual(self.ruf(command, "--behalte", "0", **env).returncode, 3)
            self.assertEqual(self.datei.read_bytes(), vorher)
            self.assertFalse(self.archiv.exists())
        self.assertNotIn("save d", self.calls.read_text())
        self.assertNotIn("close d", self.calls.read_text())

    def test_archiv_nach_schreiben_zuruecklesen(self):
        self.paare(1)
        vorher = self.datei.read_bytes()
        fake = self.root / "bin/textutil"
        fake.write_text("""#!/bin/bash
if [ -f "$ARCHIV" ]; then
    sed 's/Ergebnis/Defekt/' "$ARCHIV" > "$ARCHIV.tmp"
    mv "$ARCHIV.tmp" "$ARCHIV"
    sed 's/Ergebnis/Defekt/' | /usr/bin/textutil "$@"
else
    exec /usr/bin/textutil "$@"
fi
""")
        fake.chmod(0o755)
        lauf = self.ruf("kuerzen", "--behalte", "0", "--sofort", ARCHIV=str(self.archiv))
        self.assertEqual(lauf.returncode, 3, lauf.stderr)
        self.assertIn("Defekt", self.archiv.read_text())
        self.assertEqual(self.datei.read_bytes(), vorher)
        self.assertEqual(self.ruf("pruefen").returncode, 0)

    def offen(self, text, *args):
        datei = self.root / "offen.md"
        datei.write_text(text)
        return self.ruf("antworten", "-", "--offen", str(datei), *args, stdin="Stand")

    def test_offen_alter_stand_mit_kurzem_kopf(self):
        self.neu()
        root = next(self.state.rglob("format.json")).parent
        text = "\n".join(self.text().splitlines()[:5])+"\nOffen von dir\nWann?\n>>>Userantwort: \n"
        md = text.encode()
        rtf_alt = subprocess.check_output(["textutil", "-convert", "rtf", "-format", "txt",
                                           "-stdin", "-stdout"], input=md)
        self.datei.write_bytes(rtf_alt)
        (root/"gelesen").write_bytes(rtf_alt)
        (root/"eingang.md").write_bytes(md)
        (root/"format.json").write_text(json.dumps({
            "digest": hashlib.sha256(md).hexdigest(), "gold": [4], "links": {}, "pending": "",
            "formats": {"5": {"role": "open"}, "6": {"role": "question"}, "7": {"role": "slot"}}
        }))
        self.assertEqual(self.offen("Wo?").returncode, 3)
        self.antwort("Weiter")
        self.assertIn("Offen von dir\nWann?\n>>>Userantwort: ", self.text())
        self.assertEqual(self.ruf("pruefen").returncode, 0)

    def test_offen_korrektur_und_antwort_im_selben_schritt(self):
        self.neu()
        self.assertEqual(self.offen("Test\n  Hinweis\nTermin").returncode, 0)
        self.ersetze("Hinweis", "Meine Korrektur")
        self.ersetze("Userantwort: ", "Userantwort: Fertig")
        self.assertIn("Meine Korrektur", self.ruf("lesen").stdout)
        lauf = self.offen("Termin")
        self.assertEqual(lauf.returncode, 0, lauf.stderr)
        self.assertIn("Test\nHinweis\nMeine Korrektur\n>>>Userantwort: Fertig", self.text())
        self.assertIn("Termin\n>>>Userantwort: ", self.text())

    def test_offen_doppelte_erste_zeile_und_verwaiste_folgezeile(self):
        self.neu()
        self.assertNotEqual(self.offen("## Gruppe\n  Ohne Punkt").returncode, 0)
        self.assertEqual(self.offen("Test\n  A\nTest\n  B").returncode, 0)
        self.assertEqual(self.offen("Test\n  B").returncode, 3)
        self.assertEqual(self.offen("Test\n  B", "--erledigt", "Test").returncode, 3)

    def test_erledigt_mit_gleichem_titel_vertauscht_keine_details(self):
        self.neu()
        self.assertEqual(self.offen("Test\n  A\nTest\n  B").returncode, 0)
        self.ersetze("Userantwort: ", "Userantwort: Fertig")
        self.ruf("lesen")
        vorher = self.datei.read_bytes()
        self.assertEqual(self.offen("Test\n  A").returncode, 3)
        self.assertEqual(self.datei.read_bytes(), vorher)
        self.assertEqual(self.offen("Test\n  B").returncode, 0)
        self.assertIn("Test\nB\n>>>Userantwort: ", self.text())

    def test_offen_altzustand_und_bewusstes_ersetzen(self):
        self.neu()
        self.assertEqual(self.offen("- Farbe?\n\n- Format?\n").returncode, 0)
        # Original flat state, including the Markdown bullet behind the visible one.
        meta = next(self.state.rglob("format.json"))
        info = json.loads(meta.read_text())
        self.assertEqual([info["formats"][str(i)]["role"] for i in range(7, 12)],
                         ["open", "question", "slot", "question", "slot"])
        self.assertEqual(self.text().splitlines()[7:12],
                         ["Offen von dir", "• Farbe?", ">>>Userantwort: ", "• Format?", ">>>Userantwort: "])
        self.antwort("Nachtrag")
        self.ersetze("Userantwort: ", "Userantwort: Blau")
        vorher = self.datei.read_bytes()
        self.assertEqual(self.offen("Größe?", "--erledigt", "- Form").returncode, 3)
        self.assertEqual(self.datei.read_bytes(), vorher)
        self.assertIn("Blau", self.ruf("lesen").stdout)
        self.assertEqual(self.offen("Größe?", "--erledigt", "- Form").returncode, 0)
        self.assertNotIn("Format?", self.text())
        self.assertIn("Blau", self.text())
        self.assertEqual(self.ruf("kuerzen", "--sofort", "--behalte", "0").returncode, 0)
        self.assertEqual(self.text().splitlines()[7:10], ["Offen von dir", "Größe?", ">>>Userantwort: "])
        self.assertIn("Blau", self.archiv.read_text())
        self.assertEqual(self.offen("").returncode, 3)
        self.assertEqual(self.offen("", "--erledigt", "Größe").returncode, 0)
        self.assertNotIn("Offen von dir", self.text())

    def test_offen_verlustschutz_vor_editor_und_zustandsaenderung(self):
        self.neu()
        self.assertEqual(self.offen("## Heute\nTest A\n  Grund\nTest B\nTermin").returncode, 0)
        self.calls.write_text("")
        def stand():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()
                    and p.name != "offen.md"}
        vorher = stand()
        lauf = self.offen("Termin")
        self.assertEqual(lauf.returncode, 3)
        for punkt in ("Test A", "Test B"):
            self.assertIn(punkt, lauf.stderr)
        for anfang in ("Test", "Unbekannt", ""):
            lauf = self.ruf("antworten", "-", "--erledigt", anfang, stdin="Stand")
            self.assertEqual(lauf.returncode, 3, lauf.stderr)
        self.assertEqual(stand(), vorher)
        lauf = self.ruf("antworten", "-", "--erledigt", "Test B", "--erledigt", "Test A", stdin="OK")
        self.assertEqual(lauf.returncode, 0, lauf.stderr)
        self.assertIn("Heute\nTermin\n>>>Userantwort: ", self.text())
        self.assertNotIn("Grund", self.text())

    def test_offen_abschnitte_links_zitat_und_archiv(self):
        self.neu()
        link = "https://example.org/test"
        punkte = ("## Zuerst\n**Export** testen\n  Seit gestern\n    **Grund** [Details]("+link+")\n"
                  "## Leer\n## Ohne Eile\nTermin\n  Kalender")
        lauf = self.offen(punkte)
        self.assertEqual(lauf.returncode, 0, lauf.stderr)
        oben = ("Offen von dir\nZuerst\nExport testen\nSeit gestern\nGrund Details\n>>>Userantwort: \n"
                "Ohne Eile\nTermin\nKalender\n>>>Userantwort: \n")
        self.antwort("Nachtrag")
        self.assertIn(oben, self.text())
        self.assertIn(r"\b Zuerst", self.datei.read_text())
        self.assertIn(r"\b Grund", self.datei.read_text())
        self.assertEqual(self.ruf("kompakt", "--behalte", "0").returncode, 0)
        self.assertTrue(self.text().endswith(oben+"Bisher in dieser Welle\n"))
        self.ersetze("Userantwort: ", r"Userantwort: Ja\par **Original**")
        vorher = self.datei.read_bytes()
        gelesen = self.ruf("lesen").stdout
        for wort in ("Export testen", link, "**Original**"):
            self.assertIn(wort, gelesen)
        self.antwort("Danke")
        self.assertEqual(next(self.state.rglob("vorher.rtf")).read_bytes(), vorher)
        self.assertNotIn("Zuerst", self.text())
        self.assertIn("Ohne Eile\nTermin\nKalender\n>>>Userantwort: ", self.text())
        zitat = "Export testen\nSeit gestern\nGrund Details\n>>>Userantwort: Ja\n**Original**"
        self.assertIn(zitat, self.text())
        self.assertIn(link, self.datei.read_text())
        self.assertEqual(self.ruf("kuerzen", "--behalte", "0", "--sofort").returncode, 0)
        self.assertIn(zitat, "\n".join(r.text for r in inbox_read(self.archiv.read_bytes())))
        self.assertIn(link, self.archiv.read_text())
        self.assertIn("Ohne Eile\nTermin\nKalender", self.text())
        self.assertEqual(self.ruf("pruefen").returncode, 0)

    def test_offen_detail_aendern_und_leeres_feld_erhalten(self):
        self.neu()
        self.assertEqual(self.offen("## Plan\n**Was**?\n  Alt").returncode, 0)
        self.assertEqual(self.offen("**Was**?\n  Neu").returncode, 0)
        self.ersetze("Userantwort: ", "Userantwort:")
        self.ruf("lesen")
        self.assertEqual(self.offen("").returncode, 3)
        self.antwort("Weiter")
        self.assertIn("Was?\nNeu\n>>>Userantwort: ", self.text())
        self.ersetze("Userantwort: ", r"Userantwort: \par Antwort")
        self.ruf("lesen")
        self.assertEqual(self.offen("").returncode, 0)
        self.assertIn("Was?\nNeu\nAntwort", self.text())

    def test_automatisch_auch_kurze_antworten_ohne_nutzertext(self):
        self.neu()
        for i in range(5):
            vorher = self.datei.read_bytes()
            self.antwort(f"Grüße {i}")
            self.assertEqual(next(self.state.rglob("vorher.rtf")).read_bytes(), vorher)
            if i < 3:
                self.assertFalse(self.archiv.exists())
                continue
            self.assertEqual(self.text().count("Antwort · "), 3)
            self.assertEqual([r.text for r in inbox_read(self.archiv.read_bytes())
                              if r.text.startswith("Grüße")],
                             [f"Grüße {j}" for j in reversed(range(i-2))])
        self.assertEqual(self.ruf("pruefen").returncode, 0)

    def test_kompakt_verschiebt_auch_beschaedigte_linie_und_dateiende(self):
        self.paare(1)
        linie = "─"*5 + " Größe ändern " + "─"*19
        self.ersetze(rtf("─"*24), rtf(linie))
        self.ersetze("\n}", "\n" + rtf("Fußzeile ÄÖÜ") + r"\par}")
        gelesen = self.ruf("lesen").stdout
        for text in (linie, "Fußzeile ÄÖÜ"):
            self.assertIn(text, gelesen)
        fragen = self.root / "fragen.md"
        fragen.write_text("Breite?")
        lauf = self.ruf("antworten", "-", "--offen", str(fragen), stdin="Übernommen")
        self.assertEqual(lauf.returncode, 0, lauf.stderr)
        vor_auto = next(self.state.rglob("vor-kuerzen.rtf")).read_bytes()
        ende = inbox_read(self.archiv.read_bytes())[3:]
        self.assertEqual(ende, [Paragraph("Fußzeile ÄÖÜ")])
        aktiv = inbox_read(self.datei.read_bytes())
        self.assertEqual(aktiv[-1], Paragraph("Bisher in dieser Welle"))
        self.assertEqual(aktiv[:-1] + ende + aktiv[-1:], inbox_read(vor_auto))
        self.antwort("Zwischenstand")
        self.antwort("Abschluss", WARM_HANDOFF_ARCHIVE_MINUTES="180")
        vorher = self.datei.read_bytes()
        original = inbox_read(vorher)[:-1] + ende + [Paragraph("Bisher in dieser Welle")]
        for behalten in (3, 1, 0):
            args = [] if behalten == 3 else ["--behalte", str(behalten)]
            lauf = self.ruf("kompakt", *args)
            self.assertEqual(lauf.returncode, 0, lauf.stderr)
            aktiv = inbox_read(self.datei.read_bytes())
            archiv = inbox_read(self.archiv.read_bytes())[3:]
            self.assertEqual(aktiv[2:-1] + archiv + aktiv[-1:], original[2:])
            self.assertEqual(aktiv[7:10], original[7:10])
            self.assertEqual([r.text for r in aktiv[7:10]], ["Offen von dir", "Breite?", ">>>Userantwort: "])
            self.assertEqual(self.text().count("Antwort · "), behalten)
            self.assertEqual(next(self.state.rglob("vorher.rtf")).read_bytes(), vorher)
            vorher = self.datei.read_bytes()
            self.assertEqual(archiv[-1].text, "Fußzeile ÄÖÜ")
            if behalten == 3:
                self.assertEqual(archiv[0].text, linie)
                self.assertIn(linie, self.text())
                self.assertNotIn("Ergebnis 0", self.text())
            if not behalten:
                self.assertEqual(len(aktiv), 11)
            self.assertEqual(self.ruf("pruefen").returncode, 0)
        stand = self.archiv.read_bytes()
        self.assertEqual(self.ruf("kompakt").returncode, 0)
        self.assertEqual(self.archiv.read_bytes(), stand)
        self.assertEqual(self.datei.read_bytes(), vorher)

    @patch.dict(os.environ, WARM_HANDOFF_ARCHIVE_MINUTES="0")
    def test_kompakt_text_in_der_abschliessenden_leerzeile(self):
        rows = [Paragraph("Antwort · 01.01.2026, 12:00", role="label"),
                Paragraph("Anfang", role="heading"), Paragraph("Korrektur", role="edit"),
                Paragraph("Schluss", role="list"), Paragraph("Darunter", role="edit")]
        parts = split_compact(rows, {2, 4}, 0, 1, "01.01.2026, 12:00")
        self.assertEqual(parts, (rows[:4], {2}, rows[4:], {0}))

    def test_kompakt_ignoriert_zitierte_marken_und_achtet_auf_schonfrist(self):
        rows = [Paragraph("─Abc─", role="edit"), Paragraph("Antwort · falsch", role="quote"),
                Paragraph("Antwort · 01.01.2026, 12:00", role="label"),
                Paragraph("Erste", role="reply"), Paragraph("", role="end"),
                Paragraph("Antwort · 01.01.2026, 11:30", role="label"),
                Paragraph("Zweite", role="reply"), Paragraph(""),
                Paragraph("Anhang", role="edit")]
        for minutes, cut in [("0", 5), ("30", 8), ("29", 5)]:
            with patch.dict(os.environ, WARM_HANDOFF_ARCHIVE_MINUTES=minutes):
                parts = split_compact(rows, {0, 8}, 0, 1, "01.01.2026, 12:00")
                self.assertEqual(parts, (rows[:cut], {0}, rows[cut:], {8-cut}))

    def test_lesen_ganz_unten_zeigt_nur_aenderung_mit_umgebung(self):
        self.neu()
        self.antwort("Unveraendert\n"+"Zeile\n"*500+"Ganz unten")
        self.ersetze("Ganz unten", "Korrektur unten")
        self.assertEqual(self.ruf("lesen").stdout.strip(), "Zeile\nKorrektur unten")

    def test_kuerzen_schuetzt_fremdes_archiv_und_bewahrt_korrekturen(self):
        self.paare(1)
        self.ersetze("Ergebnis 0", "Berichtigt")
        self.ruf("lesen")
        self.antwort("Zur Kenntnis genommen")
        original = self.datei.read_bytes()
        self.archiv.parent.mkdir()
        self.archiv.write_bytes(original)
        self.assertEqual(self.ruf("kuerzen", "--sofort", "--behalte", "0").returncode, 3)
        self.assertEqual(self.archiv.read_bytes(), original)
        self.assertEqual(self.datei.read_bytes(), original)
        self.archiv.rename(self.root / "fremd.rtf")
        self.assertEqual(self.ruf("kuerzen", "--behalte", "1", "--sofort").returncode, 0)
        self.assertIn("Zur Kenntnis genommen", self.text())
        self.assertNotIn("Bitte 0", self.text())
        self.assertIn("Berichtigt", self.archiv.read_text())

    def test_offen_antwort_nach_return_laesst_nur_andere_frage_oben(self):
        self.neu()
        fragen = self.root / "offen.md"
        fragen.write_text("Wie viele?\nWann?")
        lauf = self.ruf("antworten", "-", "--offen", str(fragen), stdin="Bitte prüfen")
        self.assertEqual(lauf.returncode, 0, lauf.stderr)
        self.ersetze("Userantwort: ", r"Userantwort: \par Zwei")
        self.assertIn("Zwei", self.ruf("lesen").stdout)
        self.antwort("Danke")
        self.assertEqual(self.text().splitlines()[7:10], ["Offen von dir", "Wann?", ">>>Userantwort: "])
        self.assertIn("Wie viele?\nZwei", self.text())
