"""Prove sintetiche del lettore, senza motore. python -B tests/test_trama01_percorso.py"""
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "Tools/verifica_percorso.py"
SPEC = importlib.util.spec_from_file_location("trama01_percorso", SOURCE)
vp = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vp)


def eventi(ramo="brucia", offerta=False, avvio="nuova_partita"):
    # Oracolo indipendente dal generatore del lettore.
    e = ["inizio " + avvio]
    for blocco in range(1, 11):
        ultimo = blocco * 10
        for n in range(ultimo - 9, ultimo + 1):
            e += [f"ingresso {n}", f"chiave {n}"]
            if n == ultimo:
                e.append(f"tana_aperta {n}")
                e.append(ramo if n == 100 and ramo.startswith("ninna_") else f"padroni_sconfitti {n}")
            e.append(f"uscita_giocata {n}")
        if blocco in (2, 4, 6, 8):
            e += [f"avamposto {ultimo}", f"discesa_avamposto {ultimo}"]
    e += ["finale_fondo 101", "abel_prima_fase"]
    if offerta:
        e.append("offerta_accettata")
    if ramo.startswith("ninna_"):
        e.append("abel_seconda_fase")
    else:
        e += ["soglia_servi_superata", "gigante_qte 7/7", "finale_gigante", "vene 3/3", ramo]
        if not offerta:
            e.append("abel_riemerso")
    return e + ["abel_sconfitto", "fine finale_fatto"]


def righe(e, aiuto_da=None):
    return [f"id=t_01 seq={i} ms={(i-1)*100} aiuti={int(aiuto_da is not None and i >= aiuto_da)} evento={ev}"
            for i, ev in enumerate(e, 1)]


