"""Reject ambiguous synthetic input before it can grant the last C6 receipt."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PROBE = Path(__file__).resolve().parent / "first_descent" / "veyr_resume.py"


class VeyrCommands(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="veyr-command-")
        self.addCleanup(folder.cleanup)
        self.snapshot = Path(folder.name) / "veyr-test-snapshot.json"
        scene = dict(phase="met", confirmed=["drawing", "birth_record"])
        data = dict(chapter=2, cursor=6, revision=0, revealed=False, scene=scene)
        self.original = json.dumps(data).encode()
        self.snapshot.write_bytes(self.original)

    def visit(self, actions, session=1):
        request = dict(case="last_clue", session=session, language="it", actions=actions)
        return subprocess.run([sys.executable, "-B", "-I", "-S", PROBE],
                              input=json.dumps(request), text=True, capture_output=True,
                              cwd=self.snapshot.parent, timeout=10)

    def rejected(self, actions):
        run = self.visit(actions)
        self.assertEqual(self.snapshot.read_bytes(), self.original)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("invalid fixture:", run.stderr)
        self.assertNotIn("written", run.stdout)
        self.assertFalse(self.snapshot.with_suffix(".pending").exists())

    def test_text_false_cannot_grant_clothes(self):
        self.rejected([dict(target="clothes", line=4, confirmed="false")])

    def test_only_exact_types_and_keys(self):
        for name in ("confirmed", "reachable", "deny"):
            for value in (0, 1, None, "true", "false", [], {}):
                with self.subTest(field=name, value=value):
                    self.rejected([{"target": "clothes", name: value}])
        for fields in ({"line": 4.0}, {"line": False}, {"line": "4"},
                       {"target": None}, {"target": 4}, {"confirmd": False}):
            with self.subTest(fields=fields):
                self.rejected([{"target": "clothes", **fields}])

    def test_validate_whole_request_before_first_write(self):
        self.rejected([dict(target="clothes"), dict(target="drawing", confirmed=1)])

    def test_retry_after_rejection(self):
        self.rejected([dict(target="clothes", confirmed="false")])
        run = self.visit([dict(target="clothes", confirmed=False),
                          dict(target="clothes", reachable=True, confirmed=True, deny=False, line=4)], 2)
        self.assertEqual(run.returncode, 0, run.stderr)
        loaded, ignored, saved = map(json.loads, run.stdout.splitlines())
        self.assertEqual((loaded["result"], loaded["remaining"]), ("loaded", ["clothes"]))
        self.assertEqual((ignored["result"], ignored["after"]), ("ignored", loaded["after"]))
        self.assertEqual((saved["result"], saved["phase"]), ("written", "answer"))
        self.assertEqual(sorted(json.loads(self.snapshot.read_bytes())["scene"]["confirmed"]),
                         ["birth_record", "clothes", "drawing"])


if __name__ == "__main__":
    unittest.main()
