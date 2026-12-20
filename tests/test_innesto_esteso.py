"""Guardie del raccordo fra prova dalla piazza e guida del primo piano."""
from pathlib import Path
import unittest

SRC = Path(__file__).resolve().parents[1] / "Source/LaGola"
D, T, S, C = [(SRC/f"Gola{k}.cpp").read_text(encoding="utf-8-sig")
              for k in ("ProvaDiscesa","Test","Traccia","Character")]
TRATTO = D.split("if (S.Estesa)", 2)[2].split("S.Tempo += Dt;", 1)[0]
GUIDA = T.split("if (!bInit && GolaDiscesaEstesaPronta(this))",1)[1].split("#endif", 1)[0]


class Innesto(unittest.TestCase):
    def test_isolamento_dal_gioco(self):
        for nome in ("salta", "discesaestesa", "provadiscesa", "chiudidiscesa", "unattended", "novideo"):
            self.assertIn(f'FParse::Param(Riga, TEXT("{nome}"))',D)
        for segno in ("GolaPassiDiscesaEstesa()", "GolaDiscesaEstesaPronta("):
            for testo in (D, T, S):
                if segno in testo:
                    prima=testo.split(segno)[0]
                    self.assertGreater(prima.rfind("#if !UE_BUILD_SHIPPING"),prima.rfind("#endif"))
        self.assertIn("LaGola_collaudo", D)
        self.assertEqual(D.count("GolaTracciaAiuto();"), 1)
        self.assertLess(C.index("GolaTracciaDiscesa(this, Dt);"), C.index("PartitaTick(Dt);"))

    def test_passaggio_dopo_appoggio(self):
        i=D.index('if (!bProsegui) return Stop(TEXT("stabile"));')
        righe=D[i:].split("P->PartitaT = 0.f;",1)
        self.assertEqual(len(righe),2)
        for frammento in ("S.Stabile >= 1.f", "const bool bAppoggio", "bArrivoVerificato"):
            self.assertIn(frammento, D[:i])
        for frammento in ("P->bHasFloorKey", "GolaPassiDiscesaEstesa() != 1", 'S.Nota(TEXT("stabile")',
                          "S.Stabile = 0.f;", "S.Estesa = true;", "GEstesa = P;", 'Rapporto(TEXT("avvio"))'):
            self.assertIn(frammento,righe[0])

    def test_nessuna_rigenerazione(self):
        for token in ("bInit = true;", "bParam = true;", "LastPos = GetActorLocation();", "return;"):
            self.assertIn(token,GUIDA)
        for token in ("EnterFloor(", "SetActorLocation", "LoadGame(", "SaveGame(", "bGodMode =", "->Interact(",
                      "GolaTracciaAiuto(", "GolaPassoPiano(", "bHasFloorKey =", "AddMovementInput("):
            self.assertNotIn(token,GUIDA+TRATTO)
        auto=T.split("void AGolaCharacter::PartitaTick",1)[1]
        self.assertLess(auto.index("GolaDiscesaEstesaPronta(this)"),auto.index("GM->EnterFloor("))

    def test_interruzioni(self):
        for token in ("S.Persona.Get() != P", "Aiuti != 1", "IdTraccia != S.Id", "P->DeathFx > 0.f",
                      "P->bGodMode", "P->HP <= 0.f", "ko_parametri", "P->PartitaT < 0.f", "S.TempoPiano > 300.f"):
            self.assertIn(token,D)
        self.assertIn("DeathFx > 0.f", GUIDA)
        self.assertIn("S.bAttiva && S.Aiuti == 1", S)
        self.assertIn("S.bPrimaChiusa == (S.PassiPiano == 3)", S)

    def test_arrivo_reale(self):
        for token in ("Piano != 2", "Passi != 3", "GM->DeepestFloor != 2", "!GM->bArrivoVerificato",
                      "!GM->IsWalkableWorld(Pos)", "GM->AppoggioScelto", "P->bHasFloorKey",
                      "IsMovingOnGround()", "FMath::Min(Dt, .2f)", "S.Assestamento > 8.f"):
            self.assertIn(token,TRATTO)
        self.assertLess(TRATTO.index("P->PartitaT = -1.f;"),TRATTO.index('Stop(TEXT("arrivo"))'))
        self.assertIn('if (S.Stabile >= 1.f) return Stop(TEXT("arrivo"));',TRATTO)
        self.assertEqual(D.count('Stop(TEXT("arrivo"))'),1)


if __name__ == "__main__":
    unittest.main()