class Trama01(unittest.TestCase):
    def leggi(self, e, aiuto_da=None):
        a = vp.verifica_traccia(iter(righe(e, aiuto_da)))
        self.assertFalse(a["provenienza_verificata"])
        return a

    def rifiuta(self, e):
        a = self.leggi(e)
        self.assertEqual(a["stato"], "non_valida", a)
        self.assertFalse(a["percorso_verificabile"])
        self.assertFalse(a["sequenza_completa"])

    def test_quattro_rami_e_offerta(self):
        for ramo in ("ninna_nyx", "ninna_erebo", "brucia", "bevi"):
            for offerta in ([False, True] if ramo == "bevi" else [False]):
                with self.subTest(ramo=ramo, offerta=offerta):
                    a = self.leggi(eventi(ramo, offerta))
                    self.assertTrue(a["percorso_verificabile"])
                    self.assertTrue(a["sequenza_completa"])
                    self.assertEqual(a["modalita"], "manuale")
                    self.assertEqual(a["ramo"], ramo)
                    self.assertFalse(a["storica"])
                    self.assertEqual(a["offerta_accettata"], offerta)

    def test_storica_completa_non_inventa_la_scelta(self):
        e = eventi("cuore_acceso")
        self.assertEqual(list(vp.percorso_atteso()), e)
        a = self.leggi(e)
        self.assertTrue(a["storica"])
        self.assertIsNone(a["ramo"])
        self.assertTrue(a["percorso_verificabile"])
        self.rifiuta(eventi("cuore_acceso", True))

    def test_troncamenti_e_omissioni_rinumerate(self):
        for e in (eventi("cuore_acceso"), eventi("bevi", True), eventi("ninna_nyx")):
            for i in range(len(e) - 10, len(e)):
                self.assertFalse(self.leggi(e[:i])["percorso_verificabile"])
                # Togliere l'offerta da bevi lascia mancante anche la riemersione.
                self.assertFalse(self.leggi(e[:i] + e[i+1:])["percorso_verificabile"])
        for tappa in ("ingresso 1", "chiave 14", "tana_aperta 20", "padroni_sconfitti 90",
                      "avamposto 60", "discesa_avamposto 80", "uscita_giocata 100"):
            e = eventi()
            e.remove(tappa)
            self.rifiuta(e)

    def test_ninna_esclude_gigante_e_offerta(self):
        for ramo in ("ninna_nyx", "ninna_erebo"):
            self.rifiuta(eventi(ramo, True))
            e = eventi(ramo)
            i = e.index(ramo)
            self.rifiuta(e[:i] + ["padroni_sconfitti 100"] + e[i:])
            self.rifiuta(e[:i] + ["ninna_erebo", "ninna_nyx"] + e[i+1:])
            self.rifiuta(e[:i+1] + eventi()[i+1:])
            self.rifiuta(eventi()[:i+1] + e[i+1:])
            self.rifiuta(e[:-2] + ["gigante_qte 7/7"] + e[-2:])

    def test_offerta_e_riemersione(self):
        self.rifiuta(eventi("brucia", True))
        e = eventi("bevi", True)
        self.rifiuta(e[:-2] + ["abel_riemerso"] + e[-2:])
        i = e.index("offerta_accettata")
        self.rifiuta(e[:i] + ["offerta_accettata"] + e[i:])
        e[i], e[i+1] = e[i+1], e[i]
        self.rifiuta(e)
        for ramo in ("brucia", "bevi"):
            e = eventi(ramo)
            e.remove("abel_riemerso")
            self.rifiuta(e)

    def test_avvii_e_aiuti_tardivi(self):
        for avvio, modo in (("guidata", "guidata"), ("prova", "assistita")):
            a = self.leggi(eventi("ninna_erebo", avvio=avvio))
            self.assertEqual(a["avvio"], avvio)
            self.assertEqual(a["stato"], modo)
            self.assertTrue(a["sequenza_completa"])
            self.assertFalse(a["percorso_verificabile"])
            self.assertEqual(a["ramo"], "ninna_erebo")
        for avvio in ("nuova_partita", "guidata"):
            e = eventi("bevi", True, avvio)
            for i in (1, 4, len(e)):
                a = self.leggi(e, i)
                self.assertEqual(a["modalita"], "assistita")
                self.assertEqual(a["prima_assistenza"], i)
                self.assertEqual(a["ramo"], "bevi")
                self.assertFalse(a["percorso_verificabile"])

    def test_controlla_anche_dopo_aiuto(self):
        e = eventi("brucia")
        self.assertEqual(self.leggi(e[:-1], 3)["stato"], "parziale")
        self.assertEqual(self.leggi(e + ["fine finale_fatto"], 3)["stato"], "non_valida")
        for prima, dopo in (("aiuti=1", "aiuti=0"), ("id=t_01", "id=t_02"),
                            ("seq=9", "seq=8"), ("ms=800", "ms=0"),
                            ("aiuti=1", "aiuti=-1"), ("aiuti=1", "aiuti=00"),
                            ("aiuti=1", "aiuti=" + "9"*5000)):
            r = righe(e, 3)
            r[8] = r[8].replace(prima, dopo)
            self.assertEqual(vp.verifica_traccia(r)["stato"], "non_valida", prima)

    def test_riprese_senza_credito_per_il_prefisso(self):
        for ramo in ("brucia", "ninna_nyx", "bevi"):
            e = eventi(ramo)
            for meta in ("ingresso 1", "avamposto 40", "ingresso 100", "finale_fondo 101"):
                a = self.leggi(["inizio ripresa"] + e[e.index(meta):])
                self.assertTrue(a["ripresa"])
                self.assertEqual(a["stato"], "ripresa")
                self.assertTrue(a["fine_osservata"])
                self.assertFalse(a["sequenza_completa"])
                self.assertFalse(a["percorso_verificabile"])
                if ramo == "ninna_nyx" and meta == "finale_fondo 101":
                    self.assertIsNone(a["ramo"])
        self.assertFalse(self.leggi(["inizio ripresa"])["fine_osservata"])
        self.rifiuta(["inizio ripresa", "fine finale_fatto"])
        self.rifiuta(["inizio ripresa", "ingresso 99", "ingresso 100"])
        self.rifiuta(["inizio nuova_partita", "ingresso 100"])
        self.rifiuta(["inizio ripresa", "ingresso 80", "inizio nuova_partita"])

    def test_non_attribuisce_la_traccia_ai_log_ue(self):
        a = vp.analizza(righe(eventi()))
        self.assertFalse(a["vittoria_verificata"])
        self.assertEqual(a["stato"], "nessuna_prova")

    def test_codici_cli(self):
        for e, rc in ((eventi(), 0), (eventi("cuore_acceso")[:-1], 1),
                      (eventi(avvio="prova"), 1), (eventi(avvio="guidata"), 1),
                      (eventi(avvio="ripresa"), 1), (eventi("brucia", True), 2)):
            out = io.StringIO()
            with (patch.object(sys, "argv", ["verifica_percorso.py", "--traccia", "esempio.txt"]),
                  patch.object(Path, "open", return_value=io.StringIO("\n".join(righe(e)))),
                  redirect_stdout(out)):
                codice = vp.main()
            self.assertEqual(codice, rc)
            self.assertEqual(json.loads(out.getvalue())["percorso_verificabile"], rc == 0)


if __name__ == "__main__":
    unittest.main()
