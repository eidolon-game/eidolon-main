"""Verifica di geometria e sorgente, senza Unreal.
Python -B tests/test_appoggio_arrivi.py -v
Se separato dal progetto, eseguire dalla radice della base git.
"""
from pathlib import Path
from math import hypot, sin, log, atan2
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
REL = "Source/LaGola/GolaGameMode.cpp"


def source(name):
    for root in (ROOT, Path.cwd()):
        file = root / "Source/LaGola" / name
        if file.is_file():
            return file.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(name)


GM = source("GolaGameMode.cpp")
CITY = GM.split("void AGolaGameMode::EnterCity() {", 1)[1].split("\n}", 1)[0]
FLOOR = GM.split("void AGolaGameMode::EnterFloor(int32 F) {", 1)[1].split("// ATTI DELLA STORIA:", 1)[0]
SUPPORT = GM.split("static bool GolaAppoggioArrivo(", 1)[1].split("\n}", 1)[0]


def smooth(t):
    x = max(0, min(1, t))
    return x*x*(3-2*x)


def terrain(x, y, noise):
    # GolaTerreno.cpp, solo sulla fascia del pontile. y relativo a 10500.
    # Prova di sensibilità con le componenti di rumore agli estremi [-1,1].
    r = hypot(x, y)
    t = max(0, (r + 900*noise - 6900) / 12600) * 5
    assert t < 1 and 6000 < r < 7000
    return (26*noise + 520*(0.75*smooth((t-.62)/.38)+.25*t)
            + sin(4*atan2(y, x)+7*log(r/6000))*120*smooth((r-6000)/1620)
            + 600*smooth((r-6000)/2200)
            + (1-smooth(abs(r-6700)/1100))*(22+noise*18))


def choose(samples, half, deck=False):
    """Modello verticale indipendente su appoggi orizzontali, in cm."""
    for expected, ground, walkable, pawn, ceiling in samples:
        if ground is None or not walkable or pawn:
            continue
        if not -55 <= ground-expected <= (360 if deck else 45):
            continue
        if expected + (360 if deck else 75) + 2*half >= ceiling:
            continue
        center = ground + half + 2
        if center + half < ceiling:
            return center
    return None


class Appoggio(unittest.TestCase):
    def test_ponte_e_terreno(self):
        dock = source("GolaMolo.cpp")
        for token in ("GcC(-6000.f, 10500.f)", "GcC.X - 450.f", "GcC.X - 700.f", "GcC.Y - 900.f",
                      "Zd += 10.f", "Zd + R.FRandRange(-1.f, 1.f)", "24.f, 5.f"):
            self.assertIn(token, dock)
        self.assertIn("GolaCordeCostruisci(W, FloorActors)", source("GolaTerreno.cpp"))
        # L'angolo del campionamento è un limite inferiore per il massimo.
        local_high = terrain(-6450, 0, 1)
        low_board = terrain(-6700, -900, -1) + 10 - 1 + 2.5
        print(f"Balza, modello con rumore limitato: dislivello minimo {low_board-local_high:.1f} cm")
        self.assertGreater(low_board-local_high, 120-92)
        for h in (110, 180, 225):
            half = 92*h/180
            center = choose([(local_high, low_board, True, False, 1200)], half, True)
            self.assertAlmostEqual(center-half-low_board, 2)
        self.assertIn("GArrivoCorde ? GolaCordeArrivo()", CITY)
        self.assertEqual(CITY.count("P->SetActorLocation("), 1)
        self.assertLess(CITY.index("BuildCity();"), CITY.index("GolaAppoggioArrivo("))

    def test_prima_discesa(self):
        self.assertIn("TileToWorld(StairsUp, 30), FVector(1.6f, 1.6f, 0.6f)", GM)
        self.assertIn("InitCapsuleSize(38.f, 92.f)", source("GolaCharacter.cpp"))
        self.assertIn("SetCapsuleHalfHeight(92.f * H)", source("GolaCharacter.cpp"))
        self.assertEqual(60-(140-92), 12)  # interferenza col segno di 60 cm, se attivo
        self.assertEqual(choose([(0,60,True,False,370), (0,5,True,False,370)],92),99)
        self.assertLess(FLOOR.index("BestRun >= 2"), FLOOR.index("P->SetActorLocation("))
        self.assertNotIn("TileToWorld(StairsUp, 140) +", FLOOR)
        self.assertIn("MzProvaArrivo(MzScala + MzDirezione * Tile * MzPassi)", FLOOR)

    def test_rilievo_su_e_giu(self):
        self.assertIn("GolaRilievoQuota(MzPiede.X, MzPiede.Y)", FLOOR)
        for z in (0, 40, 100, 160, 260):
            for h in (110, 180, 225):
                half = 92*h/180
                center = choose([(z,z+3,True,False,z+320)],half)
                self.assertAlmostEqual(center-half, z+5)
        self.assertLess(140-92, 100)  # caso di salita di 1 m dalla scala

    def test_rientro_piazza(self):
        self.assertIn("GolaTerrenoAltezza(0.f, -200.f)", CITY)
        self.assertIn("GolaTerrenoAltezza(MzPiede.X, MzPiede.Y)", CITY)
        self.assertIn("GArrivoCorde = false;", CITY)
        self.assertIn("CheckRank(P);", CITY)
        self.assertEqual(choose([(1550,1548,True,False,2500)],92),1642)

    def test_ingombri(self):
        bad = [(0,None,True,False,500), (0,0,False,False,500), (0,0,True,True,500),
               (0,0,True,False,160), (0,-110,True,False,500), (0,80,True,False,500)]
        self.assertIsNone(choose(bad,92))
        self.assertEqual(choose(bad+[(0,0,True,False,370)],92),94)
        for token in ("GetScaledCapsuleSize", "AddIgnoredActor", "MakeCapsule", "SweepSingleByChannel",
                      "bStartPenetrating", "IsWalkable(", "Cast<APawn>", "OverlapBlockingTestByChannel",
                      "MzSuolo.Location + FVector::UpVector * 2."):
            self.assertIn(token, SUPPORT)
        self.assertIn("IsWalkableWorld(MzPiede)", FLOOR)
        self.assertIn("appoggio non verificato", FLOOR)
        self.assertIn("appoggio non verificato", CITY)

    def test_perimetro_patch(self):
        patch = ROOT.parent / "arrivi.patch"
        if not patch.exists():
            self.skipTest("Controllo della consegna isolata")
        diff = patch.read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^\+\+\+ (.+)$",diff,re.M),["b/"+REL])
        edits = "\n".join(l[1:] for l in diff.splitlines() if l.startswith(("+","-")))
        self.assertNotRegex(edits, r"SaveGame|LoadGame|EnterFinale|EnterFloor\(|Interact\(|GolaTraccia\(|CurrentFloor\s*=|DeepestFloor\s*=")
        base = subprocess.check_output(["git","show","5087fcc:"+REL]).decode("utf-8-sig")
        self.assertEqual(base.split("// ATTI DELLA STORIA:",1)[1], GM.split("// ATTI DELLA STORIA:",1)[1])
        self.assertEqual(base.split("void AGolaGameMode::EnterFloor(int32 F) {",1)[1].split("const bool bMzCollocato",1)[0].strip(),
                         FLOOR.split("// La direzione resta",1)[0].strip())


if __name__ == "__main__":
    unittest.main()
