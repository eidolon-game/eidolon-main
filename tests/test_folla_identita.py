"""Prove offline del ricambio. Opzionale --registro FILE --riscontro JSON.
Le scelte di Look e bFemale sono sintetiche. Non vengono lette dal registro.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import groupby
import json
from pathlib import Path
import re
import sys
import unittest

SRC = Path(__file__).resolve().parents[1] / "Source" / "LaGola"
CITY = (SRC / "GolaCity.cpp").read_text(encoding="utf-8-sig")
TICK = CITY.split("void AGolaGameMode::CrowdTick(")[1].split("void AGolaGameMode::CrowdHurt(")[0]
LOOK = (SRC / "GolaFollaAspetti.cpp").read_text(encoding="utf-8-sig")
DYNAMIC = LOOK.split("bool UGolaFollaAspetti::Vesti(")[1]


def modello(look, donna, disponibili=range(6)):
    candidati = [i for i in disponibili if i % 2 == donna] or list(disponibili)
    return candidati[look % len(candidati)]


@dataclass
class Corpo:
    modello: int
    agente: int = -1
    riservato: bool = False
    nascosto: bool = True
    caduto: bool = False


def assegna(pool, ingressi):
    occupati = {c.agente for c in pool if c.agente >= 0}
    cambi = 0
    for esatto in (True, False):
        for ai, richiesto in ingressi:
            if ai in occupati:
                continue
            for corpo in pool:
                if corpo.agente >= 0 or corpo.riservato or corpo.caduto or not corpo.nascosto:
                    continue
                if (corpo.modello == richiesto) != esatto:
                    continue
                cambi += not esatto
                corpo.modello, corpo.agente, corpo.nascosto = richiesto, ai, False
                occupati.add(ai)
                break
    return cambi


class FollaIdentita(unittest.TestCase):
    def test_precedenza_globale(self):
        pool = [Corpo(0), Corpo(2)]
        self.assertEqual(assegna(pool, [(7, 4), (8, 0)]), 1)
        self.assertEqual([c.agente for c in pool], [8, 7])

    def test_capienza(self):
        for richiesto in range(6):
            pool = [Corpo(i % 6) for i in range(24)]
            self.assertEqual(assegna(pool, [(i, richiesto) for i in range(24)]), 20)
            self.assertEqual({c.agente for c in pool}, set(range(24)))
            self.assertTrue(all(c.modello == richiesto for c in pool))

    def test_vincoli(self):
        pool = [Corpo(1, agente=4), Corpo(1, riservato=True), Corpo(1, nascosto=False),
                Corpo(1, caduto=True), Corpo(0)]
        prima = repr(pool[:-1])
        assegna(pool, [(4, 2), (5, 1), (6, 1)])
        self.assertEqual(prima, repr(pool[:-1]))
        self.assertEqual(pool[-1], Corpo(1, agente=5, nascosto=False))

    def test_catalogo_parziale(self):
        for look in range(6):
            for donna in (0, 1):
                self.assertEqual(modello(look, donna) % 2, donna)
                self.assertIn(modello(look, donna, [0, 4]), (0, 4))
                self.assertEqual(modello(look, donna, [3]), 3)

    def test_spawn(self):
        self.assertIn("MzIndice = CrowdPool.Add(B)", CITY)
        self.assertIn('Printf(TEXT("folla:%d"), MzIndice)', CITY)
        self.assertIn("k < 2 * CorpiUsati && CrowdPool.Num() < CorpiUsati", CITY)
        posti = []
        for i in range(48):
            if len(posti) < 24 and i % 2:
                posti.append(len(posti))
        self.assertEqual(posti, list(range(24)))

    def test_nessun_caricamento_o_raggio_nuovo(self):
        for testo in ("LoadObject<", "DoesPackageExist", "WaitOnExistingCompression", "AddToRoot"):
            self.assertNotIn(testo, TICK + DYNAMIC)
        self.assertEqual(TICK.count("LineTraceSingleByChannel"), 1)
        self.assertIn("int32 MzRaggi = 24;", TICK)
        self.assertNotIn("LineTrace", LOOK)
        self.assertIn("GolaMemoriaRidotta() ? 24 : 52", CITY)

    def test_innesti(self):
        self.assertIn("MzPersona.Look = MzAspetti->Scegli(MzPersona)", CITY)
        ordine = ["MzPasso < 2", "MzPersona.Body >= 0", "MzPersona.bDead", "CrowdPool[b].Agent >= 0",
                  "MzRiservati.Contains(b)", "!X->IsHidden()", "MzUguale != (MzPasso == 0)",
                  "MzAspetti->Vesti(", "CrowdPool[b].Agent = Ai", "MzPersona.Body = b",
                  "X->SetActorHiddenInGame(false)"]
        pos = [TICK.index(x) for x in ordine]
        self.assertEqual(pos, sorted(pos))
        self.assertIn("MzSlot.Agent < 0 && !MzAttore->IsHidden()", TICK)
        self.assertIn("MzCorpiInVista.Contains(B.Agent)", TICK)
        self.assertIn("Abitante.Look % Candidati.Num()", LOOK)
        self.assertNotIn("Abitante.Seed ", LOOK)

    def test_animazione(self):
        self.assertIn("Corpo->GetSkeleton() == Posa->GetSkeleton()", LOOK)
        self.assertIn("Posa->WaitOnExistingCompression(true)", LOOK)
        self.assertIn("!Posa->IsCompressedDataValid()", DYNAMIC)
        self.assertIn('!Voce.Pose.Contains(TEXT("Idle"))', LOOK)
        self.assertIn('!Voce.Pose.Contains(TEXT("Walk"))', LOOK)
        ordine = ["Posto.Spada.Reset()", "Posto.Anim.Reset()", "SetAnimInstanceClass(nullptr)",
                  "EmptyOverrideMaterials()", "ClearMorphTargets()", "SetSkeletalMesh(",
                  "SetAnimInstanceClass(UGolaAnimInstance", "if (!Anima(", "TickAnimation(", "RefreshBoneTransforms()"]
        pos = [DYNAMIC.index(x) for x in ordine]
        self.assertEqual(pos, sorted(pos))
        self.assertIn("Prima ? 0.f : 0.25f, !Prima", DYNAMIC)
        self.assertIn("SetPosition(0.f, false)", DYNAMIC)


def replay(registro, riscontro):
    # La cronologia reale serve a fissare uscite, ingressi e capienza. I corpi possono
    # cambiare indice nel modello simulato, quindi le uscite si cercano per agente.
    eventi = []
    for line in registro.read_text(encoding="utf-8-sig").splitlines():
        if "[OSS_VIS]" in line:
            e = dict(re.findall(r"(\w+)=([^\s]+)", line.split("[OSS_VIS]", 1)[1]))
            for k in ("frame", "agente0", "agente1"):
                e[k] = int(e[k])
            eventi.append(e)
    ref = json.loads(riscontro.read_text(encoding="utf-8-sig"))
    assert len(eventi) == ref["eventi"]
    # L'osservatore segue anche personaggi che non hanno mai un indice folla.
    eventi = [e for e in eventi if max(e["agente0"], e["agente1"]) >= 0]
    primi = {}
    for e in eventi:
        primi.setdefault(e["id"], e["agente0"])
    assert len(primi) == 24

    def aspetto(ai):
        return modello((ai * 37 + 5) % 6, (ai // 3) % 2)

    pool = [Corpo(aspetto(ai) if ai >= 0 else i % 6, ai, nascosto=ai < 0)
            for i, ai in enumerate(primi.values())]
    uscite, misure = {}, Counter()
    for _, gruppo in groupby(eventi, key=lambda x: x["frame"]):
        righe = list(gruppo)
        for e in righe:
            a = e["agente0"]
            if a >= 0 and a != e["agente1"]:
                corpo, = [c for c in pool if c.agente == a]
                uscite[a] = (e["modello0"], corpo.modello)
                corpo.agente, corpo.nascosto = -1, True
        richieste = [(e["agente1"], aspetto(e["agente1"])) for e in righe
                     if e["agente1"] >= 0 and e["agente1"] != e["agente0"]]
        misure["cambi_mesh_liberi"] += assegna(pool, richieste)
        for e in righe:
            b = e["agente1"]
            if b < 0 or b == e["agente0"]:
                continue
            corpo, = [c for c in pool if c.agente == b]
            assert corpo.modello == aspetto(b)
            if b in uscite:
                reale, simulato = uscite.pop(b)
                for k in (["tutti", "occlusi"] if e["motivo"] == "occlusione" else ["tutti"]):
                    misure[k] += 1
                    misure[k + "_diversi_log"] += reale != e["modello1"]
                    misure[k + "_diversi_sim"] += simulato != corpo.modello
    for k, dati in (("tutti", ref["rientri"]), ("occlusi", ref["occlusioni"]["rientri"])):
        assert misure[k] == dati["totale"] and misure[k + "_diversi_log"] == dati["altro_modello"]
        assert misure[k + "_diversi_sim"] == 0
    print("Rientri osservati e simulazione a parità di eventi", dict(misure))


if __name__ == "__main__":
    if "--registro" in sys.argv:
        replay(Path(sys.argv[sys.argv.index("--registro")+1]), Path(sys.argv[sys.argv.index("--riscontro")+1]))
        sys.argv = sys.argv[:1]
    unittest.main(verbosity=2)
