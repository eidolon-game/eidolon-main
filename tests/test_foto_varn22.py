"""Passo 83. python -B tests/test_foto_varn22.py -v
Controllo su dati veri: python -B tests/test_foto_varn22.py --registro Saved/Logs/<prova>.log [--mappa]
La geometria di riferimento è un calcolo, non un'immagine del gioco.
"""
import argparse
import itertools
import math
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "Source/LaGola"
CPP = (SRC / "GolaFotoVarn.cpp").read_text(encoding="utf-8-sig")


def rettangolo(lato, centro, semilati):
    # Ingresso a 19 m, inclinazione -6,5°, braccio interno 470, FOV 90°, 960x540.
    c, s = math.cos(math.radians(-6.5)), math.sin(math.radians(-6.5))
    punti = []
    for segni in itertools.product((-1, 1), repeat=3):
        x, y, z = (p + k * d for p, k, d in zip(centro, segni, semilati))
        x, y, z = x - lato * 1140, y + 1220, z - 92
        avanti = -.6 * lato * x + .8 * y
        distanza = c * avanti + s * z + 470
        destra = -.8 * x - .6 * lato * y - 115
        alto = -s * avanti + c * z - 210
        punti.append((480 + 480 * destra / distanza, 270 - 480 * alto / distanza))
    xx, yy = zip(*punti)
    return min(xx), max(xx), min(yy), max(yy)


class FotoVarn22(unittest.TestCase):
    def test_intervalli_effettivi(self):
        limite = float(re.search(r"Utile >= ([.\d]+)", CPP)[1])
        tetto = float(re.search(r"Clamp\(Prima - Dopo, 0\., ([.\d]+)\)", CPP)[1])
        self.assertEqual(tetto, .1)
        self.assertGreater(limite * .7, 1.)
        # Il primo render conta zero. Un caricamento lungo non basta.
        self.assertLess(10 * tetto, limite)
        self.assertLess(14 * tetto, limite)
        self.assertGreaterEqual(15 * tetto, limite)
        for hz in (10, 15, 30, 60):
            intervalli = math.ceil(limite * hz)
            self.assertGreaterEqual(intervalli * min(1 / hz, tetto) * .7, 1.)
        for condizione in ("Piano != GM->CurrentFloor", "Interno != GM->InInterior()",
                           "Ultimo.Get() != Hud", "Utile = 0.", "GM->FadeNeroT <= 0.f"):
            self.assertIn(condizione, CPP)

    def test_ingresso_obliquo(self):
        # Capsula 40x90 scalata 1,6. Culla 90x60x50 cm, bloccata al terreno.
        for lato in (-1, 1):
            a = rettangolo(lato, (0, 300, 160), (64, 64, 144))
            b = rettangolo(lato, (0, 600, 25), (45, 30, 25))
            for (sx, dx, su, giu), minimo in ((a, .08), (b, .016)):
                self.assertTrue(.05 * 960 <= sx < dx <= .95 * 960)
                self.assertTrue(.08 * 540 <= su < giu <= .88 * 540)
                self.assertGreaterEqual(giu - su, minimo * 540)
            self.assertTrue(a[1] < b[0] or b[1] < a[0])
            # Dopo 7,5 m sull'asse la variante con X positivo perde la separazione.
            vicino = rettangolo(lato, (lato * 450, -300, 144), (64, 64, 144))
            self.assertEqual(vicino[1] < b[0] or b[1] < vicino[0], lato < 0)

    def test_solo_osservazione(self):
        self.assertNotRegex(CPP, r"SetActor|SetViewTarget|SetControlRotation|SetCamera|QtePremi|DealDamage|->Choose")
        self.assertNotRegex(CPP, r"(?:GM|PC|P|Abel|Camera|Hud)->\w+\s*=(?!=)")
        self.assertNotIn("GM->FinT >= .68f", CPP)
        self.assertIn("AHUD::OnHUDPostRender.AddStatic", CPP)
        self.assertIn("AHUD::OnHUDPostRender.Remove", CPP)
        self.assertIn("Fotogramma != GFrameCounter", CPP)
        self.assertIn("P->TestStep != 83", CPP)
        self.assertIn("PC->GetHUD() != Hud", CPP)
        self.assertEqual(CPP.count("::RequestScreenshot("), 1)
        richiesta = CPP.index("::RequestScreenshot(")
        for condizione in ("!bChiaro", "Camera->PendingViewTarget.Target", "Camera->FadeAmount > 0.f",
                           "Indice == 0 && !Incontro", "Corpo.Intersect(Culla)", "ProjectWorldLocationToScreen",
                           "Parte->IsHidden()", "SM_CullaCenere", "Abel->bDead", "Servo->bDead",
                           "Indice >= 2 && Indice <= 11", "!bRegia", "Vista->GetOwner() != GM",
                           "Pezzi != 14", "IsScreenshotRequested()", "FileExists"):
            self.assertLess(CPP.index(condizione), richiesta)
        self.assertLess(richiesta, CPP.index("Serie.Richieste |="))
        self.assertIn("bool GolaFotoVarnRichiesta(AGolaGameMode* GM, int32 Indice)", CPP)
        self.assertIn("Indice >= 0 && Indice <", CPP)


