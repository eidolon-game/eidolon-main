"""C7 regression and two manual-reading paths. No engine or real slots."""
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
from first_descent.riven_sequence import Mark, Sequence, dialogue
from test_chapter_four_handoff import FIXTURE, ROOT, SRC, generate


def compile_writer(folder):
    generate(folder)
    source = TESTS / "first_descent"
    fixture = (source / "noah_riven.cpp").read_text(encoding="utf-8")
    prefix, marker, _ = fixture.partition("// Proposed M gate.")
    if not marker:
        raise ValueError("review the C7 fixture from #168")
    (folder / "c7_fixture.inc").write_text(prefix, encoding="utf-8")
    exe = folder / ("writer.exe" if os.name == "nt" else "writer")
    subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-Wall", "-Wextra",
                    "-Werror", "-pedantic", "-I", folder, "-I", FIXTURE, "-I", SRC,
                    source / "riven_commit.cpp", "-o", exe], check=True)
    return exe


def accept(_):
    return True


def refuse(_):
    return False


class RivenSequence(unittest.TestCase):
    def test_sources(self):
        contract = json.loads((ROOT / "docs/studio/narrative/screenplay/first-descent-contract.json").read_bytes())
        chapter, = (c for c in contract["chapter_order"] if c["chapter"] == 3)
        self.assertEqual(chapter["scenes"][:3], ["ch_03_sc_005", "ch_03_sc_001", "ch_03_sc_006"])
        gate, = (g for g in contract["quest_events"]
                 if g["quest"] == "mq_03" and g["event"] == "riven_conversation")
        self.assertEqual(gate["scene"], "ch_03_sc_006")
        quests = json.loads((ROOT / "Data/Quests/campaign_quests.json").read_bytes())
        quest, = (q for q in quests["quests"] if q["id"] == "mq_03")
        self.assertEqual(quest["objectives"][0],
                         {"id": "step_1", "event": "riven_conversation", "required": 1})
        self.assertEqual(len(dialogue()), 14)

    def test_marks(self):
        for bad in ((False, False, ""), (3, True, ""), (7, False, ""), (6, 1, ""),
                    (9, True, "b"), (10, True, "both"), (11, True, ""), (13, True, "a")):
            with self.subTest(mark=bad), self.assertRaises(ValueError):
                Mark(*bad)

    def test_interruption_and_controls(self):
        run = Sequence()
        for action in ("toy", "arrived", "riven", "confirm"):
            self.assertEqual(run.tap(action, accept), "ignored")
        run.tap("noah", accept)
        self.assertEqual(run.press("confirm", accept), "ignored")
        self.assertEqual(run.subtitle, (5, 1))
        run.tap("confirm", refuse)
        self.assertEqual(run.subtitle, (5, 1))
        run.tap("cancel", accept)
        self.assertIsNone(run.subtitle)
        self.assertEqual(run.step, "noah")
        for mark in (Mark(5), Mark(7, True), Mark(10, True), Mark(11, True, "b")):
            for cause in (dict(reachable=False), dict(safe=False)):
                run = Sequence(mark)
                self.assertEqual(run.tap("travel_failed", accept), "ignored")
                self.assertEqual(run.step, "travel")
                run.tap("arrived", accept)
                run.tap("riven", accept)
                self.assertEqual(run.tap("a" if run.step == "choose" else "confirm",
                                         accept, **cause), "paused")
                self.assertIsNone(run.subtitle)
                self.assertEqual(run.step, "riven")
                self.assertEqual(run.tap("confirm", accept), "ignored")
                run.tap("riven", accept)
                self.assertEqual(run.subtitle, mark.line())
                self.assertEqual(run.mark, mark)

    def test_combat_boundary(self):
        run = Sequence(Mark(6))
        run.tap("arrived", accept)
        run.tap("spawn_failed", accept)
        self.assertEqual(run.step, "spawn")
        run.tap("spawned", accept)
        for action in ("spawned", "riven", "confirm", "other_actor", "exit", "aid", "a"):
            self.assertEqual(run.tap(action, accept), "ignored")
            self.assertEqual(run.step, "fight")
            self.assertIsNone(run.subtitle)
        run.tap("kael_defeated_active", accept, alive=False)
        self.assertEqual(run.mark, Mark(6))
        run.tap("arrived", accept)
        self.assertEqual(run.step, "spawn")
        run.tap("spawned", accept)
        self.assertEqual(run.tap("kael_defeated_active", refuse), "write_failed")
        self.assertEqual(run.step, "retry_victory")
        self.assertEqual(run.tap("spawned", accept), "ignored")
        self.assertEqual(run.tap("retry", accept), "saved")
        self.assertEqual(run.tap("spawned", accept), "ignored")
        self.assertEqual(run.step, "riven")
        run.tap("riven", accept)
        self.assertEqual(run.subtitle, (1, 3))

    def test_reload_boundaries(self):
        for mark in (Mark(2), Mark(4), Mark(5), Mark(6), Mark(6, True),
                     Mark(7, True), Mark(10, True), Mark(10, True, "a"), Mark(11, True, "b")):
            with self.subTest(mark=mark):
                run = Sequence(mark)
                if mark.read >= 4:
                    self.assertEqual(run.step, "travel")
                    run.tap("arrived", accept)
                if mark == Mark(6):
                    run.tap("spawned", accept)
                    run.tap("kael_defeated_active", refuse)
                    run.reload()
                    run.tap("arrived", accept)
                    self.assertEqual(run.step, "spawn")
                    continue
                run.tap("noah" if mark.read < 4 else "riven", accept)
                self.assertEqual(run.subtitle, mark.line())
                action = "b" if run.step == "choose" else "confirm"
                self.assertEqual(run.tap(action, lambda _: "false"), "write_failed")
                self.assertEqual(run.mark, mark)
                self.assertEqual(run.subtitle, mark.line())

    def test_two_choices(self):
        with tempfile.TemporaryDirectory(prefix="c7-choice-") as tmp:
            exe = compile_writer(Path(tmp))
            for branch in ("a", "b"):
                with self.subTest(branch=branch):
                    self.check_path(exe, branch)

    def check_path(self, exe, branch):
        def writer(mode):
            return subprocess.check_output([exe, mode], text=True, timeout=10).strip()

        run = Sequence()
        seen = []

        def confirm(scene, number):
            self.assertEqual(run.subtitle, (scene, number))
            seen.append(run.subtitle)
            self.assertEqual(run.tap("confirm", accept), "saved")

        run.tap("noah", accept)
        for i in range(1, 5):
            confirm(5, i)
        run.tap("arrived", accept)
        run.tap("riven", accept)
        confirm(1, 1)
        confirm(1, 2)
        run.tap("spawned", accept)
        run.tap("kael_defeated_active", accept)
        run.tap("riven", accept)
        for i in range(3, 7):
            confirm(1, i)
        self.assertEqual(run.step, "choose")
        run.tap(branch, refuse)
        self.assertEqual(run.step, "choose")
        run.tap(branch, accept)
        self.assertEqual(run.tap("b" if branch == "a" else "a", accept), "ignored")
        first = 1 if branch == "a" else 3
        confirm(6, first)
        self.assertEqual(run.subtitle, (6, first + 1))
        seen.append(run.subtitle)
        self.assertEqual(len(set(seen)), 12)

        def deny_final(mark):
            self.assertEqual(mark.read, 12)
            self.assertEqual(writer("deny"), "denied")
            return False

        self.assertEqual(run.tap("confirm", deny_final), "write_failed")
        self.assertEqual(run.subtitle, seen[-1])
        # Only pass a synthetic test mark to the other interpreter. The final
        # producer is compiled from source and uses the in-memory C7 fixture.
        child = subprocess.run([sys.executable, "-B", "-I", "-S", "-X", "utf8",
                                __file__, "--resume", exe], text=True,
                               input=json.dumps(asdict(run.mark)), capture_output=True, timeout=15)
        self.assertEqual(child.returncode, 0, child.stderr)
        result = json.loads(child.stdout)
        self.assertEqual(result["line"], list(seen[-1]))
        self.assertEqual(result["writes"], ["written"])
        self.assertEqual(result["results"], ["riven_conversation", "ignored"])
        self.assertIsNone(result["subtitle"])
        self.assertEqual(Sequence(Mark(**result["mark"])).step, "return")
        self.assertEqual(writer("reopen"), "already_spoken")


def resume(exe):
    run = Sequence(Mark(**json.load(sys.stdin)))
    writes = []

    def final(mark):
        if mark.read != 12:
            raise ValueError("unexpected write before final confirmation")
        writes.append(subprocess.check_output([exe, "commit"], text=True, timeout=10).strip())
        return writes[-1] == "written"

    run.tap("arrived", final)
    run.tap("riven", final)
    line = run.subtitle
    results = [run.tap("confirm", final) for _ in range(2)]
    print(json.dumps(dict(line=line, writes=writes, results=results,
                          subtitle=run.subtitle, mark=asdict(run.mark))))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--resume":
        resume(sys.argv[2])
    else:
        unittest.main()
