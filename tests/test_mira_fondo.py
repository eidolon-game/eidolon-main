"""Collegamenti di Mira, senza avviare il motore né leggere salvataggi."""
import os
from pathlib import Path
import unittest

root = Path(__file__).resolve().parents[1] / "Source/LaGola"
mira, fine, casa, famiglia = [(root / ("Gola"+n+".cpp")).read_text(encoding="utf-8-sig")
                              for n in ("MiraFondo","Finale","GameMode","Family")]


class Mira(unittest.TestCase):
    def test_corpo(self):
        self.assertIn('TEXT("Cittadino_4")', casa.split('TEXT("fam_sorella"), TEXT("Parla')[1][:125])
        self.assertIn("SK_Cittadino_4.SK_Cittadino_4", mira)
        self.assertIn("A_Cittadino_4_Death.A_Cittadino_4_Death", mira)
        self.assertNotIn("FinMiraA = Add(Prop(CylMesh", fine)
        self.assertIn("SetCollisionEnabled(ECollisionEnabled::NoCollision)", mira)
        self.assertIn("GolaGroundRig(Figura, Suolo.Z)", mira)

    @unittest.skipUnless(os.getenv("GOLA_CONTENUTO"), "Richiede gli originali locali")
    def test_pacchetti(self):
        d = Path(os.environ["GOLA_CONTENUTO"]) / "LaGola/Creatures/Cittadino_4"
        for nome in ("SK_Cittadino_4", "SK_Cittadino_4_Skeleton", "A_Cittadino_4_Idle",
                     "A_Cittadino_4_Death", "A_Cittadino_4_Shoot_Bow"):
            self.assertGreater((d/(nome+".uasset")).stat().st_size, 512, nome)

    def test_animazione(self):
        play = mira.index("PlayAnimation(")
        for token in ("WaitOnExistingCompression(true)", "IsCompressedDataValid()",
                      "CadutaMira->GetSkeleton() != CorpoMira->GetSkeleton()", "GetPlayLength() <= 0.f"):
            self.assertLess(mira.index(token),play)
        self.assertIn("if (bRipresa)", mira)
        self.assertIn("Parte->SetPosition", mira)
        self.assertIn("Parte->Stop()", mira)

    def test_ritorno(self):
        presente = famiglia.split("bool AGolaGameMode::FamilyPresent")[1].split("// ===")[0]
        for flag in ("mira_morta", "mira_pugnalata", "zero_mira"):
            self.assertLess(presente.index(flag),presente.index("FamPath == 2"))
        self.assertIn('FamilyPresent(TEXT("fam_sorella"))) CuocaInizia()', casa)
        self.assertIn('!Flags.Contains(TEXT("finale_fatto")) && Flags.Contains(TEXT("mira_morta"))', casa)
        self.assertIn("GM->InteriorActors.Add(Figura)", mira)
        self.assertIn("FinMiraA.Reset()", fine)

    def test_ultima_promessa(self):
        ultima = fine.split("void AGolaGameMode::FinaleFine")[1]
        self.assertIn('Flags.Contains(TEXT("mira_pugnalata")) && !Flags.Contains(TEXT("mira_morta"))', ultima)
        self.assertLess(ultima.index("!bMzBevi"),ultima.index("GolaMiraSaluto("))
        self.assertIn("mira_ricetta_perfetta", ultima)
        self.assertIn("MiraUltimeParole()", ultima)
        self.assertIn("Risposta.Next = 1", ultima)
        self.assertIn("CurDlg.Nodes.Insert(Saluto, 0)", ultima)
        self.assertLess(ultima.index("GolaMiraSaluto("),ultima.index('Flags.Add(TEXT("mira_morta"))'))

    def test_niente_camera_forzata(self):
        self.assertIn("PC->GetViewTarget() != P", mira)
        self.assertLess(mira.index("LineTraceTestByChannel"), mira.index("PC->SetControlRotation("))
        self.assertNotIn("SetViewTarget(", mira)
        self.assertNotIn("SetActorLocation(", mira)


if __name__ == "__main__":
    unittest.main()
