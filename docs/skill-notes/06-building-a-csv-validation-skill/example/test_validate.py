"""Check the command, including its diagnostics and read-only behavior."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "validate-roster/scripts/validate.py"


def run_check(path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--", str(path)],
        capture_output=True, text=True, timeout=5,
    )


class RosterTest(unittest.TestCase):
    def test_examples(self):
        reports = (HERE / "expected.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(reports), 3)
        cases = [("valid.csv", 0), ("duplicate.csv", 1), ("missing.csv", 1)]
        for (name, status), expected in zip(cases, reports):
            with self.subTest(name=name):
                path = HERE / name
                original = path.read_bytes()
                result = run_check(path)
                self.assertEqual(result.returncode, status)
                self.assertEqual(result.stdout.strip(), "" if status else expected)
                self.assertEqual(result.stderr.strip(), expected if status else "")
                self.assertEqual(path.read_bytes(), original)

    def test_variations(self):
        cases = [
            (b"\xef\xbb\xbfbranch,reader_id\r\nEast,a\r\nEast,A\r\n", 0, "records=2"),
            (b'reader_id,branch\n1,"a\nb"\n1,East\n', 1, "record 2 repeats"),
            (b"reader_id,branch\n1,East\n1,West\n", 1, "from record 1"),
            (b"reader_id,branch, branch \n", 1, "distinct"),
            (b"reader_id,,branch\n", 1, "nonempty"),
            (b"", 1, "nonempty"),
            (b"reader_id,branch\n", 1, "no data"),
            (b"reader_id,branch\n1\n", 1, "width"),
            (b"reader_id,branch\n1,East,more\n", 1, "width"),
            (b"reader_id,branch\n ,East\n", 1, "needs"),
            (b"reader_id,branch\n1, \n", 1, "needs"),
            (b'reader_id,branch\n1,"East\n', 1, "INVALID"),
            (b"\xff", 1, "INVALID"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "roster copy.csv"
            missing = run_check(path)
            self.assertEqual(missing.returncode, 2)
            self.assertIn("UNCHECKED", missing.stderr)
            for data, status, message in cases:
                with self.subTest(data=data):
                    path.write_bytes(data)
                    result = run_check(path)
                    self.assertEqual(result.returncode, status)
                    self.assertIn(message, result.stderr if status else result.stdout)
                    self.assertEqual(path.read_bytes(), data)


if __name__ == "__main__":
    unittest.main()
