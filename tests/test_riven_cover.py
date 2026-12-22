"""C7 point E. Feed the compiled enemy outcome into the #195 rehearsal."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
from test_chapter_four_handoff import SRC, body
from first_descent.riven_sequence import Mark, Sequence


def build(folder):
    for name in ("CoreMinimal.h", "GameFramework/Actor.h", "EidolonArenaEnemy.generated.h"):
        path = folder / name
        path.parent.mkdir(exist_ok=True)
        path.touch()
    enemy = (SRC / "EidolonArenaEnemy.cpp").read_text(encoding="utf-8")
    floor = (SRC / "EidolonAbyssFloorGameMode.cpp").read_text(encoding="utf-8")
    code = "".join(body(enemy, method, prefix="AEidolonArenaEnemy::")
                   for method in ("Configure", "Tick", "TakeDamage"))
    code += body(floor, "IsActivePlayer", prefix="AEidolonAbyssFloorGameMode::")
    # body() expects a one-line signature. Join only this parameter list.
    floor = re.sub(r"(AEidolonFirstDescentCrawler::TakeDamage\([^()]*?,)\n\s+",
                   r"\1 ", floor)
    code += body(floor, "TakeDamage", prefix="AEidolonFirstDescentCrawler::")
    (folder / "enemy.inc").write_text(code, encoding="utf-8")
    exe = folder / ("enemy.exe" if os.name == "nt" else "enemy")
    source = TESTS / "first_descent/riven_cover.cpp"
    subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-Wall", "-Wextra",
                    "-Werror", "-pedantic", "-I", folder, "-I", SRC, source, "-o", exe],
                   check=True)
    return exe


class Encounter:
    """Keep the one-shot defeat notification until the arena is safe."""

    def __init__(self, run):
        self.run = run
        self.defeated = False

    def notify(self, outcome):
        if self.run.step == "fight" and outcome == "kael_defeated_active":
            self.defeated = True

    def update(self, record, *, safe, alive=True):
        if not alive:
            self.defeated = False
            self.run.reload()
            return "reload"
        if not self.defeated or not safe:
            return "waiting"
        self.defeated = False
        return self.run.tap("kael_defeated_active", record)


class RivenCover(unittest.TestCase):
    def test_deflection_and_early_victory(self):
        with tempfile.TemporaryDirectory(prefix="c7-cover-") as tmp:
            exe = build(Path(tmp))
            for mode in ("guard", "early"):
                with self.subTest(mode=mode):
                    run = Sequence(Mark(6))
                    commits = []

                    def record(mark):
                        commits.append(mark)
                        return True

                    run.tap("arrived", record)
                    run.tap("spawned", record)
                    encounter = Encounter(run)
                    self.assertEqual(run.step, "fight")
                    self.assertIsNone(run.subtitle)
                    outcome = subprocess.check_output([exe, mode], text=True, timeout=10).strip()
                    self.assertEqual(outcome, "kael_defeated_active")
                    self.assertFalse(commits)
                    encounter.notify(outcome)
                    self.assertEqual(encounter.update(record, safe=False), "waiting")
                    self.assertEqual(run.step, "fight")
                    self.assertIsNone(run.subtitle)
                    self.assertFalse(commits)
                    if mode == "guard":
                        self.assertEqual(encounter.update(lambda _: False, safe=True), "write_failed")
                        self.assertEqual(run.step, "retry_victory")
                        self.assertEqual(run.tap("spawned", record), "ignored")
                        self.assertEqual(run.tap("retry", record), "saved")
                    else:
                        self.assertEqual(encounter.update(record, safe=True), "saved")
                    encounter.notify(outcome)
                    self.assertEqual(encounter.update(record, safe=True), "waiting")
                    self.assertEqual(run.tap("spawned", record), "ignored")
                    self.assertEqual(run.tap("kael_defeated_active", record), "ignored")
                    self.assertEqual(commits, [Mark(6, True)])
                    self.assertIsNone(run.subtitle)
                    run.tap("riven", record)
                    self.assertEqual(run.subtitle, (1, 3))

    def test_defeat_before_safe_return(self):
        run = Sequence(Mark(6))
        encounter = Encounter(run)
        run.tap("arrived", self.fail)
        run.tap("spawned", self.fail)
        encounter.notify("kael_defeated_active")
        self.assertEqual(encounter.update(self.fail, safe=False, alive=False), "reload")
        run.tap("arrived", self.fail)
        self.assertEqual(run.step, "spawn")
        run.tap("spawned", self.fail)
        self.assertEqual(encounter.update(self.fail, safe=True), "waiting")
        self.assertEqual(run.step, "fight")


if __name__ == "__main__":
    unittest.main()
