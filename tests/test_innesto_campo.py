"""Controlli del posizionamento e delle azioni del piano, eseguibili senza motore."""
from pathlib import Path
import math
import unittest

src = Path(__file__).resolve().parents[1] / "Source" / "LaGola"
gm = (src / "GolaGameMode.cpp").read_text(encoding="utf-8")
campo = gm.split("// ACCAMPAMENTO (area 1)",1)[1].split('TEXT("Fuoco del bivacco',1)[0]
arte = (src / "GolaCampoGilda.cpp").read_text(encoding="utf-8")
prova = (src / "GolaProvaDiscesa.cpp").read_text(encoding="utf-8")


class Campo(unittest.TestCase):
    def ordine(self, parte, *pezzi):
        pos = 0
        for pezzo in pezzi:
            pos = parte.index(pezzo,pos)+len(pezzo)

    def test_fuoco_anche_in_ripiego(self):
        self.ordine(campo, "const FIntPoint MzPostoCassa", "if (F % 5 == 0)", "GolaSpostaFuocoCampo(*this, MzPostoCassa, CasellaFuoco)",
                    "GolaPosaTendaCampo20(*this, MzPostoCassa, CasellaFuoco,", "if (F % 5 == 0)", "TileToWorld(CasellaFuoco, 0)")
        self.assertNotIn("return;",campo)

    def test_rotazione_unica(self):
        self.ordine(campo, 'FVector(3.f, 2.2f, 2.2f)', 'MzTenda->SetActorRotation(MzVersoTenda)',
                    "GolaTendaGilda(MzTenda, float(MzVersoTenda.Yaw))", "if (!bMzMontata)",
                    "MzTenda->SetActorEnableCollision(false)", "MzTenda->SetActorHiddenInGame(true)")
        self.assertIn("SetRelativeRotation(FRotator::ZeroRotator)",arte)
        self.assertIn("Vista->SetupAttachment(Base)",arte)

    def test_nessun_doppio_raccolto(self):
        ramo=gm.split('if (K.StartsWith(TEXT("raccolta:")))',1)[1].split('if (K.StartsWith(TEXT("negozio:")))',1)[0]
        self.ordine(ramo, "!IsValid(Best->Actor)", "Best->Actor->IsHidden()", 'T != TEXT("erbe")',
                    'T != TEXT("minerale")','T != TEXT("ossa")',"FMath::RandRange(1, 3)",
                    "Materials.FindOrAdd(Mat) += N", "SetActorHiddenInGame(true)", "SetActorEnableCollision(false)",
                    'Best->Kind = TEXT("raccolto")',"[RACCOLTA]")
        self.assertEqual(ramo.count("Materials.FindOrAdd("),1)
        self.assertIn("GolaRisorsaCenere(Rc, Tipi[Ty])", campo)
        self.assertEqual(campo.count('TEXT("raccolta:%s")'),1)
        for segno in ("MzQ == MzPostoCassa","MzQ == CasellaFuoco","MzCentroTenda) < 240.","!ZR.Contains(MzQ)"):
            self.assertIn(segno,campo)

    def test_incrocio_osservato(self):
        # La posizione del KO corrisponde a un arrivo diagonale di due celle.
        scala=(780,-12740)
        reale=(412,-12372)
        atteso=(scala[0]-520/math.sqrt(2),scala[1]+520/math.sqrt(2))
        self.assertGreater(math.dist(scala,reale),500)
        self.assertLess(math.dist(atteso,reale),1)
        self.assertGreater(math.dist((reale[0]+101,reale[1]),atteso),100)
        self.assertGreater(math.dist((reale[0],reale[1]+101),atteso),100)
        self.assertIn("Scarto > 100.",prova)
        self.assertNotIn("Dist2D(Pos, GM->TileToWorld(GM->StairsUp)) > 200.",prova)

    def test_verifica_appoggio(self):
        self.ordine(gm, 'AppoggioScelto = bMzAppoggio ? MzCentro', 'P->SetActorLocation(MzCentro)', 'bArrivoVerificato = bMzCollocato && bMzAppoggio')
        self.ordine(prova, 'S.Atteso = Scala', 'Raggio < 8','Tratto <= Migliore','FMath::Min(2.f, Tratto - .5f)',
                    'GM->AppoggioScelto','!GM->bArrivoVerificato || !bAmmessa','S.Atteso = Scelta',
                    'FVector::Dist2D(Pos, S.Atteso)', '!bCalpestabile', 'Scarto > 100.', 'GolaRilievoQuota(float(Pos.X), float(Pos.Y))',
                    'IsMovingOnGround()', 'S.Stabile >= 1.f', 'Stop(TEXT("stabile"))')
        self.assertNotIn("S.Atteso = Pos",prova)


if __name__ == "__main__":
    unittest.main()
