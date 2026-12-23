"""Synthetic #246 records only. No inputs or traces from Windows."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools/FirstDescentScene"))
from events import audit


def visit(reset=False, fast=False, guarded=False, interrupt=False):
    lines = ["LogInit: synthetic"]
    serial = swing = bite = 0

    def scene(t, event, detail="-"):
        lines.append(f"LogTemp: Display: EIDOLON_SCENE t={t:.4f} event={event} "
                     f"detail={detail} action={serial} swing={swing} bite={bite}")

    def minute(t, event, x, who=12):
        # The minute and scene clocks have different origins.
        lines.append(f"LogTemp: Display: EIDOLON_MINUTE event={event} t={t:.4f} x={x:.2f} y=500.00 id={who}")

    def sound(t, cue):
        scene(t, "sound_spawned", cue)

    def start(t, name):
        nonlocal serial, swing
        scene(t, "input", name)
        serial += 1
        if name == "Light":
            swing += 1
        scene(t, "accepted", name)
        scene(t, "clip_requested", name)

    def strike(t, damage, cancel=False):
        start(t, "Light")
        if cancel:
            scene(t + .1, "cancel", "Light")
            sound(t + .1, "sword")
            return
        scene(t + .04, "clip_advanced", "Light")
        t += .23 if damage else .34
        if damage:
            scene(t, "blade_contact", "eligible")
        if damage == .4:
            # Synchronous callback inside ApplyDamage.
            minute(t - 2, "defeat", 1500, 19)
            sound(t, "gate_open")
            scene(t, "gate_released")
        lines.append(f"EIDOLON_SCENE t={t:.4f} event=sword_result swing={swing} "
                     f"contact={int(bool(damage))} applied={damage:.2f}")
        sound(t, "sword")
        if damage:
            sound(t, "damage")

    scene(1, "begin", "camera_B")
    for clip in ("Jump", "Dodge", "Light", "Hit"):
        scene(1, "clip_bound", clip)
    scene(1, "equipped", "Valdris02")
    minute(0, "entry", 100)
    sound(2.4, "step")
    start(3, "Jump")
    sound(3, "jump")
    minute(1, "jump", 120)
    scene(3.04, "clip_advanced", "Jump")
    minute(1.8, "land", 320)
    scene(3.8, "land")
    sound(3.8, "land")
    scene(3.9, "release", "Jump")
    start(4, "Dodge")
    sound(4, "dodge")
    minute(2, "dodge", 360)
    scene(4.04, "clip_advanced", "Dodge")
    minute(2.17, "checkpoint", 500)
    scene(4.22, "release", "Dodge")
    if reset:
        minute(15, "movement", 1100)
        minute(16, "movement_reset", 1100)
    minute(40, "movement", 1100)
    minute(55, "ready", 1600)
    strike(58, 0)
    minute(58, "spawn", 1500, 19)
    scene(60, "spawn")
    bite = 1
    scene(61, "windup")
    sound(61, "windup")
    serial += 1
    scene(61.56, "clip_requested", "Hit")
    lines.append("EIDOLON_SCENE t=61.5600 event=bite bite=1 range=1 clear=1 guard=0 applied=12.00")
    sound(61.56, "bite")
    sound(61.56, "damage")
    scene(61.62, "clip_advanced", "Hit")
    scene(62.7, "release", "Hit")
    if guarded:
        bite = 2
        scene(63, "windup")
        sound(63, "windup")
        lines.append("EIDOLON_SCENE t=63.5600 event=bite bite=2 range=1 clear=1 guard=1 applied=3.00")
        for cue in ("bite", "parry", "damage"):
            sound(63.56, cue)
    if interrupt:
        strike(64, 0, cancel=True)
    for t, damage in enumerate((20, 20, 20, .4), 65):
        strike(t, damage)
    if not fast:
        scene(69.37, "gate_open_pose")
    sound(69.15 if fast else 70, "exit")
    scene(69.15 if fast else 70, "exit")
    minute(67.15 if fast else 68, "exit", 2060)
    if fast:
        scene(69.37, "gate_open_pose")
    return "\n".join(lines)


class Events(unittest.TestCase):
    def assert_rejected(self, data, reason=None):
        problems = audit(data.splitlines())[2]
        self.assertTrue(problems)
        if reason:
            self.assertIn(reason, problems)

    def mutate(self, source, changes):
        for old, new in changes:
            with self.subTest(old=old, new=new):
                self.assertIn(old, source)
                self.assert_rejected(source.replace(old, new, 1))

    def test_synthetic_order(self):
        for options in ({}, {"fast": True}, {"reset": True}, {"guarded": True}, {"interrupt": True}):
            with self.subTest(options=options):
                self.assertEqual(audit(visit(**options).splitlines()), (4, 1, []))

    def test_complete_route(self):
        for prefix in ("EIDOLON_SCENE", "EIDOLON_MINUTE"):
            self.assert_rejected("\n".join(r for r in visit().splitlines() if prefix not in r))
        self.mutate(visit(), [
            ("event=ready t=55", "event=ready t=54"), ("x=2060", "x=2054"),
            ("x=2060.00 y=500", "x=2060.00 y=534"), ("x=1100", "x=1141"),
            ("x=100.00", "x=50.00"), ("x=1500.00", "x=1400.00"),
            ("id=19", "id=20"), ("id=12", "id=19"), ("event=defeat", "event=spawn"),
            ("event=movement ", "event=movement_reset "), ("event=entry", "event=rejected")])
        short = visit()
        # Shift the last stages on both clocks, preserving all event deltas.
        for n in range(40, 71):
            short = short.replace(f" t={n}.", f" t={n - 28}.")
        self.assert_rejected(short, "less than 60 s in room")

    def test_incomplete(self):
        for event in ("input detail=Jump", "accepted detail=Light", "clip_bound detail=Hit", "blade_contact",
                      "clip_advanced detail=Light", "gate_open_pose", "windup", "land", "spawn", "exit",
                      "release detail=Dodge", "checkpoint", "movement", "sound_spawned", "sound_spawned detail=step"):
            with self.subTest(event=event):
                self.assert_rejected("\n".join(x for x in visit().splitlines() if "event=" + event not in x))
        self.assert_rejected("")

    def test_duplicates_and_errors(self):
        for bad in ("exit", "begin", "gate_released", "gate_fallback", "clip_lost", "sound_failed",
                    "sound_spawned detail=exit", "sword_result swing=2 contact=1 applied=20"):
            with self.subTest(event=bad):
                data = visit().replace("t=70.0000 event=exit", f"t=70.0000 event={bad}\nEIDOLON_SCENE t=70.0000 event=exit")
                self.assert_rejected(data)
        self.assert_rejected(visit() + "\nEIDOLON_SCENE t=71 event=sound_spawned detail=exit")

    def test_clock_and_identity(self):
        self.mutate(visit(), [
            ("clip_requested detail=Jump action=1", "clip_requested detail=Jump action=99"),
            ("detail=Hit action=4 swing=1 bite=1", "detail=Hit action=4 swing=1 bite=8"),
            ("detail=eligible action=5", "detail=eligible action=1"),
            ("t=69.3700", "t=68.2300"), ("t=61.0000 event=sound", "t=61.0400 event=sound"),
            ("t=58.3400 event=sword", "t=58.0500 event=sword"),
            ("65.2300", "65.1100")])
        self.assert_rejected(visit().replace("65.2300", "65.3500"), "contact clock or clip")

    def test_damage_and_sound(self):
        self.mutate(visit(), [
            ("range=1", "range=0"), ("clear=1", "clear=0"), ("applied=12", "applied=0"),
            ("applied=12.00", "applied=0.10"), ("applied=0.40", "applied=20"),
            ("guard=0", "guard=1"), ("eligible", "blocked"), ("contact=0 applied=0", "contact=0 applied=20"),
            ("detail=damage", "detail=step"), ("detail=windup", "detail=damage"),
            ("detail=exit", "detail=gate_open")])
        self.mutate(visit(guarded=True), [("applied=3.00", "applied=12.00"), ("detail=parry", "detail=bite")])

    def test_measurement_and_retry(self):
        diagnostic = "EIDOLON_SCENE t=3.1100 event=camera eye=X=0 Y=5 Z=2 rot=P=-2 Y=66 R=0"
        sample = "EIDOLON_SCENE t=3.1100 event=sample frame=4 action=1 name=Jump pos=0.33 visible=1"
        data = visit().replace("EIDOLON_MINUTE event=land", diagnostic + "\n" + sample + "\nEIDOLON_MINUTE event=land")
        self.assertEqual(audit(data.splitlines()), (4, 1, []))
        # An interrupted visit cannot provide the markers for the next one.
        with self.assertRaises(ValueError):
            audit((visit() + "\n" + visit()).splitlines())

    def test_single_event_loss(self):
        # Jump or Hit can be interrupted without a natural release. Neither is
        # evidence of recovery from the dodge, which is required on this route.
        rows = visit().splitlines()
        for i, row in enumerate(rows):
            if "EIDOLON_" not in row:
                continue
            with self.subTest(row=row):
                optional = "event=release detail=Jump" in row or "event=release detail=Hit" in row
                self.assertEqual(not audit(rows[:i] + rows[i + 1:])[2], optional)

    def test_swing_before_spawn(self):
        lines = visit().splitlines()
        i = next(i for i, line in enumerate(lines) if "event=ready" in line)
        j = next(i for i, line in enumerate(lines) if "EIDOLON_MINUTE event=spawn" in line)
        # Reordering the streams must not let a miss from before Ready count.
        lines.insert(j - 1, lines.pop(i))
        self.assert_rejected("\n".join(lines), "need complete duel and pre-spawn miss")
        self.assert_rejected(visit().replace("detail=Jump action=1", "detail=Jump action=99"),
                             "missing or repeated clip action")

    def test_malformed(self):
        for old, new in (("t=58.", "t=nan"), ("applied=12.00", "applied=nan"), ("t=70.", "t=69."),
                         ("event=spawn", "event=spawn event=exit")):
            with self.subTest(old=old), self.assertRaises(ValueError):
                audit(visit().replace(old, new).splitlines())


if __name__ == "__main__":
    unittest.main()
