"""Synthetic event stream only. No observation of a UE session."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools/FirstDescentScene"))
from events import audit

EVENTS = """0 begin
0 equipped
1 input detail=Jump
1.01 clip_requested detail=Jump action=1
1.01 accepted detail=Jump
1.05 clip_advanced detail=Jump action=1
1.8 land
2 input detail=Dodge
2.01 clip_requested detail=Dodge action=2
2.01 accepted detail=Dodge
2.08 clip_advanced detail=Dodge action=2
60 spawn
61 windup bite=1
61.56 clip_requested detail=Hit action=3
61.56 bite bite=1 range=1 clear=1 guard=0 applied=12
61.62 clip_advanced detail=Hit action=3
64 input detail=Light
64 clip_requested detail=Light action=4
64 accepted detail=Light swing=1 action=4
64.04 clip_advanced detail=Light action=4
64.34 sword_result swing=1 contact=0 applied=0
65 input detail=Light
65 clip_requested detail=Light action=5
65 accepted detail=Light swing=2 action=5
65.04 clip_advanced detail=Light action=5
65.23 blade_contact swing=2 detail=eligible
65.23 sword_result swing=2 contact=1 applied=20
66 input detail=Light
66 accepted detail=Light swing=3 action=6
66 clip_requested detail=Light action=6
66.04 clip_advanced detail=Light action=6
66.23 blade_contact swing=3 detail=eligible
66.23 sword_result swing=3 contact=1 applied=20
67 input detail=Light
67 accepted detail=Light swing=4 action=7
67 clip_requested detail=Light action=7
67.04 clip_advanced detail=Light action=7
67.23 blade_contact swing=4 detail=eligible
67.23 sword_result swing=4 contact=1 applied=20
68 input detail=Light
68 accepted detail=Light swing=5 action=8
68 clip_requested detail=Light action=8
68.04 clip_advanced detail=Light action=8
68.23 blade_contact swing=5 detail=eligible
68.23 gate_released
68.23 sword_result swing=5 contact=1 applied=0.4
69.37 gate_open_pose
70 exit
"""
SOUNDS = "jump land dodge sword damage windup bite gate_open exit"


def rows(events=EVENTS):
    for line in events.splitlines():
        t, record = line.split(" ", 1)
        yield "LogTemp: Display: EIDOLON_SCENE t=" + t + " event=" + record
    for cue in SOUNDS.split():
        yield "EIDOLON_SCENE t=70 event=sound_spawned detail=" + cue


class Events(unittest.TestCase):
    def test_synthetic_order(self):
        self.assertEqual(audit(rows()), (4, 1, []))

    def test_missing_and_duplicate(self):
        for event in ("input detail=Jump", "accepted detail=Light", "blade_contact",
                      "clip_advanced detail=Light", "gate_open_pose", "windup", "land", "spawn", "exit"):
            with self.subTest(event=event):
                self.assertTrue(audit(x for x in rows() if "event=" + event not in x)[2])
        for bad in ("70 exit", "70 begin", "70 gate_released", "70 gate_fallback",
                    "70 clip_lost", "70 sword_result swing=2 contact=1 applied=20"):
            with self.subTest(event=bad):
                self.assertTrue(audit(rows(EVENTS + bad))[2])

    def test_false_cues(self):
        for old, new in (("range=1", "range=0"), ("applied=12", "applied=0"),
                         ("applied=0.4", "applied=20"), ("guard=0", "guard=1"), ("65.23", "65.11"), ("65.23", "65.35"),
                         ("eligible", "blocked"), ("contact=0 applied=0", "contact=0 applied=20")):
            with self.subTest(change=new):
                self.assertTrue(audit(rows(EVENTS.replace(old, new)))[2])
        self.assertTrue(audit(x for x in rows() if "sound_spawned" not in x)[2])
        self.assertTrue(audit([])[2])
        with self.assertRaises(ValueError):
            audit(rows(EVENTS.replace("applied=12", "applied=nan")))


if __name__ == "__main__":
    unittest.main()
