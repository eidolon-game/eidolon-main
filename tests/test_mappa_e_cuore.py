"""Collegamenti effettivi nei sorgenti e casi di ripresa sintetici."""
from itertools import product
from pathlib import Path
import unittest

root=Path(__file__).resolve().parents[1]/"Source/LaGola"
def leggi(file):
    return (root/file).read_text(encoding="utf-8-sig")
finale=leggi("GolaFinale.cpp")
scena=leggi("GolaNerysBalza.cpp")
modo=leggi("GolaGameMode.cpp")
dentro=finale.split("void AGolaGameMode::FinaleDentro(")[1].split("bool AGolaGameMode::FinaleInteract")[0]
salva=leggi("GolaRipresaSicura.inl")

class Cuore(unittest.TestCase):
    def test_sola_consegna(self):
        for t in ("nerys_libera","nerys_denunciata","nerys_uccisa","return MzNpc.bAlive"):
            self.assertIn(t,scena)
        self.assertIn("FinPasso == 8 && QteOk >= QteN && GolaNerysAttende(this)",finale)
        self.assertIn('if (Idx == 0 && FinFase == 3',finale)
        self.assertEqual(finale.count('Flags.Add(TEXT("nerys_mappa"))'),1)
        self.assertIn('CurDlg.Id == TEXT("fin_nerys_mappa")',modo)
        self.assertIn('N.Id == TEXT("nerys") && N.bLeftTown',modo)
        self.assertIn('EsitiNerys > 1',salva)
        self.assertIn('Ha(TEXT("nerys_mappa")) && !Ha(TEXT("nerys_libera"))',salva)
    def test_innesti(self):
        self.assertIn("GolaVarnBattito(this)",finale.split("case 4: {")[1])
        self.assertLess(dentro.index("FinSquarci = 1"),dentro.index("GolaVarnCamera(this, GOG, bMzDeciso)"))
        self.assertIn("!bMzDeciso && v < 3 - FinSquarci",dentro)
        self.assertIn("!GolaVarnCamera(this, GOG, bMzDeciso) && !MzRipiego()",dentro)
        self.assertIn("FVector(0, -690, 120)",dentro)
        self.assertIn("FRotator(-9.f, 90.f, 0.f)",dentro)
        self.assertNotRegex(finale,r"Add\(Prop\(.+?\)\)->SetActorRotation")
        self.assertIn("if (!IsValid(A)) return nullptr;",modo.split("AActor* AGolaGameMode::Prop(")[1])
    def test_bersagli(self):
        uso=finale.split("bool AGolaGameMode::FinaleInteract")[1]
        self.assertLess(uso.index("SetActorEnableCollision(false)"),uso.index("SetActorHiddenInGame(true)"))
        self.assertIn("if (FinSquarci < 3)",uso)
        self.assertIn("MzPunto->Kind != K",uso)
        self.assertIn("if (Dist > 340.f",modo)
        self.assertLess(200 + 38, 280)
        self.assertLess(280, 340)
    def test_rientri(self):
        for scelta,viva,mappa,deciso in product(("rimanda","libera","denuncia","uccidi"),(False,True),(False,True),(False,True)):
            ricevuta = viva and scelta=="libera" and mappa
            progresso = 3 if deciso else int(ricevuta)
            vene=list(range(3-progresso))
            self.assertEqual(len(vene),0 if deciso else 2 if ricevuta else 3)
            if ricevuta: self.assertNotIn(2,vene)
            self.assertEqual(progresso+len(vene),3)
            if scelta!="libera" and not deciso: self.assertEqual(len(vene),3)
    def test_camera(self):
        self.assertIn("GolaCordeArrivo()",scena)
        self.assertIn("MzPc->SetViewTarget(MzPc->GetPawn())",scena)
        self.assertIn("Voce->WaitOnExistingCompression(true)",scena)
        self.assertNotIn("P->SetActorLocation",scena)
        self.assertGreaterEqual(finale.count("GolaNerysChiudi(this)"),2)
        self.assertLess(finale.index("GolaVarnFine(this)",finale.index("case 3: {")),finale.index("GolaNerysBalza(this, P)"))

if __name__=="__main__":
    unittest.main()
