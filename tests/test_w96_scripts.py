"""W96: RTF-Lesbarkeit ohne echte Editoraufrufe."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class W96RenderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='w96-render-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def render(self, markdown):
        source, output = self.root / 'input.md', self.root / 'answer.rtf'
        source.write_text(markdown, encoding='utf-8')
        result = subprocess.run([str(ROOT / 'scripts/handoff-rtf.sh'), str(source), str(output)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        text = subprocess.check_output(['textutil', '-convert', 'txt', '-stdout', str(output)], text=True)
        return output.read_text(), text

    def test_agenten_fettdruck_wird_gesetzt(self):
        data, text = self.render('Vorher **Wichtig** danach.\n')
        self.assertEqual(text.strip(), 'Vorher Wichtig danach.')
        self.assertIn(r'{\b Wichtig}', data)

    def test_linklabel_ist_keine_zweite_linkquelle(self):
        label = self.root / 'beleg.md'
        label.write_text('Beleg')
        data, text = self.render(f'[**{label}**](https://example.com/check)')
        self.assertIn(str(label), text)
        self.assertEqual(data.count('HYPERLINK'), 1)

    def test_fettdruck_in_linkbeschriftung_bleibt_klickbar(self):
        data, text = self.render('**[Prüfung](https://example.com/check)**\n')
        self.assertEqual(text.strip(), 'Prüfung')
        self.assertIn('HYPERLINK "https://example.com/check"', data)
        self.assertIn(r'{\b ', data)

    def test_tabellen_werden_als_beschriftete_zeilen_lesbar(self):
        data, text = self.render('| Thema | Status |\n| :--- | ---: |\n| C | **fertig** |\n| D | offen |\n')
        self.assertEqual(text.strip(), 'Thema · Status\nThema: C; Status: fertig\nThema: D; Status: offen')
        self.assertNotIn('|', text)
        self.assertNotIn('---', text)
        self.assertIn(r'{\b fertig}', data)

    def test_originale_antworten_und_code_bleiben_woertlich(self):
        original = '**Wörtlich** | kein Umbau |'
        data, text = self.render('<!-- user-original:start -->\n'+original+
                                 '\n<!-- user-original:end -->\n```\n**Code**\n```\n>>> **Antwort**\n')
        self.assertIn(original, text)
        self.assertIn('**Code**', text)
        self.assertIn('>>> **Antwort**', text)
        self.assertIn(r'\fs36\cb1\cbpat1', data)

    def test_tabellenzellen_mit_pipes_code_und_links(self):
        data, text = self.render('| Thema | Beleg |\n| --- | --- |\n'
                                 '| A \\| B | `x|y` und [Link](https://example.com/check) |\n')
        self.assertIn('Thema: A | B; Beleg: x|y und Link', text)
        self.assertIn('HYPERLINK "https://example.com/check"', data)

    def test_inline_code_und_maskierter_fettdruck_bleiben_woertlich(self):
        _, text = self.render('`**Code**` und \\**kein Fett**')
        self.assertIn('**Code**', text)
        self.assertIn('**kein Fett**', text)

    def test_antwort_mit_inline_code_und_markdownlink_bleibt_woertlich(self):
        original = '>>>Userantwort: **Wichtig** `Code` [Link](https://example.com/check)'
        data, text = self.render(original)
        self.assertEqual(text.strip(), original)
        self.assertIn('HYPERLINK "https://example.com/check"', data)

    def test_tabellensyntax_in_antwortfortsetzung_bleibt_woertlich(self):
        markdown = '>>>Userantwort:\n| A | B |\n| --- | --- |\n| x | y |\n'
        _, text = self.render(markdown)
        self.assertEqual(text.rstrip('\n'), markdown.rstrip('\n'))


if __name__ == '__main__':
    unittest.main()
