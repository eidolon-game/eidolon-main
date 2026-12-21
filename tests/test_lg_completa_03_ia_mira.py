"""LG-COMPLETA-03-ia. Eseguire con Python -B dalla radice.

Sorgenti e geometria sintetica. Nessun avvio di Unreal. Il controllo del
collegamento richiede anche la riga del PM all'inizio di FinaleTick.
"""
from pathlib import Path
import math
import re
import unittest

modulo = Path("Source/LaGola")
zero = (modulo / "GolaFinaleZero.inl").read_text(encoding="utf-8-sig")
fine = (modulo / "GolaFinale.cpp").read_text(encoding="utf-8-sig")
sito = zero.partition("bool Piazza(")[2].partition("void Ritorno(")[0]
attesa = zero.partition("bool PrimaDelDuello(")[2].partition("bool AGolaGameMode::ZeroInvito")[0]
risposta = zero.partition("void AGolaGameMode::ZeroScegli(")[2].partition('TEXT("zero_giudizio")')[0]


class MiraSoglia(unittest.TestCase):
    def ordine(self, corpo, *passi):
        for passo in passi:
            _, trovato, corpo = corpo.partition(passo)
            self.assertTrue(trovato, "Assente o fuori ordine " + passo)

    def test_suolo_e_passaggio(self):
        self.ordine(sito, "GetSimpleCollisionHalfHeight", "GetSimpleCollisionRadius",
                    "MakeCapsule", "!GolaCasaLibera", "GolaTerrenoAltezza", "LineTraceSingleByChannel",
                    "bStartPenetrating", "!P->GetCharacterMovement()->IsWalkable",
                    "!= ECC_WorldStatic", "MzHit.ImpactPoint.Z - MzPunto.Z",
                    "MzHit.ImpactPoint.Z - MzUltimo.Z", "if (!bMzLibero) continue;",
                    "OverlapBlockingTestByChannel(MzPrimo", "OverlapBlockingTestByChannel(MzUltimo",
                    "SweepTestByChannel", "LineTraceTestByChannel", "Giocatore = MzPrimo", "Luogo = MzUltimo")
        self.assertNotIn("AlwaysSpawn", zero)
        self.assertNotIn("FVector(650, 0, 60)", zero)
        self.ordine(attesa, "!Piazza(", "Riprova(GM)", "return true;", "SpawnActorDeferred",
                    "DontSpawnIfColliding", "if (!MzF)", "FinishSpawning", "!IsValid(MzF)",
                    "Equals(Luogo", "SetActorLocationAndRotation", "StopMovementImmediately", "SetControlRotation")

    def test_simulazione_piazza(self):
        # Rettangoli indicativi della variante Village, non collisioni misurate in gioco.
        centri = [(int(x), int(y)) for x, y in re.findall(r"\{(-?\d+),(-?\d+),0\}", sito)]
        self.assertEqual(len(set(centri)), 7)
        self.assertIn("MzI = -8; MzI <= 8", sito)
        self.assertIn("40.f * MzI", sito)
        percorsi = [[(x, y + d) if x else (x + d, y) for d in range(-320, 321, 40)] for x, y in centri]
        for punti in percorsi:
            self.assertEqual(math.dist(punti[0], punti[-1]), 640)
            for x, y in punti:
                self.assertLess(math.hypot(x, y + 2000), 2150)
                self.assertGreater(math.hypot(x, y + 400), 190)
                self.assertLess(abs(x) + 80, 1200 - 750)
        def primo_libero(ostacoli):
            return next((i for i, p in enumerate(percorsi) if ostacoli.isdisjoint(p)), None)
        self.assertEqual(primo_libero(set()), 0)
        self.assertEqual(primo_libero({percorsi[0][8]}), 1)
        self.assertIsNone(primo_libero({p[8] for p in percorsi}))

    def test_nero_e_ripresa(self):
        self.ordine(attesa, "FinFase != 6", "FinPasso == 0", "P->HP <= 0.f", "GM->bPaused",
                    "GM->FadeNeroT > 0.f) return true;", "FMath::Clamp(Dt", "GM->FinT < 1.5f",
                    'TEXT("zero_mira_vinta")', "GM->FinPasso = 0;", "return false;", "SpawnActorDeferred")
        self.ordine(zero, "void Riprova(", "GM->FinaleChiudi();", "Argano", "bool PrimaDelDuello(")
        self.assertNotIn("SaveGame(", attesa)

    def test_battuta_e_risposta(self):
        self.ordine(attesa, "FinPasso == 2", "!GM->InDialogue()", "GM->FinT = 0.f;",
                    'TEXT("zero_mira_ritorno")', 'TEXT("Mira")', "setta", "mai cercata")
        self.ordine(attesa, "bHostile = false", "SetActorTickEnabled(false)", "bInEvoluzione = true",
                    "FinDuelloMira = MzF", "FinPasso = 2")
        self.ordine(risposta, 'TEXT("zero_mira_ritorno")', "Idx != 0", "FinPasso != 2",
                    "FinT < 0.5f", "FadeNeroT > 0.f", "MzRitorno->bDead", "DlgNode = -1;",
                    "FinPasso = 0", "IFrames", "bInEvoluzione = false", "bHostile = true",
                    "Freeze(1.f)", "SetActorTickEnabled(true)", "ActiveBoss = MzRitorno")

    def test_collegamento_pm(self):
        tick = fine.partition("void AGolaGameMode::FinaleTick(")[2]
        self.ordine(re.sub(r"\s+", "", tick),
                    "if(GolaFinaleZero::PrimaDelDuello(this,P,Dt))return;",
                    "if(FinFase==6", "FinDuelloMira.Get()")


if __name__ == "__main__":
    unittest.main(verbosity=2)
