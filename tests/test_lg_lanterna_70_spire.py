"""LG-LANTERNA-70-ia. Analisi statica e simulazione cinematica, senza UE."""
from pathlib import Path
import itertools
import math
import re
import unittest

SRC = Path(__file__).resolve().parents[1] / "Source/LaGola"
CPP = (SRC / "GolaBakunawa.cpp").read_text(encoding="utf-8-sig")
FOE = (SRC / "GolaFoe.cpp").read_text(encoding="utf-8-sig")
GM = (SRC / "GolaGameMode.cpp").read_text(encoding="utf-8-sig")
STANZA = (SRC / "GolaStanzaBoss.cpp").read_text(encoding="utf-8-sig")
DURATA = float(re.search(r"DurataSpire = ([\d.]+)f;", CPP)[1])
LIMITE = float(re.search(r"GetDeltaSeconds\(\), 0.f, ([\d.]+)f", CPP)[1])
LIBERA = CPP.rsplit("static void Libera(", 1)[1].split("static void Resti(", 1)[0]
AVANZA = CPP.split("static void AvanzaSpire(", 1)[1].split("bool Attendi(", 1)[0]
ATTENDI = CPP.split("bool Attendi(", 1)[1].split("void Onda(", 1)[0]
ONDA = CPP.split("void Onda(", 1)[1].split("static void Libera(", 1)[0]


def punto(i, tempo):
    # Posizione dei piedi in cm, nel sistema locale della tana. Non è un test del rig.
    t = min(1., tempo / DURATA)
    u = t * t * (3 - 2 * t)
    arco = 4 * u * (1 - u)
    x0 = ((i + 3) % 4 - 1.5) * 235
    a = math.radians(45 + i * 90)
    x = x0 * (1 - u) + 1780 * math.cos(a) * u + math.copysign(135, x0) * arco
    y = 50 * (1 - u) + 1780 * math.sin(a) * u
    return (x, y, 5 * (1 - u) + 38 * arco)


