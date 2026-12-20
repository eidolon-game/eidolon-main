"""Controlli statici e registri sintetici, privi di fotogrammi del motore."""
import runpy
import unittest
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
verifica=runpy.run_path(str(repo/"Tools/verifica_regia_varn.py"))["verifica"]
s=(repo/"Source/LaGola/GolaFinale.cpp").read_text(encoding="utf-8")
gm=(repo/"Source/LaGola/GolaGameMode.cpp").read_text(encoding="utf-8")
ok=["[VARN] Pronto pezzi=14 regia=1"]+[f"[VARN] Gesto={i} t={i+9}" for i in range(8)]+["[VARN] Fine regia, controllo restituito"]
sonno=["[EPILOGO] sonno seconda_fase","[EPILOGO] concluso sonno=1"]


class Innesto(unittest.TestCase):
    def test_creazione(self):
        avvio=s.split("void AGolaGameMode::FinaleGigante()")[1].split("void AGolaGameMode::FinaleRiprendi")[0]
        self.assertLess(avvio.index("FinGiganteOff.Empty()"),avvio.index("if (!GolaVarnCrea(this, Gb))"))
        self.assertLess(avvio.index("if (!GolaVarnCrea"),avvio.index("auto Pezzo"))
        self.assertEqual(s.count("GolaVarnCrea(this, Gb)"),1)

    def test_uscite(self):
        passo=s.split("case 3:")[1].split("case 4:")[0]
        self.assertLess(passo.index("if (!GolaVarnPosa"),passo.index("FinGiganteOff[i]"))
        self.assertLess(passo.index("GolaVarnFine(this)"),passo.index("X->Destroy()"))
        reset=s.split("void AGolaGameMode::FinaleChiudi()")[1].split("void AGolaGameMode::FinaleGigante")[0]
        self.assertLess(reset.index("GolaVarnFine(this)"),reset.index("MzParte->Destroy()"))
        self.assertIn("if (FinFase > 0 || FinGigante.Num()) FinaleChiudi()",gm)

    def test_regia(self):
        self.assertIn("14 pezzi",verifica(ok,False))
        for i in range(len(ok)):
            with self.assertRaises(ValueError):
                verifica(ok[:i]+ok[i+1:],False)

    def test_ripiego_o_gesti_doppi(self):
        for prova in (ok+ok,["[VARN] Ripiego integrale"]+ok,ok[:2]+ok[1:],["[VARN] Pronto pezzi=14 regia=0"]+ok[1:]):
            with self.assertRaises(ValueError):
                verifica(prova,False)

    def test_sonno(self):
        self.assertIn("Sonno",verifica(sonno,True))
        for prova in ([], sonno[:1],sonno[1:],ok,sonno+ok,ok+sonno,sonno*2):
            with self.assertRaises(ValueError):
                verifica(prova,True)


if __name__=="__main__":
    unittest.main()
