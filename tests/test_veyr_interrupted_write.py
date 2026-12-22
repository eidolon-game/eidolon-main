"""Resume the C6 fixture after interruption before the final replacement."""
from contextlib import chdir
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


PROBE = Path(__file__).resolve().parent / "first_descent" / "veyr_resume.py"


class InterruptedWrite(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="veyr-interruption-")
        self.addCleanup(folder.cleanup)
        self.good = Path(folder.name) / "veyr-test-snapshot.json"
        scene = dict(phase="met", confirmed=["birth_record", "drawing"])
        payload = dict(chapter=2, cursor=6, revision=0, revealed=False, scene=scene)
        self.original = json.dumps(payload).encode()
        self.good.write_bytes(self.original)
        self.residue = self.good.with_suffix(".pending")
        self.partial = b'{"chapter":2'
        self.residue.write_bytes(self.partial)

    def visit(self, session, *actions):
        request = dict(case="interruption", session=session, language="it", actions=actions)
        run = subprocess.run([sys.executable, "-B", "-I", "-S", PROBE],
                             input=json.dumps(request), text=True, capture_output=True,
                             cwd=self.good.parent, timeout=10)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(self.residue.read_bytes(), self.partial)
        self.assertEqual(set(self.good.parent.iterdir()), {self.good, self.residue})
        return [json.loads(row) for row in run.stdout.splitlines()]

    def test_complete_clothes_on_first_retry(self):
        loaded, saved = self.visit(1, dict(target="clothes", line=4))
        self.assertEqual((loaded["result"], loaded["remaining"]), ("loaded", ["clothes"]))
        self.assertEqual((saved["result"], saved["phase"]), ("written", "answer"))
        self.assertEqual(saved["after"], ["birth_record", "clothes", "drawing"])
        saved_bytes = self.good.read_bytes()
        restored, = self.visit(2)
        self.assertEqual((restored["result"], restored["phase"]), ("loaded", "answer"))
        self.assertEqual(restored["before"], saved["after"])
        self.assertEqual((restored["chapter"], restored["cursor"], restored["revision"]), (2, 6, 0))
        self.assertEqual(self.good.read_bytes(), saved_bytes)

    def test_failed_replace_discards_only_own_file(self):
        model = runpy.run_path(str(PROBE))
        state = json.loads(self.original)
        candidate = model["propose"](state, dict(target="clothes", line=4))
        with chdir(self.good.parent), patch.object(Path, "replace", side_effect=OSError("interrupted")) as replace:
            with self.assertRaisesRegex(OSError, "interrupted"):
                model["persist"](candidate)
            replace.assert_called_once()
        self.assertEqual(self.good.read_bytes(), self.original)
        restored, = self.visit(1)
        self.assertEqual(restored["remaining"], ["clothes"])
        self.assertEqual(self.good.read_bytes(), self.original)


if __name__ == "__main__":
    unittest.main()
