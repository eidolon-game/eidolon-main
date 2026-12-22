"""New-process checks for the proposed C6 scene. Use --trace for L, J, failed K."""
from itertools import permutations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PROBE = Path(__file__).resolve().parent / "first_descent" / "veyr_resume.py"
C6 = dict(chapter=2, cursor=6, revision=0, revealed=False)
C7 = dict(chapter=3, cursor=7, revision=1, revealed=True)
J, K, L = "drawing", "clothes", "birth_record"
ITEMS = {J, K, L}
TRACE = __name__ == "__main__" and "--trace" in sys.argv


def act(target, **kw):
    return {"target": target, **kw}


class VeyrResume(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="eidolon-veyr-")
        self.addCleanup(tmp.cleanup)
        self.snapshot = Path(tmp.name) / "veyr-test-snapshot.json"
        self.session = 0
        self.seed(C6)

    def seed(self, state):
        self.snapshot.write_bytes(json.dumps(state).encode())

    def visit(self, *actions, lang="it", invalid=False):
        self.session += 1
        request = dict(case=self._testMethodName, session=self.session, language=lang,
                       actions=[act(a) if isinstance(a, str) else a for a in actions])
        original = self.snapshot.read_bytes()
        run = subprocess.run([sys.executable, "-I", "-B", PROBE], cwd=self.snapshot.parent,
                             input=json.dumps(request), text=True, capture_output=True, timeout=10)
        if invalid:
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("invalid fixture:", run.stderr)
            self.assertEqual(run.stdout, "")
            self.assertEqual(self.snapshot.read_bytes(), original)
            return
        self.assertEqual(run.returncode, 0, run.stderr)
        rows = [json.loads(line) for line in run.stdout.splitlines()]
        self.assertEqual(len(rows), len(actions) + 1)
        self.assertEqual(rows[0]["result"], "loaded")
        self.assertIsNone(rows[0]["target"])
        self.assertEqual(rows[0]["before"], rows[0]["after"])
        self.assertEqual([r["target"] for r in rows[1:]], [a["target"] for a in request["actions"]])
        for i, row in enumerate(rows):
            self.assertEqual((row["case"], row["session"], row["language"]),
                             (request["case"], self.session, lang))
            if i:
                self.assertEqual(row["before"], rows[i-1]["after"])
                if row["result"] != "written":
                    self.assertEqual(row["after"], row["before"])
                    self.assertEqual(row["phase"], rows[i-1]["phase"])
            checkpoint = C7 if row["phase"] == "meet_riven" else C6
            for field in ("chapter", "cursor", "revision"):
                self.assertEqual(row[field], checkpoint[field])
        if all(r["result"] != "written" for r in rows):
            self.assertEqual(self.snapshot.read_bytes(), original)
        if TRACE and self._testMethodName == "test_interrupted_clothes":
            print(run.stdout, end="")
        return rows

    def test_interrupted_clothes(self):
        rows = self.visit("door", "meeting", L, J, act(K, line=3), act(K, deny=True))
        self.assertEqual([r["result"] for r in rows[1:]], ["written"] * 4 + ["ignored", "write_failed"])
        self.assertEqual(rows[-1]["after"], sorted([L, J]))
        loaded, reread, saved = self.visit(L, K, lang="en")
        self.assertEqual(loaded["remaining"], [K])
        self.assertEqual(loaded["after"], rows[-1]["after"])
        self.assertEqual(reread["result"], "ignored")
        self.assertEqual((saved["result"], saved["phase"]), ("written", "answer"))
        self.assertEqual(self.visit()[0]["phase"], "answer")

    def test_every_prefix(self):
        for order in permutations((J, K, L)):
            with self.subTest(order=order):
                self.seed(C6)
                rows = self.visit("door", "meeting")
                self.assertEqual([r["phase"] for r in rows], ["door", "meeting", "inspect"])
                for index, item in enumerate(order):
                    before, after = set(order[:index]), set(order[:index + 1])
                    bad = [act(item, confirmed=False), act(item, reachable=False), act(item, line=1),
                           "guild_register", "toy", "answer", "door", "meeting"]
                    rows = self.visit(*bad, act(item, deny=True))
                    self.assertEqual(rows[0]["after"], sorted(before))
                    self.assertEqual(rows[0]["remaining"], sorted(ITEMS - before))
                    self.assertEqual([r["result"] for r in rows[1:]],
                                     ["ignored"] * len(bad) + ["write_failed"])
                    loaded, saved, *replays = self.visit(item, item, item, item)
                    self.assertEqual(loaded["after"], sorted(before))
                    self.assertEqual((saved["result"], saved["after"]), ("written", sorted(after)))
                    self.assertEqual(saved["phase"], "answer" if index == 2 else "inspect")
                    self.assertEqual([r["result"] for r in replays], ["ignored"] * 3)
                loaded, *noop = self.visit("door", "meeting", J, K, L, "answer")
                self.assertEqual((loaded["phase"], loaded["after"]), ("answer", sorted(ITEMS)))
                self.assertTrue(all(r["result"] == "ignored" for r in noop))

    def test_door_and_meeting(self):
        rows = self.visit("meeting", J, act("door", deny=True))
        self.assertEqual([r["result"] for r in rows], ["loaded", "ignored", "ignored", "write_failed"])
        self.assertEqual(self.visit("door")[0]["phase"], "door")
        rows = self.visit("door", act("meeting", line=8), L, act("meeting", deny=True))
        self.assertEqual([r["phase"] for r in rows], ["meeting"] * 5)
        self.assertEqual([r["result"] for r in rows[1:]], ["ignored"] * 3 + ["write_failed"])
        restored, met = self.visit("meeting")
        self.assertEqual((restored["phase"], met["phase"]), ("meeting", "inspect"))
        self.assertEqual(self.visit()[0]["remaining"], sorted(ITEMS))

    def test_old_c7(self):
        self.seed(C7)
        rows = self.visit("door", "meeting", "toy", J, K, L, "answer")
        self.assertEqual([r["phase"] for r in rows], ["meet_riven"] * len(rows))
        self.assertTrue(all(r["result"] == "ignored" for r in rows[1:]))

    def test_disk_error_preserves_last_good_snapshot(self):
        self.visit("door", "meeting", L, J)
        # A directory blocks creation of the temporary file, even as root.
        conflict = self.snapshot.with_suffix(".pending")
        conflict.mkdir()
        loaded, failed, reread = self.visit(K, L)
        self.assertEqual(loaded["remaining"], [K])
        self.assertEqual((failed["result"], reread["result"]), ("write_failed", "ignored"))
        conflict.rmdir()
        loaded, retry = self.visit(K)
        self.assertEqual(loaded["remaining"], [K])
        self.assertEqual((retry["result"], retry["phase"]), ("written", "answer"))

    def test_inconsistent_fixture_is_never_rewritten(self):
        for data in (dict(C6, revision=1), dict(C6, revealed=True), dict(C6, cursor=5),
                     dict(C6, revision=False), dict(C7, revealed=False), dict(C6, scene=None),
                     dict(C6, scene=dict(phase="house_ready", confirmed=[J])),
                     dict(C6, scene=dict(phase="met", confirmed=[K, K])),
                     dict(C6, scene=dict(phase="met", confirmed=["guild_register"])),
                     dict(C6, scene=dict(phase="other", confirmed=[]))):
            with self.subTest(data=data):
                self.seed(data)
                self.visit("door", "meeting", J, invalid=True)


if __name__ == "__main__":
    if TRACE:
        sys.argv.remove("--trace")
    unittest.main()
