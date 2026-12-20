"""Verifica della selezione dei corpi. Il modello non esegue Unreal."""
import math
from pathlib import Path
import re
import unittest


NOME = "Source/LaGola/GolaCity.cpp"
BASE = (Path(__file__).resolve().parents[1] / NOME).read_text(encoding="utf-8-sig")
DOPO = BASE[BASE.index("void AGolaGameMode::CrowdTick"):BASE.index("void AGolaGameMode::CrowdHurt")]


def numero(pattern):
    return float(re.search(pattern, DOPO)[1])


VICINO = numero(r"return L < (\d+)\.f")
COSENO = numero(r", Fw\) > ([0-9.]+)f")
LIMITE = numero(r"CrowdFar = (\d+)\.f")
RILASCIO = LIMITE + numero(r"CrowdFar \+ (\d+)\.f")
SICURO = numero(r"D2 <= (\d+)\.f \*")
BUDGET = int(numero(r"int32 MzRaggi = (\d+);"))
QUOTE = [float(q) for q in re.findall(r"!MzCoperto\((\d+)\.f\)", DOPO)]


def in_vista(cm, angolo):
    return cm < VICINO or math.cos(math.radians(angolo)) > COSENO


def riservato(cm, angolo, nascosto=False, coperto=False, recente=False, residui=24):
    return not nascosto and in_vista(cm, angolo) and (cm < RILASCIO or not coperto or recente or residui < 21)


def candidati(persone, partenza=0):
    # Ogni tupla contiene distanza, angolo, quota terreno e ostacolo sui raggi.
    ammessi, visitati = [], []
    raggi, prossimo = BUDGET, partenza
    for n in range(len(persone)):
        i = (partenza + n) % len(persone)
        visitati.append(i)
        cm, angolo, suolo, ostacolo = persone[i]
        if cm > LIMITE:
            continue
        if in_vista(cm, angolo):
            if cm <= SICURO or raggi < len(QUOTE):
                continue
            prossimo = (i + 1) % len(persone)
            for quota in QUOTE:
                raggi -= 1
                if not ostacolo(suolo + quota):
                    break
            else:
                ammessi.append(i)
            continue
        ammessi.append(i)
    return ammessi, visitati, prossimo, BUDGET - raggi


