"""Casi sintetici. GOLA_LOG_INCAGLIO indica il registro storico facoltativo."""
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
from leggi_incagli import analizza


NOTA = ("[2026.12.20-03.09.00:123][ 10]LogTemp: Warning: [PARTITA] [  6.6s piano 1] "
        "BLOCCATO a (599,-12108,93) verso (5460,-7280) — nemico [percorso 0 punti → griglia]")
URTO = ("LogTemp: Display: [INCAGLIO] id=1 t=6.6 piano=1 esito=bloccante canale=2 "
        "sonda_cm=120.00 urto_cm=3.10 guida=wp passo=(780.0,-12108.0) passo_cm=181.00 "
        "meta_cm=6851.00 celle=80,31,1/81,31,1/99,50,1 nav=[percorso 0 punti → griglia] "
        "aggiorna_s=0.25 attore=Muro_12 uid=4512 componente=Corpo item=28 mesh=/Game/Muro.Muro "
        "modello=None normale_z=0.00")
VUOTO = (URTO.replace("bloccante", "nessuno").replace("3.10", "-1.00").split("attore=")[0]
         + "attore=None uid=0 componente=None item=-1 mesh=None modello=None normale_z=0.00")


class Incagli(unittest.TestCase):
    def test_sintetico(self):
        r = analizza([NOTA, URTO])["blocchi"][0]
        self.assertEqual((r["causa"], r["uid"], r["item"]), ("ostacolo_candidato", 4512, 28))
        self.assertEqual((r["celle"][1], r["urto_cm"]), ("81,31,1", 3.1))

    def test_senza_prova(self):
        for righe in ([NOTA], [NOTA, VUOTO],
                      [NOTA, URTO.replace("bloccante", "sovrapposizione").replace("3.10", "0.00")],
                      [NOTA, VUOTO.replace("nessuno", "senza_direzione").replace("120.00", "0.00")
                       .replace("181.00", "0.00")]):
            self.assertEqual(analizza(righe)["blocchi"][0]["causa"], "incerta")
        self.assertFalse(analizza(["[RAGGIUNGIBILE] piano 1: uscita si"])["blocchi"])

    def test_non_attribuire_a_un_altro_blocco(self):
        for caso in ([URTO], [NOTA, URTO, URTO], [NOTA, URTO[:-9]], [NOTA, URTO.replace("6.6", "6.7")],
                     [NOTA, URTO.replace("id=1", "id=2")], [NOTA, URTO.replace("piano=1", "piano=2")],
                     [NOTA, URTO.replace("0 punti", "2 punti")], [NOTA, URTO.replace("3.10", "130.00")],
                     [NOTA, URTO.replace("bloccante", "nessuno")],
                     [NOTA, "[PARTITA] [ 10.1s piano 1] FINE: piano raggiunto 1, blocchi 0, monete 1"]):
            with self.assertRaises(ValueError):
                analizza(caso)

    @unittest.skipUnless(os.environ.get("GOLA_LOG_INCAGLIO"), "Registro lg18 non indicato")
    def test_lg18_precedente_alla_sonda(self):
        with Path(os.environ["GOLA_LOG_INCAGLIO"]).open(encoding="utf-8-sig") as f:
            rapporto = analizza(f)
        self.assertTrue(rapporto["fine_osservata"])
        self.assertEqual(len(rapporto["blocchi"]), 1)
        b = rapporto["blocchi"][0]
        self.assertEqual((b["riga"], b["t"], b["verso"]), (1916, 6.6, "nemico"))
        self.assertEqual((b["esito"], b["causa"]), ("diagnosi_assente", "incerta"))


if __name__ == "__main__":
    unittest.main()
