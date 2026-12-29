import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class RemoveChapterTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.chapters = Path(directory.name) / "My Book.chapters.txt"

    def remove(self, index, *options):
        tool = Path(__file__).with_name("audiobook_tool")
        return subprocess.run(
            [sys.executable, tool, "remove_chapter", self.chapters, str(index), *options],
            capture_output=True, text=True,
        )

    def test_remove_middle_chapter(self):
        self.chapters.write_text("00:00:00.000 Intro\n00:01:00.000 Break\n00:02:03.456 Story\n")
        result = self.remove(2)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.chapters.read_text(), "00:00:00.000 Intro\n00:02:03.456 Story\n")

    def test_renumber_mka_chapters(self):
        self.chapters.write_text("CHAPTER001=00:00:00.000\nCHAPTER001NAME=Intro\n"
                                 "CHAPTER002=00:02:03.456\nCHAPTER002NAME=Story\n")
        result = self.remove(1, "--format", "mka")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.chapters.read_text(), "CHAPTER001=00:02:03.456\nCHAPTER001NAME=Story\n")

    def test_invalid_index_leaves_file_untouched(self):
        original = b"00:00:00.000 Intro\n00:02:03.456 Story\n"
        for index in (0, -1, 3):
            with self.subTest(index=index):
                self.chapters.write_bytes(original)
                result = self.remove(index)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Chapter list does not contain index", result.stdout)
                self.assertEqual(self.chapters.read_bytes(), original)
