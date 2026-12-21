"""Replay offline del registro integrale e prove sintetiche. Non esegue Unreal."""
from dataclasses import dataclass, replace
from hashlib import sha256
from math import dist
from pathlib import Path
import os
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = Path(os.environ.get("GOLA_CAMMINATA_STORICA", ""))
LINE = re.compile(r"\[\s*([\d.]+)s\]\s+(.*)")
POS = re.compile(r"verso (.+?): sono a \((-?\d+),(-?\d+)\), mancano (\d+) m")
HIT = re.compile(r"ostacolo verso (.+) a \((-?\d+),(-?\d+)\): .*davanti: (.+)")


@dataclass(frozen=True)
class Event:
    time: float
    point: tuple
    actor: str = ""
    remaining: float = 0  # centimetri
    line: int = 0


def read_log():
    legs = []
    active = None
    for n, line in enumerate(FIXTURE.read_text(encoding="utf-8-sig").splitlines(), 1):
        if line.startswith("CAMMINATA A PIEDI"):
            continue
        time, msg = LINE.fullmatch(line).groups()
        if msg.startswith(("ARRIVATO a ", "NON ARRIVO a ")):
            active = None
            continue
        if msg.startswith(("6 tappe,", "Limite di tempo", "FINE:")):
            continue
        hit = HIT.fullmatch(msg)
        item = hit or POS.fullmatch(msg)
        if not item:
            raise ValueError(f"Riga {n} non riconosciuta")
        name, x, y, value = item.groups()
        if active is None:
            active = name
            legs.append((name, []))
        if name != active:
            raise ValueError(f"Cambio tappa senza esito alla riga {n}")
        actor = value.split(" / ")[0] if hit else ""
        left = 0 if hit else 100 * int(value)
        legs[-1][1].append(Event(float(time), (int(x), int(y)), actor, left, n))
    return legs


def replay(legs):
    # Modello indipendente. Il registro arrotonda le distanze al metro.
    alarms = []
    for name, events in legs:
        history = []
        for event in events:
            if event.actor == "?":
                continue
            history = [e for e in history if event.time - e.time <= 60]
            history.append(event)
            if not event.actor:
                continue
            for i, first in enumerate(history[:-4]):
                if first.actor != event.actor or dist(event.point, first.point) > 200:
                    continue
                samples = [e.remaining for e in history[i:] if not e.actor]
                if len(samples) < 2 or samples[0] - min(samples) >= 300:
                    continue
                contacts = [i]
                for j, candidate in enumerate(history[i+1:], i+1):
                    if candidate.actor != first.actor or dist(first.point, candidate.point) > 200:
                        continue
                    prev = contacts[-1]
                    if any(min(dist(x.point, history[prev].point), dist(x.point, candidate.point)) >= 500
                           for x in history[prev+1:j]):
                        contacts.append(j)
                if len(contacts) >= 3 and contacts[-1] == len(history)-1:
                    alarms.append((name, event.time, event.actor, [history[k].line for k in contacts]))
                    history.clear()
                    break
    return alarms


def corridor(safe):
    # Esempio piano in cm. Muro a y=0, arretramento di 240 cm, meta a y=2000.
    # safe(a,b) sostituisce le verifiche fisiche sul segmento.
    start, target = (0, -240), (0, 2000)
    sides = {1: start, -1: start}
    for steps in range(1, 26):
        for sign, point in list(sides.items()):
            edge = (steps * 80 * sign, -240)
            if not safe(point, edge):
                del sides[sign]
                continue
            sides[sign] = edge
            if steps < 3:
                continue
            end = (edge[0], 400)
            if dist(end, target) >= dist((0, 0), target):
                continue
            if all(safe((edge[0], y), (edge[0], y+80)) for y in range(-240, 400, 80)):
                return edge, end
    return None


