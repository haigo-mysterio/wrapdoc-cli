import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from wrapdoc.wrap import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = self.root / "presets.db"

    def run_cli(self, argv):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(argv)
        return code, buffer.getvalue()

    def test_wraps_file_to_stdout(self):
        doc = self.root / "notes.md"
        doc.write_text("alpha beta gamma delta\n", encoding="utf-8")
        code, out = self.run_cli([str(doc), "-w", "11", "--db", str(self.db)])
        self.assertEqual(code, 0)
        self.assertEqual(out, "alpha beta\ngamma delta\n")

    def test_saves_and_reuses_preset(self):
        code, _ = self.run_cli(
            ["--save-preset", "notes", "-w", "12", "--db", str(self.db)]
        )
        self.assertEqual(code, 0)
        doc = self.root / "notes.md"
        doc.write_text("alpha beta gamma delta\n", encoding="utf-8")
        code, out = self.run_cli([str(doc), "--preset", "notes", "--db", str(self.db)])
        self.assertEqual(code, 0)
        self.assertEqual(out, "alpha beta\ngamma delta\n")

    def test_unknown_preset_exits_two(self):
        code, _ = self.run_cli(["--preset", "missing", "--db", str(self.db)])
        self.assertEqual(code, 2)

    def test_in_place_rewrites_file(self):
        doc = self.root / "notes.md"
        doc.write_text("alpha beta gamma delta\n", encoding="utf-8")
        code, out = self.run_cli([str(doc), "-i", "-w", "11", "--db", str(self.db)])
        self.assertEqual(code, 0)
        self.assertEqual(out, "")
        self.assertEqual(doc.read_text(encoding="utf-8"), "alpha beta\ngamma delta\n")


if __name__ == "__main__":
    unittest.main()
