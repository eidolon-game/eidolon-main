"""Vincoli di integrazione del risveglio assistito e dell'anticipo al Fondo."""
from pathlib import Path
import unittest

SRC = Path(__file__).resolve().parents[1] / "Source" / "LaGola"
def leggi(nome):
    return (SRC / nome).read_text(encoding="utf-8")

class Innesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tick = leggi("GolaTest.cpp").split("void AGolaCharacter::PartitaTick(", 1)[1]
        cls.prova = tick.split('TEXT("provarisveglio")', 1)[1].split("#endif", 1)[0]

    def test_isolamento(self):
        p = self.prova
        self.assertIn("PartitaT = -1.f;", p)
        self.assertIn('TEXT("LaGola_QA_%d")', p)
        self.assertIn("MzIdRito <= 0", p)
        self.assertLess(p.index("DoesSaveGameExist"), p.index("GM->EnterFloor"))
        self.assertNotIn("->SaveGame(", p)
        self.assertNotIn("->EnterCity(", p)
        self.assertNotIn("DeleteGame", p)

    def test_morte_del_gioco(self):
        p = self.prova.split('TEXT("ko_slot_occupato")')[1]
        punti = ["GM->RitoPianoPenale = 1", "GM->EnterFloor(1)", "GM->Flags.Add(MzSegnoRito)",
                 'TEXT("prima")', "HP = 0.f", "Die();", "LoadGameFromSlot",
                 "MzRitoDisco->Flags.Contains", 'TEXT("salvato")']
        self.assertEqual([p.index(x) for x in punti], sorted(p.index(x) for x in punti))
        for campo in ("HP", "MaxHP", "Monete", "Lacer"):
            self.assertIn(f"MzRitoDisco->{campo} != {campo}", p)
        self.assertIn('SaveGame(TEXT("Risveglio a Soglia"))', leggi("GolaCharacter.cpp"))

    def test_lettura_senza_secondo_ingresso(self):
        r = self.prova.split("if (bMzLeggiRito)", 1)[1].split("DoesSaveGameExist", 1)[0]
        self.assertIn("!GM->LoadGame() || !MzRitoIntegro()", r)
        self.assertIn('return MzFermaRito(TEXT("letto"));', r)
        for azione in ("EnterFloor(", "SaveGame(", "RitoPianoPenale =", "HP =", "Monete ="):
            self.assertNotIn(azione, r)
        self.assertIn('TEXT("rileggipartita"))) return;', leggi("GolaGameMode.cpp"))

    def test_anticipo_al_fondo(self):
        f = leggi("GolaFinale.cpp")
        self.assertEqual(f.count("GolaVarnPrepara(this);"), 1)
        self.assertLess(f.index("FinFase = 1;"), f.index("GolaVarnPrepara(this);"))
        self.assertLess(f.index("GolaVarnPrepara(this);"), f.index("MzBaseCulla"))
        self.assertIn("void GolaVarnPrepara(AGolaGameMode* GM)", leggi("GolaVarn.cpp"))

if __name__ == "__main__":
    unittest.main()