class Ritorni(unittest.TestCase):
    @unittest.skipUnless("GOLA_CAMMINATA_STORICA" in os.environ, "Registro storico locale facoltativo")
    def test_intero_registro(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),
                         "61a51cdfbd26d5c427e5a397afc309a2621e9e63e1573527a393a2be190ecdbe")
        legs = read_log()
        self.assertEqual([sum(bool(e.actor) for e in events) for _, events in legs], [1, 3, 2, 3, 4, 15])
        self.assertEqual(sum(len(events) for _, events in legs), 65)
        self.assertEqual(replay(legs[:5]), [])
        alarms = replay(legs)
        self.assertEqual(alarms, [("di nuovo in piazza (falò)", 301.9, "StaticMeshActor_346", [49, 55, 58])])
        # Controllo ulteriore con distanza esatta dal falò ricavata da X,Y.
        name, last = legs[-1]
        exact = [e if e.actor else replace(e, remaining=dist(e.point, (0, -750))) for e in last]
        self.assertEqual(replay([(name, exact)]), alarms)
        print("6 tappe, 28 ostacoli, 37 posizioni. Allarmi:", alarms)

    def test_soglie_e_negativi(self):
        events = [Event(0, (0, 0), "muro"), Event(10, (0, 500), remaining=1500),
                  Event(20, (0, 0), "muro"), Event(30, (0, 500), remaining=1201),
                  Event(60, (200, 0), "muro")]
        self.assertEqual(len(replay([("A", events)])), 1)
        for label, idx, change in [
            ("scaduto", 4, dict(time=60.1)), ("fuori raggio", 4, dict(point=(201, 0))),
            ("fermo", 1, dict(point=(0, 499))), ("progresso", 3, dict(remaining=1200)),
            ("altro attore", 2, dict(actor="porta")), ("ignoto", 2, dict(actor="?")),
            ("una misura", 3, dict(actor="porta")),
        ]:
            with self.subTest(label):
                case = list(events)
                case[idx] = replace(case[idx], **change)
                self.assertEqual(replay([("A", case)]), [])
        self.assertEqual(replay([("A", events[:3]), ("B", events[3:])]), [])
        self.assertEqual(replay([("A", events[:-1])]), [])

    def test_varco_sintetico(self):
        # Il primo lato è chiuso, il secondo passa solo a 4 m dal punto d'urto.
        self.assertEqual(corridor(lambda a, b: b[0] <= 0 and (b[1] < 0 or b[0] <= -400)),
                         ((-400, -240), (-400, 400)))
        self.assertIsNone(corridor(lambda a, b: b[1] < 0))
        self.assertIsNone(corridor(lambda a, b: b[1] != 80))  # manca l'appoggio
        self.assertIsNone(corridor(lambda a, b: b[1] < 0 or abs(b[0]) >= 1600))  # si allontana

    def test_vincoli_sorgente(self):
        patch = ROOT / "ritorni.patch"
        if patch.exists():
            lines = patch.read_text(encoding="utf-8").splitlines()
            self.assertEqual([s for s in lines if s.startswith("+++ ")], ["+++ b/Source/LaGola/GolaTest.cpp"])
            changes = "\n".join(s[1:] for s in lines if s.startswith(("+", "-")))
            self.assertNotRegex(changes, r"SetActor|Teleport|CBlocchi|MzSaltate|Leg\+\+|Inj\(|\+\+CDetN|CDetN\s*=[^=]")
            code = "\n".join(s[1:] for s in lines if s.startswith("+"))
        else:
            code = (ROOT / "Source/LaGola/GolaTest.cpp").read_text(encoding="utf-8")
            code = code.split("void AGolaCharacter::PartitaTick(", 1)[1].split("// -partitasec=", 1)[0]
            self.assertNotRegex(code, r"SetActorLocation|TeleportTo")
        for marker in ("MzVecchio.Tempo > 60.f", "MzQui) > 200.", "MzOra.Punto) < 500.",
                       "MzOra.Distanza >= 300.f", "MzRientri >= 2 && MzMisure >= 2", "MzTappaGiro != Leg",
                       "SweepTestByChannel", "IsWalkable(MzSuolo)", "MzVarco.Last()", "MzScadenzaVarco"):
            self.assertIn(marker, code)


if __name__ == "__main__":
    unittest.main(verbosity=2)
