"""Prova leggera. python -B tests/test_porta_corte.py <registro-storico> <registro-nuovo>
Modello planimetrico della Corte. Non simula il terreno, il navmesh o le altre mesh.
"""
from pathlib import Path
from math import ceil, pi, radians
from cmath import rect
from collections import Counter
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parent
GOLA = 10500j
CORTE = GOLA + rect(24000, radians(100))
CASTELLO = GOLA + rect(16900, radians(105)) - 720j
GOAL = -750j
FUORI = (GOLA - CORTE) / abs(GOLA - CORTE)
ASSE = 1j * FUORI
PORTA = CORTE + FUORI * 10000
RAGGIO = 38  # GolaCharacter.cpp
N = ceil(2*pi*9700/1200)
LOGS = []


def dot(p, q):
    return (p * q.conjugate()).real


def via(p, prev="castello", last=True, gate=PORTA, goal=GOAL):
    if not last or prev != "castello" or gate is None or abs(p-CASTELLO) >= 500:
        return []
    if dot(goal-gate, FUORI) <= 0:
        return []
    inner = gate - FUORI*900
    return [inner + ASSE*dot(CASTELLO-inner, ASSE), inner + ASSE*100, gate + ASSE*100]


def wall(p, k):
    # GolaBorgo.cpp, pianta dei segmenti 13,4 x 2 m. Si trascura il pitch.
    q = (p-CORTE) * rect(1, -2*pi*k/N) - 9700
    return abs(complex(max(abs(q.real)-100, 0), max(abs(q.imag)-670, 0))) - RAGGIO


def clearance(p):
    # Il 40 è omesso per la porta. Per prudenza mantieni anche il 41.
    gaps = [wall(p, k) for k in range(35, 43) if k != 40]
    gaps.extend(abs(p-(PORTA-300*FUORI+s*820*ASSE))-225-RAGGIO for s in (-1, 1))
    gaps.extend(abs(p-(CASTELLO-330j+s*1050))-175-RAGGIO for s in (-1, 1))
    return min(gaps)


def sponda(p):
    # Primo punto di guida tuttora usato quando la retta verso il falò
    # taglia la Gola e non esiste un percorso di navigazione più specifico.
    d = p - GOLA
    angle = 18 if dot(d*1j, GOAL-GOLA) >= 0 else -18
    return GOLA + d/abs(d)*rect(6000+240+900, radians(angle))


def walk(p, targets, blocked=None):
    """Passi da 10 cm, tolleranza 70 cm. Misura il margine fra capsula e geometria."""
    gap = clearance(p)
    length = 0
    for target in targets:
        while abs(target-p) >= 70 and length < 10000:
            p += 10*(target-p)/abs(target-p)
            length += 10
            gap = min(gap, clearance(p))
            if gap <= 0 or (blocked and blocked(p)):
                return False, gap, length
    return dot(p-PORTA, FUORI) >= -70 and length < 10000, gap, length


def records(path):
    results = []
    completed = 0
    rows = []
    for i, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if "[CAMMINATA]" in line:
            line = line.split("[CAMMINATA]", 1)[1].strip()
        elif re.match(r"^\[\s*\d+\.\ds\]", line):
            line = line.split("]", 1)[1].strip()
        else:
            continue
        rows.append((i, line))
        if line.startswith("ARRIVATO a "):
            completed += 1
        if not line.startswith("ostacolo verso "):
            continue
        m = re.search(r" a \((-?\d+),(-?\d+)\): .*davanti: (\S+)", line)
        results.append((completed, i, complex(int(m[1]), int(m[2])), m[3]))
    return rows, results


LOGS=[]

