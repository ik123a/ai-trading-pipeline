from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.check_python_syntax import check_sources


class SyntaxCheckTests(unittest.TestCase):
    def test_reports_syntax_without_running_valid_files_or_printing_bad_lines(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "would_run.py").write_text("raise SystemExit('do not execute')\n")
            (root / "bad.py").write_text("example = ('do not echo'\n")
            count, results = check_sources(root, ["would_run.py", "bad.py", "README.md"])
            self.assertEqual(count, 2)
            self.assertEqual(len(results), 1)
            self.assertTrue(results[0].startswith("bad.py:1: "))
            self.assertNotIn("do not echo", results[0])

    def test_refuses_a_path_outside_the_repository(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(
                check_sources(root, ["../other.py"]),
                (1, ["../other.py: skipped unsafe source path"]),
            )


if __name__ == "__main__":
    unittest.main()