class Folla(unittest.TestCase):
    def test_ritiro_e_raggi(self):
        for voce in ("MzRaggi >= 21", "GetLastRenderTimeOnScreen() > 0.55f", "MzPelle->Bounds.Origin",
                     "MzHit.Distance + 120.f", "MzHit.bStartPenetrating", "MzUscita.AddIgnoredActor(MzAttore)"):
            self.assertIn(voce, DOPO)
        for costo in [1,2,3]:
            residui = BUDGET
            for _ in range(40):
                if residui >= 21:
                    residui -= costo
            self.assertGreaterEqual(residui, 18)
            self.assertLess(residui, 21)

    def test_personaggio_di_casa(self):
        gm=(Path(__file__).resolve().parents[1]/"Source/LaGola/GolaGameMode.cpp").read_text(encoding="utf-8")
        self.assertEqual(gm.count("GolaPostoNpc(this, N.Id, N.Place)"),3)
        self.assertNotIn("PlaceLoc(N.Place)",gm)
        self.assertIn("GetTypeHash(MzId)",gm[gm.index("static FVector GolaPostoNpc"):gm.index("void AGolaGameMode::BuildNpcFigures")])
        self.assertIn("SA->AttachToActor(A, FAttachmentTransformRules::KeepWorldTransform)",gm)
        self.assertIn("NpcActors.Add(N.Id, A); Interactables.Add({A,",gm)
        self.assertNotIn("FMath::FRandRange",gm.split("void AGolaGameMode::UpdateNpcFigures()")[1].split("}",1)[0])

    def test_patch_e_vincoli(self):
        self.assertNotIn("A.bOccluded", DOPO)
        self.assertEqual(DOPO.count("Want.Num() < MzPosti"), 2)
        for voce in ("if (MzAttore->IsHidden()) continue", "if (!InVista(MzPosCorpo)", "MzCorpiInVista.Contains(B.Agent)",
                     "CrowdPool.Num() - MzRiservati.Num()", "MzRiservati.Contains(b)",
                     "FRotator(0.f, X->GetActorRotation().Yaw, 0.f)",
                     "if (MzCorpiInVista.Contains(Wi) || InVista(Aw.Pos)) continue", "const int32 MzInizio = CrowdRayCursor",
                     "(MzInizio + n) % Crowd.Num()", "MzRaggi < 3", "--MzRaggi",
                     "MzBase(A.Pos.X, A.Pos.Y, GolaTerrenoAltezza(A.Pos.X, A.Pos.Y))",
                     "MzBase + FVector(0, 0, MzQuota)", "!MzCoperto(185.f) || !MzCoperto(20.f) || !MzCoperto(110.f)", "if (InVista(A.Pos))"):
            self.assertIn(voce, DOPO)
        self.assertLess(DOPO.index("MzRiservati.Contains(b)"), DOPO.index("CrowdPool[b].Agent = Ai"))
        for voce in ("SetActorHiddenInGame(true)", "CrowdPool.Add", "CrowdPool.SetNum"):
            self.assertEqual(DOPO.count(voce), 2 if voce.startswith("SetActorHidden") else 0)

    def test_ricambio_davanti_alla_camera(self):
        # Primo corpo libero a 8 m davanti, secondo gia' nascosto. Nuova meta 6 m dietro.
        liberi = [(800, 0, False), (900, 0, True)]
        prima = 0
        dopo = next(i for i, corpo in enumerate(liberi) if not riservato(*corpo))
        self.assertEqual(liberi[prima][0] + 600, 1400)
        self.assertEqual(dopo, 1)
        self.assertFalse(riservato(800, 180))  # Riutilizzabile dopo la rotazione.

    def test_angoli_e_distanze(self):
        for segno in (-1, 1):
            self.assertTrue(riservato(900, segno * 78))
            self.assertFalse(riservato(900, segno * 79))
        self.assertTrue(riservato(249, 180))
        self.assertFalse(riservato(250, 180))
        self.assertTrue(riservato(4999, 0))
        self.assertTrue(riservato(5000, 0))
        self.assertFalse(riservato(5000, 0, coperto=True))
        self.assertTrue(riservato(5109, 0, coperto=True, recente=True))
        self.assertTrue(riservato(5559, 0, coperto=True, residui=20))
        prove = [(cm, 0, 0, lambda z: False) for cm in (3499, 3500, 4500, 4501)]
        self.assertEqual(candidati(prove)[0], [])
        self.assertEqual(candidati([(cm, 0, 0, lambda z: True) for cm in (3500, 4500, 4501)])[0], [0, 1])

    def test_rampa_e_terrazza(self):
        # Su un piano lineare il raggio dalla camera (170 cm sopra il suolo)
        # entra nel terreno se il suo estremo finale e' sotto il piano.
        for suolo in (720, 0, -420):
            def terreno(z):
                return z < suolo
            self.assertEqual(terreno(150), suolo == 720)  # Vecchia quota logica Z=0.
            self.assertEqual(candidati([(3000, 0, suolo, terreno)])[0], [])

    def test_muro_parapetto_e_svolta(self):
        muro = (3000, 0, 720, lambda z: True)
        libero = (3000, 0, 720, lambda z: False)
        self.assertEqual(candidati([muro])[0], [0])
        self.assertEqual(candidati([libero])[0], [])
        self.assertEqual(candidati([(3000, 0, 720, lambda z: z < 840)])[0], [])
        self.assertEqual(candidati([(3000, 0, 720, lambda z: z > 840)])[0], [])
        self.assertEqual(candidati([(2500, 0, 0, lambda z: True)])[0], [])
        self.assertEqual(candidati([(600, 180, 0, lambda z: False)])[0], [0])

    def test_rotazione_e_limite_raggi(self):
        cursor = 0
        vecchi = []
        for n in range(4):
            i = (cursor + n) % 4
            vecchi.append(i)
            cursor = i + 1
        self.assertEqual(vecchi, [0, 2, 1, 1])  # Il quarto veniva saltato.
        folla = [(3000, 0, 0, lambda z: True)] * 29
        cursor, coperti = 27, set()
        for _ in range(4):
            ammessi, visitati, cursor, costo = candidati(folla, cursor)
            self.assertEqual(sorted(visitati), list(range(29)))
            self.assertEqual(costo, 24)
            self.assertEqual(len(ammessi), 8)
            coperti.update(ammessi)
        self.assertEqual(len(coperti), 29)


if __name__ == "__main__":
    unittest.main(verbosity=2)
