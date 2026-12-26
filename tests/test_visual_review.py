"""Checks the marked pictures, the review film and its time list with the drawn example."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FILM = ROOT / "scripts/review-video.sh"
MARK = ROOT / "scripts/mark-image.swift"
EXAMPLE = ROOT / "examples/visual-review"


def run(*command):
    return subprocess.run([str(part) for part in command], capture_output=True, text=True)


class SurfaceTests(unittest.TestCase):
    def test_help_and_wrong_calls(self):
        shown = run("bash", FILM, "--help")
        self.assertEqual(shown.returncode, 0)
        for text in ("LIST.json", "EN ", "DE ", "ffmpeg"):
            self.assertIn(text, shown.stdout)
        self.assertEqual(run("bash", FILM).returncode, 2)
        self.assertEqual(run("bash", FILM, EXAMPLE / "list.json", "film.mov").returncode, 2)

    def test_existing_film_or_time_list_is_never_overwritten(self):
        for name in ("a.mp4", "a.json"):
            with tempfile.TemporaryDirectory() as directory:
                (Path(directory) / name).write_text("keep")
                result = run("bash", FILM, EXAMPLE / "list.json", Path(directory) / "a.mp4")
                self.assertEqual(result.returncode, 1)
                self.assertEqual((Path(directory) / name).read_text(), "keep")

    def test_example_lists_match_and_sources_exist(self):
        english, german = (json.loads((EXAMPLE / name).read_text(encoding="utf-8"))
                           for name in ("list.json", "list.de.json"))
        self.assertEqual([(i["file"], i["boxes"]) for i in english["images"]],
                         [(i["file"], i["boxes"]) for i in german["images"]])
        for item in english["images"]:
            self.assertTrue((EXAMPLE / "source" / item["file"]).is_file())

    def test_example_files_stay_small(self):
        for path in EXAMPLE.glob("**/*.png"):
            if path.parent.name not in ("marked", "markiert"):
                self.assertLess(path.stat().st_size, 200_000, path)

    def test_new_files_hold_no_private_paths(self):
        for path in (FILM, MARK, *EXAMPLE.glob("*.json"), *EXAMPLE.glob("*.swift")):
            self.assertIsNone(re.search(r"/Users/|/home/", path.read_text(encoding="utf-8")), path)


@unittest.skipUnless(sys.platform == "darwin" and shutil.which("swiftc"), "needs macOS and swiftc")
class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="visual-review-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        cls.tool = cls.root / "mark-image"
        built = run("swiftc", MARK, "-o", cls.tool)
        assert built.returncode == 0, built.stderr

    def write_list(self, name, **changes):
        item = {"file": "window-button-cut-off.png", "text": "button", "boxes": [[530, 205, 110, 54]], "output": "01.png"}
        item.update(changes.pop("item", {}))
        data = {"source": str(EXAMPLE / "source"), "output": name, "images": [item], **changes}
        path = self.root / f"{name}.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_invalid_lists_stop_before_anything_is_written(self):
        cases = {
            "outside": {"item": {"boxes": [[600, 205, 110, 54]]}},
            "nobox": {"item": {"boxes": []}},
            "missing": {"item": {"file": "missing.png"}},
            "folder": {"item": {"output": "../01.png"}},
            "long": {"item": {"text": "word " * 200}},
            "badcolor": {"color": "pink"},
            "badfont": {"font": "No Such Font 123"},
            "language": {"language": "xx"},
        }
        for name, changes in cases.items():
            with self.subTest(name):
                result = run(self.tool, self.write_list(name, **changes))
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("Error:", result.stderr)
                self.assertFalse((self.root / name).exists())

    def test_original_is_never_overwritten(self):
        folder = self.root / "originals"
        folder.mkdir()
        original = folder / "a.png"
        shutil.copy2(EXAMPLE / "source/window-button-cut-off.png", original)
        before = original.read_bytes()
        path = self.write_list("same", source=str(folder), output=str(folder), item={"file": "a.png", "output": "a.png"})
        self.assertEqual(run(self.tool, path).returncode, 1)
        self.assertEqual(original.read_bytes(), before)

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_chosen_color_appears(self):
        path = self.write_list("green", color="#00FF00", prefix="", font="Helvetica")
        self.assertEqual(run(self.tool, path).returncode, 0)
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(self.root / "green/01.png"),
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        pixels = [raw[i:i + 3] for i in range(0, len(raw), 3)]
        self.assertGreater(pixels.count(b"\x00\xff\x00"), 1000)
        self.assertEqual(pixels.count(b"\xff\x14\x93"), 0)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs ffmpeg")
    def test_film_pictures_and_time_list_belong_together(self):
        data = json.loads((EXAMPLE / "list.json").read_text(encoding="utf-8"))
        data.update(source=str(EXAMPLE / "source"), output="marked")
        path = self.root / "film-list.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        film = self.root / "film.mp4"
        result = run("bash", FILM, path, film, "--title", "Own title")
        self.assertEqual(result.returncode, 0, result.stderr)
        times = json.loads((self.root / "film.json").read_text(encoding="utf-8"))
        self.assertEqual(times["title"], "Own title")
        self.assertEqual([t["number"] for t in times["tests"]], [1, 2, 3])
        self.assertEqual([(t["start"], t["end"]) for t in times["tests"]], [(3, 8), (8, 13), (13, 20.5)])
        for test in times["tests"]:
            self.assertTrue((self.root / "marked" / test["image"]).is_file())
        probe = run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", film)
        self.assertAlmostEqual(float(probe.stdout), times["duration"], delta=0.05)


if __name__ == "__main__":
    unittest.main()