class PortaCorte(unittest.TestCase):
    def test_sorgente(self):
        codice=(ROOT.parent/"Source/LaGola/GolaTest.cpp").read_text(encoding="utf-8")
        changes=codice.split("static TArray<FVector> MzViaCorte;",1)[1]
        guida=changes.split("MzViaCorte.Reset();",1)[1].split("MzPuntoCorte.Y);",1)[0]
        self.assertNotRegex(guida, r"SetActor|Teleport|CBlocchi|MzSaltate|Leg\+\+|Inj\(|LegT|CDist|MzLimite|Tappe.Add|StaticMeshActor_")
        self.assertIn("LegT > 150.f",codice)
        self.assertIn("CDist < 280.f",codice)
        self.assertIn("Porta della Corte, passaggio %d/3",codice)
        for token in ['Find(TEXT("porta_corte"))', 'MzFuori * 900.', 'MzAsse * 100.', 'MzViaCorte.Last()) < 70.',
                      'GolaTerrenoAltezza(', 'GetActorLocation(), MzMetaPasso)', 'MzViaCorte.Reset()']:
            self.assertIn(token, changes)

    def test_tolleranza_arrivo(self):
        for deg in range(0, 360, 5):
            p = CASTELLO + rect(279, radians(deg))
            self.assertTrue(walk(p, via(p))[0], deg)

    def test_negativi(self):
        for kw in [dict(last=False), dict(prev="emporio"), dict(gate=None), dict(goal=CORTE)]:
            self.assertEqual(via(CASTELLO, **kw), [])
        self.assertEqual(via(CASTELLO+600), [])
        self.assertLessEqual(walk(CASTELLO, [GOAL])[1], 0)
        self.assertFalse(walk(CASTELLO, via(CASTELLO), lambda p: abs(dot(p-PORTA,FUORI)+300)<20)[0])

    def test_due_tracce(self):
        if not LOGS:
            self.skipTest("Fornire i due registri esterni della camminata")
        self.assertEqual(len(LOGS), 2)
        for tag, path, n344, n346 in zip(("storico", "nuovo"), LOGS, (7,11), (7,8)):
            rows, contacts = records(path)
            self.assertTrue(rows[-1][1].startswith("FINE:"))
            self.assertEqual(sum(s.startswith("ARRIVATO a ") for _,s in rows), 5)
            after = [(i,p,a) for leg,i,p,a in contacts if leg == 5]
            counts = Counter(a for i,p,a in after)
            self.assertEqual(counts["StaticMeshActor_344"], n344)
            self.assertEqual(counts["StaticMeshActor_346"], n346)
            if tag == "nuovo":
                self.assertTrue(any("nessun varco verificato" in s for _,s in rows))
                self.assertTrue(any("NON ARRIVO" in s and "265 m" in s for _,s in rows))
            # Confronto al primo punto noto dopo l'arrivo, non alla posizione esatta di avvio.
            p = after[0][1]
            self.assertLessEqual(walk(p, [GOAL])[1], 0)
            self.assertLessEqual(walk(p, [sponda(p)])[1], 0)
            route = via(p)
            ok, margin, length = walk(p, route)
            # La ripresa verso la sponda non deve tagliare di nuovo la cinta.
            self.assertGreater(walk(route[-1], [sponda(route[-1])])[1], 0)
            self.assertTrue(ok)
            self.assertGreater(margin, 100.)
            print(tag, "contatti", counts, "prima posizione", p, "via", [(round(z.real), round(z.imag)) for z in via(p)],
                  "margine stimato cm", round(margin), "sviluppo m", length/100)
            for actor, k in [("StaticMeshActor_344", 36), ("StaticMeshActor_346", 37)]:
                delta = [abs(wall(pos,k)) for i,pos,a in after if a == actor]
                print(tag, actor, "scarto massimo dal contatto previsto cm", round(max(delta),1))
                self.assertLess(max(delta), 10)
                self.assertTrue(all(abs(pos-PORTA) > 2000 for i,pos,a in after if a == actor))


if __name__ == "__main__":
    LOGS = list(map(Path, sys.argv[1:3]))
    unittest.main(argv=[sys.argv[0]], verbosity=2)
