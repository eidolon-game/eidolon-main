"""Challenge the actual first-read boundary of the portable C6 rehearsal."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "first_descent"))
import rehearse_sequence as seq


ITEMS = ["birth_record", "clothes", "drawing"]
IDS = [(4, i) for i in range(1, 10)] + [(7, i) for i in range(1, 7)]


def replay(changes):
    def worker(*args, **kwargs):
        request = json.loads(kwargs["input"])
        first = request["session"] == 1
        items = [] if first else ITEMS.copy()

        def receipt(target, result, phase, before):
            remaining = sorted(set(ITEMS) - set(items)) if phase == "inspect" else []
            return dict(case=request["case"], session=request["session"],
                        language=request["language"], target=target, result=result,
                        phase=phase, before=before, after=items.copy(), remaining=remaining,
                        chapter=2, cursor=6, revision=0)

        loaded = receipt(None, "loaded", "door" if first else "answer", items.copy())
        if not first:
            loaded.update(changes)
        rows = [loaded]
        for action in request["actions"]:
            target = action["target"]
            before = items.copy()
            if target in ITEMS:
                items = sorted(items + [target])
            phase = "meeting" if target == "door" else "answer" if len(items) == 3 else "inspect"
            rows.append(receipt(target, "written", phase, before))
        return subprocess.CompletedProcess(args, 0, "\n".join(map(json.dumps, rows)), "")

    with patch.object(seq.subprocess, "run", worker):
        return seq.home(None, None, "it", IDS, "JKL")


class JointResume(unittest.TestCase):
    def test_revision_changed_before_answer(self):
        with self.assertRaisesRegex(ValueError, "C6"):
            replay({"revision": 1})

    def test_first_read_matches_the_completed_scene(self):
        self.assertEqual(replay({}), ITEMS)
        for key, value in (("chapter", 3), ("cursor", 7), ("revision", False),
                           ("case", "other"), ("session", 1), ("language", "en"),
                           ("target", "drawing"), ("result", "written"), ("phase", "inspect"),
                           ("before", ITEMS[:-1]), ("after", ITEMS[:-1]), ("remaining", ["drawing"])):
            with self.subTest(field=key):
                with self.assertRaises(ValueError):
                    replay({key: value})


if __name__ == "__main__":
    unittest.main()