class Spire(unittest.TestCase):
    def test_solo_attori_esistenti(self):
        for testo in ("SetActorLocation", "Figura(", "SpawnActor", "SetTimer", "bInEvoluzione = false", "Freeze("):
            self.assertNotIn(testo, LIBERA)
        for testo in ("TWeakObjectPtr<AActor> Corpo", "TMap<TWeakObjectPtr<AGolaFoe>, FUscitaSpire>",
                      "if (UsciteSpire.Contains(Chiave)) return;", "if (Tratto.Corpo.IsValid()) break;",
                      "Tratto.Da = A->GetActorLocation();", "Tratto.Inizio = A->GetActorQuat();",
                      'Tags.AddUnique(FName(TEXT("Bakunawa.Spire")))', "Tratto.Da.Z - QuotaAsse"):
            self.assertIn(testo, CPP)
        self.assertIn("FQuat::Slerp(Tratto.Inizio, Tratto.Fine, U)", AVANZA)
        self.assertIn('Corpo->Tags.Contains(TEXT("Bakunawa.Rientro"))', AVANZA)
        self.assertIn("F->Tags.Remove(Attesa);", LIBERA)
        self.assertIn("!Debole.IsValid() || !Debole->Tags.Contains(Attesa)", CPP)
        self.assertNotIn("SetTimer", AVANZA)

    def test_protezione_fino_alla_fine(self):
        self.assertIn("GolaBakunawa::Attendi(this)) { Super::Tick(Dt); return; }", FOE)
        self.assertIn("if (!Drago(GM, F)) return Uscita != nullptr;", ATTENDI)
        self.assertIn("AvanzaSpire(GM, F, *Uscita);", ATTENDI)
        self.assertIn("Libera(GM, F);", ATTENDI)
        for veto in ("GM->ActiveBoss != F", "F->bDead", "!GM->Brains[F->BrainIdx].bAlive",
                     "!GM->bLairOpen", "GM->InDialogue()", "GM->MenuKind > 0", "P->HP <= 0.f",
                     "P->UIState != 3", "!GolaStanzaBossDentro(P->GetActorLocation())"):
            self.assertLess(AVANZA.index(veto), AVANZA.index("Uscita.Tempo ="))
        for a, b in zip(("SetActorLocationAndRotation(Pos, Rot)", "if (Uscita.Tempo < DurataSpire) return;",
                         "UsciteSpire.Remove(", "F->bInEvoluzione = false;"),
                        ("if (Uscita.Tempo < DurataSpire) return;", "UsciteSpire.Remove(",
                         "F->bInEvoluzione = false;", "F->Freeze(.8f);")):
            self.assertLess(AVANZA.index(a), AVANZA.index(b))
        self.assertIn("UsciteSpire.Contains(TWeakObjectPtr<AGolaFoe>(F))", ONDA)
        self.assertIn("Bordo(Centro,I)", ONDA)
        self.assertIn("Bordo(C, I)", LIBERA)

    def test_geometria_e_traiettorie(self):
        for valore in ("QuotaAsse = 5.f", "(I + Numero - 1) % Numero", "(PostoAsse - 1.5f) * 235.f",
                       "45.f + 90.f * I", "1780.f", "T * T * (3.f - 2.f * T)", "4.f * U * (1.f - U)",
                       "FMath::Lerp(Tratto.Da, Tratto.A, U)", "Lato * 135.f, 0.f, 38.f"):
            self.assertIn(valore, CPP)
        for valore in ("R = 2200.f", "22.5f + i * 45.f", "1500.f", "FVector(2.4f, 2.4f, 0.3f)"):
            self.assertIn(valore, STANZA)
        colonne = [(1500 * math.cos(a), 1500 * math.sin(a))
                   for a in map(math.radians, [22.5 + 45 * i for i in range(8)])]
        for k in range(241):
            p = [punto(i, DURATA * k / 240) for i in range(4)]
            for a, b in itertools.combinations(p, 2):
                self.assertGreater(math.dist(a[:2], b[:2]), 230)
            for x, y, z in p:
                r = math.hypot(x, y)
                self.assertLess(r, 2200 - 200)
                self.assertGreater(min(math.dist((x, y), c) for c in colonne), 400)
                self.assertGreater(math.dist((x, y), (0, 650)), 600)
                self.assertGreater(math.dist((x, y), (0, -1550)), 1200)
                if 560 <= r <= 720:
                    self.assertGreater(z, 20)
        for i in range(4):
            x, y, z = punto(i, DURATA)
            self.assertAlmostEqual(math.hypot(x, y), 1780)
            self.assertAlmostEqual(math.degrees(math.atan2(y, x)) % 360, 45 + 90 * i)
            self.assertAlmostEqual(z, 0.)

    def test_frequenze_e_scatto(self):
        self.assertEqual((DURATA, LIMITE), (2.4, .05))
        for fps in (15, 20, 30, 60, 120):
            tempo = 0.
            frame = 0
            while tempo < DURATA:
                dt = 1.5 if frame == 3 else 1 / fps
                nuovo = min(DURATA, tempo + min(dt, LIMITE))
                for i in range(4):
                    self.assertLess(math.dist(punto(i, nuovo), punto(i, tempo)), 57)
                tempo, frame = nuovo, frame + 1
                self.assertLess(frame, 300)
            self.assertGreaterEqual(frame, 48)

    def test_cambio_piano_e_ripresa(self):
        self.assertIn("if (!ItSpire.Key().IsValid()) ItSpire.RemoveCurrent();", CPP)
        self.assertIn("TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) It->Destroy();", GM)
        self.assertIn("for (AActor* A : FloorActors) if (A) A->Destroy();", GM)
        self.assertIn("GolaBakunawa::Piano(this);", GM)
        self.assertIn("GolaBakunawa::Scelta(this, Idx)", GM)
        self.assertNotIn("GM->Flags", LIBERA + AVANZA)
        self.assertNotIn("SaveGame", LIBERA + AVANZA)
        self.assertIn('Azione == TEXT("combatti")', CPP)
        self.assertIn('Azione == TEXT("ascolta")', CPP)
        self.assertIn("P->IFrames = FMath::Max(P->IFrames, .8f);", CPP)
        self.assertIn("GM->ActiveBoss != F", LIBERA)
        self.assertIn("if (UsciteSpire.Contains(Chiave)) return;", LIBERA)
        self.assertIn("UsciteSpire.Find(TWeakObjectPtr<AGolaFoe>(F))", ATTENDI)
        self.assertIn("GolaBakunawa::Piano(this);", GM.split("void AGolaGameMode::EnterFloor(", 1)[1])

    def test_interruzione_e_conferma_ripetuta(self):
        # Modello indipendente. Due generazioni distinte del medesimo piano.
        for interruzione in (.01, .5, 1.2, 2.39):
            in_corso, svegli, attesa, posizioni = {}, [], set(), {}
            vecchio, nuovo = object(), object()

            def conferma(boss):
                if boss not in attesa or boss in in_corso:
                    return
                in_corso[boss] = 0.
                attesa.remove(boss)

            def tick(boss, attivo, dt, giocatore=True, menu=False):
                if boss not in in_corso or boss is not attivo or not giocatore or menu:
                    return
                t = min(DURATA, in_corso[boss] + min(dt, LIMITE))
                in_corso[boss] = t
                for i in range(4):
                    posizioni[boss, i] = punto(i, t)
                if t >= DURATA:
                    del in_corso[boss]
                    svegli.append(boss)

            attesa.add(vecchio)
            conferma(vecchio)
            for _ in range(round(interruzione * 100)):
                tick(vecchio, vecchio, .01)
            self.assertAlmostEqual(in_corso[vecchio], interruzione)
            self.assertEqual(len(posizioni), 4)
            self.assertFalse(svegli)
            # ClearFloor invalida i riferimenti, il successivo Piano elimina i vecchi tragitti.
            posizioni.clear()
            in_corso = {k: v for k, v in in_corso.items() if k is nuovo}
            attesa.add(nuovo)
            for _ in range(300):
                tick(vecchio, nuovo, .01)
                tick(nuovo, nuovo, .01)
            self.assertFalse(svegli)
            self.assertFalse(posizioni)
            conferma(nuovo)
            for _ in range(60):
                tick(nuovo, nuovo, .01)
            conferma(nuovo)
            for _ in range(90):
                tick(nuovo, nuovo, .05, menu=True)
                tick(nuovo, nuovo, .05, giocatore=False)
            self.assertAlmostEqual(in_corso[nuovo], .6)
            self.assertFalse(svegli)
            for _ in range(300):
                tick(nuovo, nuovo, .01)
                conferma(nuovo)
            self.assertEqual(svegli, [nuovo])
            self.assertFalse(in_corso)
            self.assertEqual(posizioni, {(nuovo, i): punto(i, DURATA) for i in range(4)})


if __name__ == "__main__":
    unittest.main(verbosity=2)