def verifica_abel(righe, sessione, w, h):
    prefisso = f"[ABEL_FOTO] id={sessione} "
    viste = [r.partition(prefisso)[2].strip() for r in righe if prefisso in r]
    if len(viste) != 2:
        raise ValueError("Occorrono le due misure di Abel nella stessa sessione")
    for indice, misura in zip((0, 15), viste):
        m = re.fullmatch(rf"indice={indice} rig=1 dentro=1 libero=1 x=(\d+\.\d+) y=(\d+\.\d+)", misura)
        if not m or not (.05*w < float(m[1]) < .95*w and .08*h < float(m[2]) < .88*h):
            raise ValueError(f"Rig o centro visibile di Abel non verificato nello scatto {indice}")


class RiscontroAbel(unittest.TestCase):
    def test_due_inquadrature(self):
        a, b = [f"[ABEL_FOTO] id=ABC indice={i} rig=1 dentro=1 libero=1 x=461.5 y=242.4" for i in (0, 15)]
        verifica_abel([a, b], "ABC", 960, 540)
        for negativo in ([], [a], [b,a], [a,a,b], [a,b.replace("ABC","DEF")],
                         [a,b.replace("rig=1","rig=0")], [a,b.replace("libero=1","libero=0")],
                         [a,b.replace("dentro=1","dentro=0")], [a,b.replace("461.5","950.0")]):
            with self.assertRaises(ValueError):
                verifica_abel(negativo, "ABC", 960, 540)


def verifica_reale():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registro", type=Path, required=True)
    parser.add_argument("--mappa", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "Tools"))
    from verifica_foto_varn import leggi_serie, controlla_file
    try:
        righe = args.registro.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        nomi = leggi_serie(righe, args.mappa)
        sessione = nomi[0].split("_")[1]
        tag = "[QUADRO83] id=" + sessione + " "
        dati = [r.partition(tag)[2].strip() for r in righe if tag in r]
        misure = [re.fullmatch(r"indice=(\d+) hud_min=(\d+\.\d+) nero=(\d+\.\d+)", d)
                  for d in dati if d.startswith("indice=")]
        if (not all(misure) or [int(m[1]) for m in misure] != [int(n.split("_")[2]) for n in nomi]
                or any(float(m[2]) < 1.45 or float(m[3]) != 0 for m in misure)):
            raise ValueError("Prova della dissolvenza mancante o fuori sequenza")
        w, h = controlla_file(args.registro.parent.parent / "Foto", nomi)
        verifica_abel(righe, sessione, w, h)
        quadri = [d for d in dati if d.startswith("culla=")]
        if len(quadri) != 1 or not quadri[0].startswith(f"culla=modello schermo={w}x{h} Abel="):
            raise ValueError("Culla dettagliata non documentata o formato diverso")
        if not any("[CUORE83] esito=" in r for r in righe) or any(
                "[COLLAUDO] KO" in r and "Finale" in r for r in righe):
            raise ValueError("Esito assistito assente o negativo")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Prova insufficiente. {exc}\n")
    print(f"{len(nomi)} richieste e PNG coerenti. Verificare a vista tutti i fotogrammi.")
    print(quadri[0])


if __name__ == "__main__":
    if "--registro" in sys.argv:
        verifica_reale()
    else:
        unittest.main()
