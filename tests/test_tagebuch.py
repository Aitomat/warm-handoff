"""Wave diary integration with real RTF and the inbox editor doubles."""
import subprocess

from test_zwischenrufe import Basis


class DiaryTests(Basis):
    def setUp(self):
        super().setUp()
        self.env.pop("WARM_HANDOFF_ARCHIVE_MINUTES", None)
        self.datei = self.datei.with_suffix(".rtf")
        self.notes = self.root / "Einträge.md"
        self.notes.write_text("a | läuft | Suche | Test offen\nb | entschieden | Format | RTF")
        self.neu()

    def ok(self, *args, **kwargs):
        result = self.ruf(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return result.stdout

    def text(self, path=None):
        return subprocess.check_output(["textutil", "-convert", "txt", "-stdout", path or self.datei],
                                       text=True)

    def edit(self, text):
        self.datei.write_bytes(subprocess.check_output(
            ["textutil", "-convert", "rtf", "-format", "txt", "-stdin", "-stdout"],
            input=text.encode()))

    def test_update_delete_compact_and_new_wave(self):
        self.assertTrue(self.text().endswith("Bisher in dieser Welle\n"))
        self.ok("antworten", "-", "--tagebuch", self.notes, stdin="Start")
        self.assertRegex(self.text(), r"\d\d:\d\d .*entschieden.*Format.*RTF\n.*läuft.*Suche.*Test offen\n$")
        self.notes.write_text("a | erledigt | Suche | Treffer")
        self.ok("tagebuch", self.notes)
        self.assertLess(self.text().index("Treffer"), self.text().index("Format"))
        self.assertEqual(self.text().count("Suche"), 1)
        self.edit("".join(line for line in self.text().splitlines(True) if "Treffer" not in line))
        self.ok("kompakt", "--behalte", "0")
        archive = next(self.projekt.glob("zwischenrufe-archiv/*.rtf"))
        self.assertIn("Start", self.text(archive))
        self.assertNotIn("Bisher in dieser Welle", self.text(archive))
        self.ok("tagebuch", self.notes)
        self.ok("antworten", "-", "--tagebuch", self.notes, stdin="Weiter")
        self.assertNotIn("Suche", self.text())
        self.assertEqual(self.text().count("Format"), 1)
        self.ok("pruefen")
        self.datei = self.projekt / "next.rtf"
        self.ok("neu", "Wave", "--lang", "en")
        self.assertTrue(self.text().endswith("So far in this wave\n"))
        self.ok("tagebuch", self.notes)
        self.assertIn("done", self.text())
        self.assertIn("Treffer", self.text())

    def test_compact_reading_view_preserves_open_items_and_journal(self):
        tasks = self.root / "tasks.md"
        tasks.write_text("Check export")
        for i in range(4):
            self.edit(self.text().replace(">>> ", f">>> Note {i}", 1))
            self.assertIn(f"Note {i}", self.ok("lesen"))
            self.notes.write_text(f"export | in progress | Export | Step {i}")
            self.ok("antworten", "-", "--tagebuch", self.notes, "--offen", tasks, stdin=f"Reply {i}")
        view = self.text()
        parts = ["Offen von dir", "Check export", "Note 3", "Reply 3", "Note 2", "Note 1",
                 "Bisher in dieser Welle", "Step 3"]
        positions = [view.index(part) for part in parts]
        self.assertEqual(positions, sorted(positions))
        self.assertNotIn("Note 0", view)
        self.assertNotIn("Step 2", view)
        archive = self.text(next(self.projekt.glob("zwischenrufe-archiv/*.rtf")))
        self.assertLess(archive.index("Note 0"), archive.index("Reply 0"))
        self.assertNotIn("Check export", archive)
        self.assertNotIn("Step 3", archive)
        self.ok("pruefen")

    def test_interjection_and_unsaved_input(self):
        self.ok("tagebuch", self.notes)
        before = self.datei.read_bytes()
        self.assertEqual(self.ruf("tagebuch", self.notes, GETIPPT="Noch offen",
                                  SAVE_IGNORED="1").returncode, 3)
        self.assertEqual(self.datei.read_bytes(), before)
        self.edit(self.text().replace("RTF\n", "RTF\n**Bitte prüfen**\n"))
        self.assertEqual(self.ruf("pruefen").returncode, 4)
        self.assertIn("**Bitte prüfen**", self.ok("lesen"))
        for args in [("tagebuch", self.notes), ("kompakt", "--behalte", "0")]:
            self.assertEqual(self.ruf(*args).returncode, 3)
        self.assertEqual(self.ruf("pruefen").returncode, 5)
        self.ok("antworten", "-", "--tagebuch", self.notes, stdin="Gelesen")
        self.assertIn("Dein Zwischenruf\n**Bitte prüfen**", self.text())
        self.assertEqual(self.text().count("Suche"), 1)
        self.ok("pruefen")

    def test_cleared_line_and_repeated_key(self):
        self.notes.write_text("a | läuft | Suche | Start\nA | erledigt | Suche | Fertig")
        self.ok("tagebuch", self.notes)
        self.assertEqual(self.text().count("Suche"), 1)
        self.assertNotIn("Start", self.text())
        self.edit(self.text().rsplit("\n", 2)[0] + "\n\n")
        self.ok("lesen")
        self.ok("antworten", "-", stdin="Weiter")
        self.ok("tagebuch", self.notes)
        self.assertTrue(self.text().endswith("Bisher in dieser Welle\n"))
        self.ok("pruefen")

    def test_modified_entry_survives_as_interjection(self):
        self.ok("tagebuch", self.notes)
        self.edit(self.text().replace("Test offen", "Test offen – warum?"))
        self.assertIn("warum?", self.ok("lesen"))
        self.ok("antworten", "-", "--tagebuch", self.notes, stdin="Test läuft")
        self.assertIn("Test offen – warum?", self.text())
        self.assertNotIn("Suche", self.text().split("Bisher in dieser Welle\n")[-1])
        self.ok("kompakt", "--behalte", "0")
        archive = next(self.projekt.glob("zwischenrufe-archiv/*.rtf"))
        self.assertIn("Test offen – warum?", self.text(archive))
        self.assertIn("Format", self.text())
