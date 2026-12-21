"""Prove dei segnali di ingresso. Le coordinate sono sintetiche."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tools"))
from verifica_ingressi_servi import controlla

PROPOSTA = ("[VARCHI] frame=605 casa=0 x=-890.0 y=870.3 z=614.5 "
            "distanza_cm=1442 via=1 margine_cm=120.0")
INGRESSO = ("[SERVO] frame=605 id=GolaFoe_20 casa=0 x=-890.0 y=870.3 z=614.5 "
            "scarto_cm=0.00 aria_cm=2.00")
EVENTO = ("[OSS_VIS] frame=606 tipo=appare id=GolaFoe_20 motivo=fuori_quadro "
          "esito=atteso gruppo=nemico vista0=0 vista1=0 piano=0")
SERIE = "\n".join(("LogTemp: Display: "+r) for r in (PROPOSTA, INGRESSO, EVENTO))


class Varchi(unittest.TestCase):
    def test_incrocio_e_proposte_non_usate(self):
        dati = [PROPOSTA.replace("890.0", "460.0"), PROPOSTA, INGRESSO, EVENTO]
        self.assertEqual(controlla(dati), dict(ingressi=1, casa=0, navigazione=1, proposte_scartate=1))

    def test_casa(self):
        dati = SERIE.replace("casa=0", "casa=1").replace("via=1", "via=0").replace("1442","5601")
        self.assertEqual(controlla(dati.splitlines())["casa"], 1)

    def test_rifiuta_omissioni(self):
        righe = SERIE.splitlines()
        for i in range(len(righe)):
            with self.assertRaises(ValueError):
                controlla(righe[:i] + righe[i+1:])

    def test_rifiuta_teletrasporto_visibile_o_fuori_tempo(self):
        for da, a in (("appare", "salta"), ("vista1=0","vista1=1"), ("atteso", "sospetto"),
                      ("fuori_quadro","occlusione"), ("606", "611"), ("606", "604"),
                      ("aria_cm=2","aria_cm=-999"), ("aria_cm=2","aria_cm=6"),
                      ("scarto_cm=0", "scarto_cm=11"), ("margine_cm=120", "margine_cm=-2"),
                      ("1442","1142"), ("1442","2642"), ("via=1","via=2"),
                      ("z=614.5","z=nan"), ("casa=0", "casa=1"), ("GolaFoe_20","GolaFoe_42")):
            with self.subTest(da=da,a=a), self.assertRaises(ValueError):
                controlla(SERIE.replace(da,a,1).splitlines())

    def test_rifiuta_duplicati_o_arresto(self):
        for finale in [INGRESSO, EVENTO, EVENTO.replace("appare","salta").replace("atteso","sospetto"),
                       "Fatal error: prova interrotta"]:
            with self.assertRaises(ValueError):
                controlla(SERIE.splitlines()+[finale])

    def test_vincoli_motore(self):
        cpp = (ROOT / "Source/LaGola/GolaVarchiServi.cpp").read_text(encoding="utf-8-sig")
        for testo in ("GolaStagnoDentro", "GM->GolaRaggio+225.", "ProssimoAsse", "GolaTerrenoAltezza",
                      "SetAllowPartialPaths(false)", "GetScaledCapsuleHalfHeight", "SweepTestByChannel",
                      "OverlapBlockingTestByChannel", "Verifiche<28", "[SERVO] frame=", "[VARCHI] frame="):
            self.assertIn(testo, cpp)
        self.assertNotRegex(cpp, "SpawnActor|SetActorLocation|TeleportTo|FRand|SetActorHiddenInGame")


if __name__ == "__main__":
    unittest.main()
