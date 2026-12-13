import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from evolve import HERE, RULE, acceptable, demonstrate, learn, read


class ChangeTests(unittest.TestCase):
    def test_correction_alone_loses_a_device(self):
        c = read(HERE / "cases.json")
        old = read(HERE / RULE)
        a = learn([c["retry"]])
        b = learn([c["retry"], c["tablet"]])
        checks = [c[k] for k in ("tablet", "guess", "holdout")]
        self.assertFalse(acceptable(old, a, c["retry"], checks))
        self.assertTrue(acceptable(old, b, c["retry"], checks))
        self.assertFalse(acceptable(old, b, c["retry"], [dict(c["holdout"], expected=[])]))
        self.assertFalse(acceptable(b, b, c["retry"], checks))

    def test_switch_and_rollback(self):
        for approved in [False, True]:
            output = io.StringIO()
            with TemporaryDirectory() as work, redirect_stdout(output):
                root = Path(work)
                demonstrate(root, approved)
                self.assertEqual((root / "active").read_text(), "v1")
                self.assertEqual((root / "v1" / RULE).read_bytes(), (HERE / RULE).read_bytes())
                self.assertEqual((root / "v2").exists(), approved)
            lines = output.getvalue().splitlines()
            self.assertEqual("active = v2 | next = Safari" in lines, approved)
            self.assertEqual(lines[-1], "active = v1 | next = Chrome, Safari")
