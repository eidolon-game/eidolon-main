"""Controlli sui collegamenti e simulazione dei premi, senza eseguire il motore."""
import unittest
from pathlib import Path
from itertools import product

source=Path(__file__).resolve().parents[1]/"Source/LaGola"
def read(name):
    return (source/name).read_text(encoding="utf-8-sig")

class Regine(unittest.TestCase):
    def test_premi(self):
        v=read("GolaVelluto.cpp").split("void AGolaGameMode::VellutoArresa")[1]
        self.assertIn("bMzPrimaResa && CurrentFloor == 69 && P->HP > 0.f",v)
        self.assertIn("World.Onore >= 0.f",v)
        self.assertLess(v.index("morrigan_risparmiata"),v.index("P->Borsa.Add(*MzSole)"))
        self.assertLess(v.index("P->Borsa.Add(*MzLuna)"),v.index("SaveGame("))
        n=read("GolaNinna.cpp").split("const bool bMorrigan =")[1]
        self.assertIn('!GM->Flags.Contains(TEXT("velluto_corone"))',n)
        self.assertIn('GM->CurrentFloor == 0 && GM->Flags.Contains(TEXT("ysmera_liberata"))',n)

    def test_unica_regina(self):
        c=read("GolaCity.cpp")
        self.assertLess(c.index('if (CityChaos >= 2 && A.Role == TEXT("Regina")) continue;'),c.index("Crowd.Add(A);"))
        self.assertNotIn('if (A.Role == TEXT("Regina")) { A.Home = CityPlace',c)

    def test_uscita_e_rientro(self):
        for primo,secondo in product((-1,0,1), repeat=2):
            resa=verso=False
            gemme=0
            for onore in (primo,secondo):
                if not resa:
                    resa=True
                    if onore>=0: verso=True
                    else: gemme+=2
                if resa and not gemme and onore>=0: verso=True
            self.assertEqual((gemme,verso), (2,False) if primo<0 else (0,True))

class Arco(unittest.TestCase):
    def test_innesto(self):
        z=read("GolaFinaleZero.inl")
        self.assertLess(z.index("MzF->FinishSpawning"), z.index("GolaMiraArco(MzF)"))
        self.assertLess(z.index("GolaMiraArco(MzF)"),z.index("GM->FinDuelloMira = MzF"))
        f=read("GolaFoe.cpp")
        self.assertLess(f.index("GolaMiraTiro(this, CurAtk)"),f.index("PlayAnim(GfClipAttacco"))
        a=read("GolaMiraArco.cpp")
        for t in ('EGolaAtk::Proiettile','TEXT("hand_l")','TEXT("Shoot_Bow")','ECollisionEnabled::NoCollision','TEXT("SK_Cittadino_4")'):
            self.assertIn(t,a)

    def test_scala(self):
        for file in ("GolaGameMode.cpp","GolaMiraFondo.cpp","GolaMiraArco.cpp"):
            s=read(file)
            self.assertIn("<= 2.5",s)
            self.assertIn("BoxExtent.Z * 2.",s)

if __name__=="__main__":
    unittest.main()
