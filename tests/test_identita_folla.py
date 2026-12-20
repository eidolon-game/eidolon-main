"""Casi sintetici. Eseguire con python -B tests/test_identita_folla.py."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
from verifica_identita_folla import analisi, main


BASE = "[OSS_BASE] frame=1 piano=0"


def vis(f, tipo, a, b, prima="Lino", dopo="Lino", corpo="X", occluso=False):
    motivo = "occlusione esito=incerto" if occluso else "fuori_quadro esito=atteso"
    return (f"[OSS_VIS] frame={f} tipo={tipo} id={corpo} motivo={motivo} "
            f"gruppo=personaggio agente0={a} agente1={b} modello0={prima} modello1={dopo} "
            f"vista0=0 vista1={-1 if occluso else 0} da=0,0,0 a=1,0,0 cam=0,0,0 "
            f"yaw=0 pitch=0 giro=0 t={f / 10} piano=0")


ESCE = vis(2, "sparisce", 0, -1)
TORNA = vis(3, "ricompare", -1, 0)
CAMBIA = vis(3, "ricompare", -1, 0, dopo="Lana", corpo="Y", occluso=True)


class IdentitaFolla(unittest.TestCase):
    def test_indice_zero_cambio_corpo_e_occlusione(self):
        r = analisi([BASE, ESCE, CAMBIA])
        self.assertEqual(r["codice"], 1)
        self.assertEqual(r["rientri"], dict(totale=1, altro_modello=1))
        self.assertEqual(r["rientri_occlusi"], r["rientri"])
        self.assertEqual(r["conteggi"]["senza_indice"], 0)
        e, = r["confronti"]
        self.assertEqual((e["agente"], e["corpo0"], e["corpo1"]), (0, "X", "Y"))
        self.assertEqual((e["da_riga"], e["riga"], e["esito"]), (2, 3, "incerto"))

    def test_ricambio_fra_due_agenti_non_e_un_difetto(self):
        cambio = vis(2, "ricambio", 3, 4, dopo="Lana")
        r = analisi([BASE, cambio])
        self.assertEqual((r["conteggi"]["ricambi"], r["codice"]), (1, 3))
        self.assertEqual(r["conteggi"]["ricambi_con_modello_diverso"], 1)
        uguale = analisi([BASE, vis(2, "ricambio", 3, 4)])
        self.assertEqual(uguale["conteggi"]["ricambi_con_modello_diverso"], 0)
        self.assertFalse(r["confronti"])
        r = analisi([BASE, cambio, vis(3, "ricambio", 4, 3, prima="Lana")])
        self.assertEqual(r["codice"], 0)
        self.assertEqual(r["conteggi"]["ricambi"], 2)
        self.assertEqual(r["rientri"], dict(totale=1, altro_modello=0))
        self.assertEqual(r["confronti"][0]["agente"], 3)

    def test_rientro_nascosto_in_un_ricambio(self):
        r = analisi([BASE, ESCE, vis(3, "ricambio", 7, 0, "Lana", "Lana", "Z")])
        self.assertEqual(r["codice"], 1)
        self.assertEqual(r["confronti"][0]["modello0"], "Lino")
        self.assertEqual(r["rientri_occlusi"]["totale"], 0)

    def test_nuova_base_anche_sullo_stesso_piano(self):
        r = analisi([BASE, ESCE, BASE, CAMBIA])
        self.assertEqual((r["conteggi"]["scene"], r["codice"]), (2, 3))
        self.assertFalse(r["confronti"])
        r = analisi([BASE, ESCE, TORNA, BASE, ESCE, TORNA], 2)
        self.assertEqual(r["codice"], 0)
        self.assertEqual([x["base"] for x in r["confronti"]], [1, 4])

    def test_piano_diverso_e_nemici_esclusi(self):
        r = analisi([BASE, ESCE, BASE.replace("piano=0", "piano=1"),
                     CAMBIA.replace("piano=0", "piano=1"), BASE,
                     CAMBIA.replace("personaggio", "nemico")])
        self.assertEqual(r["codice"], 3)
        self.assertEqual((r["conteggi"]["fuori_soglia"], r["conteggi"]["altri_gruppi"]), (1, 1))
        self.assertRaises(ValueError, analisi, [BASE, ESCE, TORNA.replace("piano=0", "piano=1")])

    def test_identita_anonime_non_unite_per_corpo(self):
        r = analisi([BASE, vis(2, "sparisce", -1, -1),
                     vis(3, "ricompare", -1, -1, dopo="Lana")])
        self.assertEqual(r["conteggi"]["senza_indice"], 2)
        self.assertEqual(r["codice"], 3)
        self.assertFalse(r["cambi_diretti"])

    def test_modello_sconosciuto_non_costituisce_copertura(self):
        r = analisi([BASE, ESCE, vis(3, "appare", -1, 0, "None", "None", "Y")])
        self.assertEqual(r["conteggi"]["senza_modello"], 1)
        self.assertEqual(r["codice"], 3)
        self.assertFalse(r["confronti"])

    def test_assegnazione_conservata_da_nascosto(self):
        r = analisi([BASE, vis(2, "sparisce", 3, 3), vis(3, "ricompare", 3, 3, dopo="Lana")])
        self.assertEqual(r["rientri"], dict(totale=1, altro_modello=1))

    def test_cambio_diretto_separato_dai_rientri(self):
        r = analisi([BASE, vis(2, "modello", 3, 3, dopo="Lana")])
        self.assertEqual(r["codice"], 1)
        self.assertFalse(r["copertura_sufficiente"])
        self.assertEqual(len(r["cambi_diretti"]), 1)
        self.assertFalse(r["confronti"])

    def test_minimo_e_priorita_del_difetto(self):
        for righe in ([], [BASE], [ESCE, TORNA], [BASE, TORNA], [BASE, ESCE, TORNA]):
            self.assertEqual(analisi(righe, 2)["codice"], 3)
        self.assertEqual(analisi([ESCE, CAMBIA])["conteggi"]["senza_base"], 2)
        self.assertEqual(analisi([BASE, ESCE, TORNA], 1)["codice"], 0)
        r = analisi([BASE, ESCE, CAMBIA], 2)
        self.assertEqual(r["codice"], 1)
        self.assertFalse(r["copertura_sufficiente"])
        self.assertRaises(ValueError, analisi, [], 0)

    def test_incoerenze_non_promosse(self):
        r = analisi([BASE, ESCE, TORNA, vis(4, "appare", -1, 0, corpo="Y")])
        self.assertEqual(r["codice"], 2)
        self.assertTrue(r["anomalie"])
        self.assertFalse(r["confronti"])
        for e in (TORNA + " sintetico=1", TORNA + " agente0=8", TORNA.replace("agente1=0", "agente1=-2"),
                  TORNA.replace("agente0=-1", ""), TORNA.replace("modello1=Lino", ""),
                  TORNA.replace("frame=3", "frame=1"), "??? [OSS_VIS] incompleto"):
            with self.subTest(e=e):
                self.assertRaises(ValueError, analisi, [BASE, ESCE, e])

    def test_cli_json_e_codici(self):
        for fine, soglia, atteso in ((TORNA, 1, 0), (CAMBIA, 1, 1), (TORNA, 0, 2), (TORNA, 2, 3)):
            testo = "\n".join((BASE, ESCE, fine))
            out, err = StringIO(), StringIO()
            with patch.object(Path, "open", return_value=StringIO(testo)), redirect_stdout(out), redirect_stderr(err):
                codice = main(["esempio.log", "--min-rientri", str(soglia), "--dettagli"])
            self.assertEqual(codice, atteso)
            dati = json.loads(err.getvalue() if codice == 2 else out.getvalue())
            self.assertEqual(dati["codice"], codice)
            if codice != 2:
                self.assertEqual(len(dati["confronti"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
