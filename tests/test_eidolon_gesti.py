"""Casi sintetici del lettore dei gesti, senza avviare il motore."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "Tools/Win64"
SPEC = importlib.util.spec_from_file_location("gesti", TOOLS / "Gesti.py")
GESTI = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GESTI)
PROFILE, RUN, PID = "AB" * 16, "CD" * 16, 123


def synthetic(route="Minuto"):
    identity = f"profile={PROFILE} run={RUN} pid={PID}"
    lines = [f"EIDOLON_QA event=start {identity} ticks=1",
             "PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 t=0.1"]
    minute = route == "Minuto"
    if minute:
        lines.append("EIDOLON_MINUTE event=entry t=0.0 x=100.00 y=500.00 id=17")
    stop = 660 if minute else 200
    for i in range(15, stop + 1):
        t = i / 10
        jump = 20 <= i < 27
        dodge = 32 <= i < 35
        z = 98 + (100 - 10 * (i - 23) ** 2 if jump else 0)
        x = 1100 + min(500, max(0, i - 70) * 5)
        step = 73 <= i <= 169
        dx = 0 if not step else i % 4
        clip = "A_Kael_Walk" if step else "A_Kael_Idle"
        row = dict(frame=i, t=t, wall=t, id=17, p=[x, 500, z],
                   v=[750 if dodge else 0, 0, 300 if jump else 0], half=96,
                   eye=[x - 350, 545, z + 60], fov=90, yaw=0, pitch=0, ground=int(not jump),
                   dodge=int(dodge), support=int(not jump), floor_z=0, above=1, roof_z=300,
                   clip=clip, pos=(i % 10) / 10, left=[x + dx, 480, z - 92],
                   right=[x - dx, 520, z - 92], hips=[x, 500, z], hand=[x, 450, z + 15])
        lines.append("PD_POSE " + json.dumps(row))
        if i == 15:
            lines.append("PD_STEP chapter=1 cursor=0 t=1.5000")
        if i == 20:
            lines.append("PD_JUMP t=2.0000 vz=300.00 gravity=-980.00")
        if i == 27:
            lines.append("PD_LAND t=2.7000 x=120.00 z=98.00")
        if i == 32:
            lines.append("PD_DODGE t=3.2000 x=400.00 v=750.00")
        if 40 <= i <= 190:
            sample = dict(frame=i, t=(i - 40) / 10, x=x, y=500, z=z, cx=x - 350, cy=545,
                          cz=z + 60, clip=clip, pos=row["pos"], fov=90)
            lines.append("EIDOLON_MOV15 " + json.dumps(sample))
        if i == 590:
            lines.append("PD_INPUT key=LeftMouseButton t=59.0000")
    lines += [f"EIDOLON_WIN route={route} result=PASS reason=input_path elapsed={stop / 10} requests=3",
              f"EIDOLON_QA event=stop {identity} ticks=2"]
    return "\n".join(f"[test] LogTemp: Display: {v}" for v in lines)


def measure(log, route="Minuto"):
    return GESTI.measure(log, PROFILE, RUN, PID, route)


def edit(log, index, **values):
    marker = "PD_POSE "
    lines = log.splitlines()
    for i, line in enumerate(lines):
        if marker not in line:
            continue
        row = json.loads(line.split(marker)[1])
        if row["frame"] == index:
            row.update(values)
            lines[i] = line.split(marker)[0] + marker + json.dumps(row)
            return "\n".join(lines)
    raise AssertionError(index)


class TestMeasures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.log = synthetic()
        cls.walk = synthetic("Movimento")

    def test_minute(self):
        report = measure(self.log)
        self.assertEqual(report["altezza_cm"], 100)
        self.assertEqual(report["spazio_sopra_capsula_cm"]["minimo"], {"frame": 23, "cm": 6})
        self.assertEqual(report["volo"], [20, 26])
        self.assertEqual(report["schivata"]["frame"], 32)
        self.assertEqual(report["comandi_attacco"][0]["frame"], 590)
        self.assertEqual(report["cammino"]["marcia"]["frame"], [90, 129])
        foot = report["cammino"]["fermo"]["piede_dx"]
        self.assertEqual(foot["scarto_xy_da_inizio_fase"]["cm"], 0)
        self.assertEqual(foot["quota_sul_piano"]["minimo"]["cm"], 6)
        self.assertIn("NON VERIFICATI", report["limiti"])

    def test_motion_phase_and_no_ceiling(self):
        report = measure(self.walk.replace('"above": 1', '"above": 0'), "Movimento")
        self.assertEqual(report["comandi_attacco"], [])
        self.assertIsNone(report["spazio_sopra_capsula_cm"])
        self.assertEqual(report["raggi_con_riscontro"], 0)

    def test_multiple_or_foreign_process(self):
        for log in (self.log + "\n" + self.log, self.log.replace("pid=123", "pid=456"),
                    self.log.replace(RUN, PROFILE, 1), self.walk,
                    self.log.replace("AbyssFloor001", "ValdrisPrologue"),
                    self.log.replace("id=17", "id=99")):
            with self.assertRaises(ValueError):
                measure(log)

    def test_missing_and_duplicate(self):
        lines = self.walk.splitlines()
        for bad in (lines[:12] + lines[13:], lines + [lines[5]], lines[:8] + lines[7:],
                    lines[:-2], lines[:2] + lines[3:], lines[:-3] + lines[-2:]):
            with self.assertRaises(ValueError):
                measure("\n".join(bad), "Movimento")

    def test_missing_joint_or_nonfinite(self):
        for changes in (dict(left=None), dict(hips=[1, 2]), dict(hand=[1, False, 3]),
                        dict(p=[0, 0, float("inf")]), dict(fov=float("nan")), dict(id=19),
                        dict(clip="None"), dict(above=2)):
            with self.assertRaises(ValueError):
                measure(edit(self.walk, 100, **changes), "Movimento")

    def test_invalid_flight_or_dodge(self):
        for number, bad in ((20, dict(v=[0, 0, 0])), (24, dict(ground=1)), (25, dict(support=1)),
                            (27, dict(ground=0, support=0)), (32, dict(dodge=0)), (32, dict(v=[120, 0, 0]))):
            with self.assertRaises(ValueError):
                measure(edit(self.walk, number, **bad), "Movimento")

    def test_cannot_mix_motion(self):
        for bad in (dict(p=[1337, 500, 98]), dict(eye=[901, 545, 158]), dict(pos=.1),
                    dict(clip="A_Kael_Idle"), dict(t=10.05), dict(support=0)):
            with self.assertRaises(ValueError):
                measure(edit(self.walk, 100, **bad), "Movimento")

    def test_temporal_order(self):
        for bad in (dict(t=9.9), dict(wall=9.9), dict(frame=90)):
            with self.assertRaises(ValueError):
                measure(edit(self.walk, 100, **bad), "Movimento")

    def test_reports_slow_frame(self):
        def slow(line):
            if "PD_POSE " not in line:
                return line
            prefix, payload = line.split("PD_POSE ")
            row = json.loads(payload)
            if row["frame"] >= 199:
                row["wall"] += .5
            return prefix + "PD_POSE " + json.dumps(row)
        report = measure("\n".join(map(slow, self.walk.splitlines())), "Movimento")
        self.assertEqual(report["interruzioni"], [dict(frame=199, gioco_s=.1, reale_s=.6)])

    def test_reader_join(self):
        for log in (self.log.replace("t=59.0000", "t=10.0000"), self.log.replace("t=59.0000", "t=59.0010"),
                    self.log.replace("PD_INPUT key=LeftMouseButton", "PD_INPUT key=Q")):
            with self.assertRaises(ValueError):
                measure(log)
        self.assertEqual(measure(self.log.replace("LeftMouseButton", "Gamepad_RightShoulder"))[
            "comandi_attacco"][0]["frame"], 590)

    def test_opt_in_and_no_gameplay_changes(self):
        driver = (ROOT / "Source/Eidolon/Private/WindowsQA/PrimaDiscesaQA.cpp").read_text(encoding="utf-8")
        self.assertIn("if (bMeasures && bMinute)", driver)
        body = driver.split("static void MeasurePose(", 1)[1].split("struct FRun", 1)[0]
        self.assertIn("PD_POSE", body)
        self.assertNotRegex(body, r"\b(?:PlayAnimation|Set\w*|Inject\w*|Teleport\w*|Request\w*)\(")
        session = (TOOLS / "Sessione.ps1").read_text(encoding="utf-8")
        self.assertIn("if ($Rilievi) { $options += '-EidolonRilievi' }", session)
        self.assertIn("$live.esecuzione,[string]$proc.pid,$Route", session)
        for script in ("PrimaDiscesa.ps1", "VerificaPreview.ps1"):
            text = (TOOLS / script).read_text(encoding="utf-8")
            self.assertIn("-Rilievi:$Rilievi", text)
            self.assertIn("$Percorso -notin 'Minuto','Movimento'", text)


if __name__ == "__main__":
    unittest.main()
