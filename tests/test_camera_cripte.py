"""Prova della camera del dungeon. Per archivio originale impostare GOLA_FOTO_BASE."""
import os
import csv
from hashlib import sha256
from math import atan2, cos, degrees, dist, radians, sin
from pathlib import Path
import re
import unittest

QUI = Path(__file__).resolve().parent
FOTO = Path(os.environ["GOLA_FOTO_BASE"]) if os.getenv("GOLA_FOTO_BASE") else None
src=(QUI.parent/"Source/LaGola/GolaTest.cpp").read_text(encoding="utf-8")
CODICE = src[src.index("static AActor* GolaFotoArredoZona"):src.index("// ---------------- FOTO:")]
zona = src[src.index("// (21 nov) -foto -fotozona="):src.index("// (23 nov) -foto -fotomostro=")]
DISTANZE = tuple(map(float, re.search(r"MzDistanze\[\] = \{(.*?)\}", CODICE)[1].split(",")))
ANGOLI = int(re.search(r"MzIndice < (\d+)", CODICE)[1])
PASSO = int(re.search(r"MzIndice % 2 \? (\d+) :", CODICE)[1])
ALTEZZA = float(re.search(r"MzOcchi = MzSuolo\.ImpactPoint \+ FVector\(0\., 0\., ([0-9.]+)\)", CODICE)[1])
MIRA = float(re.search(r"MzMira = MzBase \+ FVector\(0\., 0\., ([0-9.]+)\)", CODICE)[1])
LIMITE = float(re.search(r"MzArredo && MzDistanza > ([0-9.]+)", CODICE)[1])


def candidati(yaw, arredo=True):
    for i in range(ANGOLI):
        direzione = (yaw + ((i + 1)//2) * (PASSO if i % 2 else -PASSO)) % 360
        for d in DISTANZE:
            if arredo and d > LIMITE:
                continue
            x, y = -d*cos(radians(direzione)), -d*sin(radians(direzione))
            yield x, y, direzione, d


def scelta(yaw=90, arredo=True, suolo=lambda x,y: 0., libero=lambda x,y: True, muri=()):
    """Modello 2D indipendente con muri orizzontali. Non riproduce le collisioni UE."""
    for x, y, angolo, r in candidati(yaw, arredo):
        z = suolo(x, y)
        if z is None or not libero(x, y):
            continue
        if any(min(y, 0) <= muro <= max(y, 0) for muro in muri):
            continue
        pitch = degrees(atan2(MIRA - (z + ALTEZZA), r))
        if abs(pitch) <= 35:
            return x, y, z + ALTEZZA, angolo, pitch
    return None


class Occhi(unittest.TestCase):
    @unittest.skipUnless(FOTO, "Archivio non indicato")
    def test_archivio_reale(self):
        with (FOTO / "sha256.csv").open(encoding="utf-8-sig") as f:
            hashes = {Path(r["Path"]).name: r["Hash"].lower() for r in csv.DictReader(f)}
        log = FOTO.parents[1] / "Logs" / (FOTO.name + ".log")
        foto = sorted(FOTO.glob("zona*.png"))
        self.assertEqual(len(foto), 6)
        for file in foto + [log]:
            self.assertEqual(sha256(file.read_bytes()).hexdigest(), hashes[file.name])
        s = log.read_text(encoding="utf-8-sig")
        self.assertIn("-fotozonapiano=1 -fotozona=A,0,550;L,0,680", s)
        raggi = re.findall(r"\[ZONA\] foto 6 raggio (\d): StaticMeshActor_648 / .*? / Cube a 3 m,", s)
        self.assertEqual(raggi, list("0123"))
        self.assertIn("[FOTO] zona2_3", s)

    def test_ambito_e_citta(self):
        self.assertNotRegex(CODICE, r"SetActor|Teleport|EnterFloor|EnterCity|SetControlRotation|SetCollision")
        self.assertIn("else if (MzPiano > 0)", zona)
        self.assertIn("const float MzDist = 2500.f;", zona)
        self.assertIn("FreeCam(C, FRotator(-3.f, MzYaw, 0.f))", zona)
        self.assertIn("GolaTerrenoAltezza(Zx - MzDir.X * MzDist, Zy - MzDir.Y * MzDist) + 170.f", zona)
        self.assertIn('ParseIntoArray(MzP, TEXT(","), MzPiano <= 0)', zona)
        self.assertIn("!MzP[4].IsEmpty()", zona)

    def test_controlli_statici(self):
        for segnale in ("IsVoid(MzCella)", "Walk(MzCella)", "IsWalkable(MzSuolo)",
                        "IsValidBlockingHit()", "ActorHasTag", "OverlapBlockingTestByChannel",
                        "SweepTestByChannel", "MzMira + MzLato", "MzMira - MzLato",
                        "MzDettaglio.bTraceComplex = true", "MzVista.AddIgnoredActor(MzArredo)",
                        "(MzMira - MzOcchi).Rotation()", "SM_LumeCenere", "SM_CandleHolder_Iron",
                        "SM_Alter", "SM_AltareCenere", "bMzAffaccio ? ECC_Camera : ECC_Visibility"):
            self.assertIn(segnale, CODICE)
        ko = zona.split("nessuna visuale libera", 1)[1].split("FreeCam(MzCameraZona", 1)[0]
        self.assertIn("++PhotoStep;", ko)
        self.assertIn("return;", ko)

    def test_confronto_stessa_camera(self):
        confronto = zona.split("const bool bMzDoppiaZona")[1]
        for fragment in ("MzPiano > 0 && MzSub == 1", "fotocarico", "GetNumWantingResources",
                         "zona%d_1_dopo", "!bMzPrimoScatto", "PhotoT >= MzUltimoScatto + 0.6f"):
            self.assertIn(fragment, confronto)
        self.assertNotIn("FreeCam(", confronto)

    def test_muro_storico_approssimato(self):
        # Obiettivo a Y=0, camera vecchia a -900, ostacolo a circa 300 cm da essa.
        self.assertTrue(-900 < -600 < 0)
        x, y, z, yaw, pitch = scelta(muri=(-600,))
        self.assertGreater(y, -600)
        self.assertEqual((z, yaw), (170, 90))
        self.assertLess(pitch, 0)
        self.assertAlmostEqual(z + dist((0, 0), (x, y))*sin(radians(pitch))/cos(radians(pitch)), MIRA)
        self.assertGreater(scelta(arredo=False, muri=(-600,))[1], -600)

    def test_cambio_lato_e_quota(self):
        risultato = scelta(muri=(-150,), suolo=lambda x,y: 22 if y > 200 else None)
        self.assertGreater(risultato[1], 200)
        self.assertEqual(risultato[2], 192)
        self.assertNotEqual(risultato[3], 90)
        self.assertEqual(scelta(yaw=-30)[3], 330)
        self.assertEqual(scelta(yaw=720)[3], 0)

    def test_finito_anche_senza_soluzione(self):
        self.assertEqual(len({p[2] for p in candidati(90)}), 24)
        self.assertEqual(len(list(candidati(90, False))), 120)
        self.assertIsNone(scelta(suolo=lambda x,y: None))
        self.assertIsNone(scelta(libero=lambda x,y: False))
        self.assertIsNone(scelta(suolo=lambda x,y: 1000.))


if __name__ == "__main__":
    unittest.main(verbosity=2)
