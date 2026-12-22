"""C7 input edges across interruptions. Simulated presses, no engine hooks."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first_descent.riven_sequence import Mark, Sequence


class RivenRelease(unittest.TestCase):
    def talking(self, mark):
        run = Sequence(mark)
        run.tap("arrived", self.fail)
        run.tap("riven", self.fail)
        run.press("release", self.fail)
        return run

    def test_require_new_press(self):
        for mark in (Mark(5), Mark(6, True), Mark(10, True), Mark(11, True, "b")):
            for action, context in (("confirm", {"safe": False}), ("riven", {"reachable": False}),
                                    ("cancel", {}), ("a", {"safe": False, "reachable": False})):
                with self.subTest(mark=mark, action=action):
                    run = self.talking(mark)
                    self.assertEqual(run.press(action, self.fail, **context), "paused")
                    self.assertIsNone(run.subtitle)
                    for _ in range(2):
                        self.assertEqual(run.press("riven", self.fail), "ignored")
                        self.assertEqual(run.step, "riven")
                    self.assertEqual(run.mark, mark)
                    self.assertEqual(run.tap("riven", self.fail), "talk")
                    self.assertEqual(run.subtitle, mark.line())
                    if not mark.choice and mark.read == 10:
                        self.assertEqual(run.step, "choose")

    def test_release_while_away(self):
        for cause in (dict(reachable=False), dict(safe=False)):
            with self.subTest(cause=cause):
                run = self.talking(Mark(5))
                run.press("confirm", self.fail, **cause)
                run.press("release", self.fail, **cause)
                self.assertIsNone(run.subtitle)
                self.assertEqual(run.press("riven", self.fail), "talk")
                self.assertEqual(run.subtitle, (1, 2))

    def test_one_confirmation_per_press(self):
        run = self.talking(Mark(5))
        saved = []

        def write(mark):
            saved.append(mark)
            return True

        run.press("confirm", write, safe=False)
        self.assertEqual(run.press("riven", write), "ignored")
        run.tap("riven", write)
        self.assertEqual(run.press("confirm", write), "ignored")
        self.assertEqual(run.subtitle, (1, 2))
        self.assertEqual(run.tap("confirm", write), "saved")
        run.tap("spawned", write)
        self.assertEqual(run.step, "fight")
        self.assertIsNone(run.subtitle)
        self.assertEqual(run.tap("confirm", write, safe=False), "paused")
        self.assertEqual(run.tap("kael_defeated_active", write), "saved")
        self.assertEqual(run.press("riven", write), "ignored")
        run.tap("riven", write)
        self.assertEqual(run.subtitle, (1, 3))
        self.assertEqual(saved, [Mark(6), Mark(6, True)])


if __name__ == "__main__":
    unittest.main()
