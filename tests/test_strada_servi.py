"""Profili sintetici di selciato e prove sui limiti della verifica diretta.

Il confronto distingue una rampa reale dalla corda fra gli estremi.
Le collisioni del quartiere sono da verificare nel gioco.
"""
from pathlib import Path
import math
import unittest

CPP = (Path(__file__).resolve().parents[1] / "Source/LaGola/GolaVarchiServi.cpp").read_text(encoding="utf-8-sig")


def selciato(x):
    # La piazza si raccorda in modo continuo a un ripiano più basso.
    u = min(1., max(0., (x-140.)/920.))
    return 1545.-310.*u*u*(3.-2.*u)


def diretto(d, cambia, estremo=0., soglia=None):
    n = math.ceil(d/105.)
    prima = selciato(0.)+92.
    for i in range(1, n+1):
        x = i*d/n
        h = selciato(x)
        norm = 1./math.hypot(1., (selciato(x+.1)-selciato(x-.1))/.2)
        letto = cambia(x, h)
        if letto is None or abs(letto-h)>68.:
            return "suolo"
        if norm < .84:
            return "pendio"
        z = letto+92.+40.*(1./norm-1.)
        if abs(z-prima)>70. or (i==n and abs(z-(h+92.+estremo))>55.):
            return "pendio"
        if soglia is not None and x-d/n<soglia<=x:
            return "ostacolo"
        prima = z
    return "aperto"


class Tratto(unittest.TestCase):
    def test_strada_con_raccordo(self):
        for d in range(1300,2001,10):
            # La vecchia corda rifiuta varie rampe senza buche.
            n = math.ceil(d/220.)
            scarto = max(abs(selciato(i*d/n)-(selciato(0.)+(selciato(d)-selciato(0.))*i/n))
                         for i in range(n+1))
            if d>=1620.:
                self.assertGreater(scarto,75.)
            self.assertEqual(diretto(d, lambda x,h:h), "aperto")

    def test_buca_non_colmata_ne_massicciata_immaginaria(self):
        for d in range(1300,2001,20):
            for centro in range(150,d-120,95):
                manca = lambda x,h:None if abs(x-centro)<58 else h
                alto = lambda x,h:h+72 if abs(x-centro)<58 else h
                self.assertEqual(diretto(d,manca),"suolo")
                self.assertEqual(diretto(d,alto),"suolo")

    def test_testata_e_arrivo_sospeso(self):
        for d in (1300.,1470.,1815.,2000.):
            self.assertEqual(diretto(d,lambda x,h:h,56.),"pendio")
            for x in (4.,211.,565.,873.,d-2):
                self.assertEqual(diretto(d,lambda x,h:h,soglia=x),"ostacolo")

    def test_posizione_e_spazio(self):
        for s in ("D / 105.","FMath::Abs(Suolo.ImpactPoint.Z-Piano) > 68.",
                  "Suolo.ImpactNormal.Z < .84","FMath::Abs(Prossimo.Z-Ultimo.Z) > 70.",
                  "FMath::Abs(Prossimo.Z-A.Z) > 55.","FCollisionShape::MakeCapsule(40.f,76.f)",
                  "Rialzo(0.,0.,14.)","Candidati.Sort(","Limite+4","SetAllowPartialPaths(false)",
                  "rete=%d senza_terra=%d vista=%d distanti=%d suolo=%d pendio=%d ostacoli=%d"):
            self.assertIn(s,CPP)
        self.assertLess(CPP.index("Candidati.Sort"),CPP.index("Nav->TestPathSync"))
        self.assertLess(CPP.index("Nav->TestPathSync"),CPP.index("!TrattoDiretto(Mondo"))
        self.assertLess(CPP.index("!TrattoDiretto(Mondo"),CPP.index("Uscite.Emplace"))


if __name__=="__main__":
    unittest.main()
