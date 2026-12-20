"""Prove locali della sola navigazione automatica.
python -B tests/test_discesa_scale.py -v
GOLA_LOG_PARTITA facoltativo per l'analisi di una traccia reale.
GOLA_REPO_BASE facoltativo per confrontare la base git in sola lettura.
"""
from pathlib import Path
import math
import os
import re
import subprocess
import unittest

REL = "Source/LaGola/GolaTest.cpp"
ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / REL).read_text(encoding="utf-8-sig")
QA = SRC.split("// -partitasec=", 1)[1].split("if (NoteT <= 0.f)", 1)[0]


def traccia(path):
    righe = Path(path).read_text(encoding="utf-8-sig", errors="replace").splitlines()
    def primo(pattern, dopo=0):
        for i, line in enumerate(righe[dopo:], dopo+1):
            m = re.search(pattern, line)
            if m:
                return i, m
        raise AssertionError(f"Evento non trovato dopo riga {dopo}: {pattern}")

    raggiunto, _ = primo(r"\[RAGGIUNGIBILE\] piano 1: caselle (\d+)/\1, uscita si")
    chiave, _ = primo(r"\[PARTITA\].*piano 1\].*chiave 1,")
    sent, s = primo(r"\[ANOMALIA\].*spinge ma non si muove.*pos \((-?\d+) (-?\d+) (-?\d+)\) vel 0 .*a terra 1 .*fermo ([\d.]+)s", chiave)
    blocco, b = primo(r"\[PARTITA\] \[\s*([\d.]+)s piano 1\] BLOCCATO a \((-?\d+),(-?\d+),(-?\d+)\) verso \((-?\d+),(-?\d+)\).*scale \[percorso 0 punti .*griglia\]", sent)
    fine, f = primo(r"\[PARTITA\] \[\s*([\d.]+)s piano 1\] FINE:.*blocchi (\d+)", blocco)
    p = tuple(map(int, b.group(2, 3, 4)))
    goal = tuple(map(int, b.group(5, 6)))
    if tuple(map(int, s.group(1, 2, 3))) != p:
        raise AssertionError("Sentinella e navigazione riferite a posizioni diverse")
    return dict(righe=(raggiunto, chiave, sent, blocco, fine), fermo=float(s[4]),
                distanza_m=round(math.dist(p[:2], goal)/100, 2),
                tempo_residuo=round(float(f[1])-float(b[1]), 2), blocchi=int(f[2]),
                campioni_dopo=sum("[PERF]" in r for r in righe[blocco:fine-1]))


def deviazione(libero, guida=260):
    """Modello 2D indipendente. Asse X lungo la guida. Non esegue Unreal."""
    def tratto(a, b):
        n = max(1, math.ceil(abs(b-a)/40))
        return all(libero(a+(b-a)*j/n, a+(b-a)*(j+1)/n) for j in range(n))

    avanti = min(260, guida)
    if avanti < 80:
        return []
    for indietro in (0, 100):
        base = complex(-indietro, 0)
        if indietro and not tratto(0j, base):
            continue
        for scarto in (100, -100, 180, -180, 260, -260):
            lato = base + scarto*1j
            uscita = avanti + scarto*1j
            if tratto(base, lato) and tratto(lato, uscita):
                return ([base] if indietro else []) + [lato, uscita]
    return []


def scatola(x0, x1, y0, y1):
    """Capsula in pianta di raggio 38 cm. Segmenti ortogonali."""
    def libero(a, b):
        dx = max(0, x0-max(a.real,b.real), min(a.real,b.real)-x1)
        dy = max(0, y0-max(a.imag,b.imag), min(a.imag,b.imag)-y1)
        return math.hypot(dx, dy) > 38
    return libero


class DiscesaScale(unittest.TestCase):
    @unittest.skipUnless(os.getenv("GOLA_LOG_PARTITA"), "registro esterno facoltativo")
    def test_traccia(self):
        dati = traccia(os.environ["GOLA_LOG_PARTITA"])
        print(dati)
        self.assertGreaterEqual(dati["fermo"], 4)
        self.assertGreater(dati["distanza_m"], 140)
        self.assertTrue(0 < dati["tempo_residuo"] < 1)
        self.assertEqual(dati["campioni_dopo"], 0)
        self.assertEqual(dati["blocchi"], 1)

    def test_ostacolo_e_lato_chiuso(self):
        cassa = scatola(39, 130, -40, 40)
        self.assertFalse(cassa(0j, 260+0j))
        self.assertEqual(deviazione(cassa), [100j, 260+100j])
        self.assertEqual(deviazione(lambda a,b: b.imag <= 0 and cassa(a,b)), [-100j, 260-100j])

    def test_arretramento(self):
        gabbia = [scatola(39, 150, -30, 30), scatola(-30, 40, 50, 90), scatola(-30, 40, -90, -50)]
        percorso = deviazione(lambda a,b: all(box(a,b) for box in gabbia))
        self.assertEqual(percorso, [-100+0j, -100+180j, 260+180j])

    def test_muro_buco_o_guida_vicina(self):
        self.assertEqual(deviazione(scatola(39, 70, -400, 400)), [])
        self.assertEqual(deviazione(lambda a,b: not (60 < b.real < 110)), [])
        self.assertEqual(deviazione(lambda a,b: True, 60), [])
        self.assertEqual(deviazione(lambda a,b: True, 165)[-1].real, 165)

    def test_vincoli(self):
        nav = QA.split("const FVector To = Goal - GetActorLocation();", 1)[1]
        self.assertNotRegex(nav, r"SetActorLocation|Teleport|EnterFloor|LaunchCharacter|SetActorTransform")
        for marker in ("GM->IsWalkableWorld(MzPiede)", "IsWalkable(MzSuolo)", "SweepTestByChannel",
                       "StuckT > 4.f", "StuckN++;", "bQaMovimentoRichiesto && Dist > 200.f",
                       "GM->CurrentFloor != MzPianoScale", "PartitaT >= MzFineAggiro",
                       "!Goal.Equals(MzMetaScale", "MzAggiroScale.Last()", "Inj(IA_Move, FVector(0, 1, 0))"):
            self.assertIn(marker, nav)
        self.assertLess(nav.index("StuckN++;"), nav.index("MzAggiroScale.Add("))

    @unittest.skipUnless(os.getenv("GOLA_REPO_BASE"), "base git facoltativa")
    def test_perimetro(self):
        base = subprocess.check_output(["git", "-C", os.environ["GOLA_REPO_BASE"],
                                        "show", "04d339a67d7ce5d641db2e0023589bc7e7c0c0be:"+REL]).decode("utf-8-sig")
        prima = "static FString PathInfo; PathT -= Dt;"
        dopo = "else StuckT = 0.f;"
        self.assertEqual(base.split(prima)[0], SRC.split(prima)[0])
        self.assertEqual(base.rsplit(dopo,1)[1], SRC.rsplit(dopo,1)[1])
        for token in ("GolaPassoGriglia(", "Inj(IA_Move,", "Inj(IA_Interact,", "Inj(IA_Attack,",
                      "GM->SaveGame(", "GM->EnterFloor(", "GM->LoadGame(", "FINE: piano raggiunto"):
            self.assertEqual([x for x in base.splitlines() if token in x],
                             [x for x in SRC.splitlines() if token in x])
        self.assertEqual(SRC.count("SetActorLocation("), base.count("SetActorLocation(")-1)


if __name__ == "__main__":
    unittest.main()
