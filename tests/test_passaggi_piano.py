"""Solo lettura. python -B tests/test_passaggi_piano.py -v
LG_QA_PASSAGGI può indicare la cartella Saved/QA_486911435 per le due prove reali.
"""
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
from verifica_passaggi_piano import analizza, leggi

QA = os.environ.get("LG_QA_PASSAGGI")
PARAM = "[PARTITA] durata 45 s, piani 1-1"
INIZIO = "[PARTITA] [  0.4s piano 1] scendo al piano 1"
CHIAVE = ("[2026.12.20-02.29.42:836][825]LogTemp: Warning: [PARTITA] "
          "[ 31.2s piano 1] vita 100/100, chiave 1, uccisi 3, nemico più vicino Ratto di sale a 12 m")
COSTRUITO = "[Gola] piano 2: 1471 caselle calpestabili, 34 mostri"
PERF = "[PERF] 03:29:16 fps 60 | gioco 4.0 ms | piano 2 (-106 -11588 94) | ms: HUD 1.0"
SOGLIA = PERF.replace("piano 2", "Soglia")
FINE = ("[PARTITA] [ 45.0s piano 1] FINE: piano raggiunto 1, nemici uccisi 3, "
        "morti 0, blocchi 0, monete 4")
FINE2 = FINE.replace("piano 1", "piano 2").replace("raggiunto 1", "raggiunto 2").replace("45.0", "44.0")
MORTE = "[PARTITA] [ 34.0s piano 1] MORTO"
SALTO = "[PARTITA] [ 75.1s piano 1] salto al piano 2 (giro dei biomi)"
ID = "9F1A" * 8


def passo(n, da, a, via, aiuti=0):
    return f"[PASSO_PIANO] id={ID} seq={n} aiuti={aiuti} da={da} a={a} via={via}"


ENTRA = passo(1, 0, 1, "gabbia")
PRENDI = passo(2, 1, 1, "chiave")
ESCI = passo(3, 1, 2, "uscita")


class RigheSimulate(unittest.TestCase):
    def parziale(self, *righe):
        esito = analizza(righe)
        self.assertFalse(esito["riscontro_completo"])
        self.assertFalse(esito["partita_manuale_certificata"])
        return esito

    def test_timeout_e_ingresso_diretto(self):
        r = self.parziale(PARAM + ", invulnerabile", INIZIO, CHIAVE.replace("chiave 1", "chiave 0"), FINE)
        self.assertEqual((r["accesso"], r["motivo_fine"]), ("diretto", "timeout"))
        self.assertIn("invulnerabile", r["aiuti"])
        self.assertFalse(r["prima_discesa_giocata"])
        self.assertFalse(r["chiave_1_osservata"])

    def test_indizi_non_bastano(self):
        self.assertEqual(self.parziale()["stato"], "nessuna_prova")
        r = self.parziale(PARAM, INIZIO, "[PARTITA] [  0.7s piano 1] caccio il portatore della chiave: Orco a 8 m",
                          "[RAGGIUNGIBILE] piano 1: caselle 1471/1471, uscita si",
                          "[PARTITA] [ 16.5s piano 1] NON RIESCO A COLPIRE Ratto (vita 16) — lo salto",
                          COSTRUITO)
        self.assertFalse(r["chiave_1_osservata"])
        self.assertFalse(r["aiuti"])
        self.assertNotIn("cambio_1_2_osservato", r["prove"])
        self.assertEqual(r["motivo_fine"], "incompleta")

    def test_campioni_senza_causa(self):
        for coda in ((PERF,), (COSTRUITO, FINE2)):
            r = self.parziale(PARAM, INIZIO, CHIAVE, *coda)
            self.assertTrue(r["piano_2_osservato_dopo_chiave"])
            self.assertFalse(r["uscita_1_2_giocata"])
        self.assertEqual(r["motivo_fine"], "limite_piano")
        self.assertFalse(self.parziale(PARAM, INIZIO, CHIAVE, FINE2)["piano_2_osservato_dopo_chiave"])
        r = self.parziale(PARAM, INIZIO, CHIAVE, SOGLIA)
        self.assertTrue(r["soglia_osservata_dopo_chiave"])
        self.assertFalse(r["ritorno_volontario"])

    def test_morte_e_ridiscesa(self):
        r = self.parziale(PARAM, INIZIO, CHIAVE, MORTE, SOGLIA,
                          "[PARTITA] [ 39.3s piano 1] riscendo al piano 1", PERF)
        self.assertEqual(r["morti"], 1)
        self.assertIn("rientro_automatico", r["aiuti"])
        self.assertFalse(r["ritorno_volontario"])
        self.assertFalse(r["piano_2_osservato_dopo_chiave"])

    def test_salto_automatico(self):
        r = self.parziale(INIZIO, CHIAVE, SALTO, COSTRUITO, PERF)
        self.assertIn("salto_automatico", r["aiuti"])
        self.assertIn("destinazione_salto", r["prove"])
        self.assertNotIn("cambio_1_2_osservato", r["prove"])

    def test_sentinella(self):
        caso = "[ANOMALIA] bloccato (spinge ma non si muove) | fermo 4.0s | ultima sicura (1 2 3) su 12"
        self.assertFalse(self.parziale(caso)["aiuti"])
        self.assertIn("riposizionamento_possibile", self.parziale(caso.replace("4.0s", "10.1s"))["aiuti"])
        self.assertIn("riposizionamento", self.parziale("[ANOMALIA] caduta | ultima sicura (1 2 3) su 2")["aiuti"])

    def test_miscelati_e_incoerenti(self):
        for dati in ((PARAM, INIZIO, FINE, PARAM), (PARAM, CHIAVE, INIZIO),
                     (PARAM, INIZIO, MORTE, FINE), (PARAM, FINE.replace("45.0", "20.1")),
                     ("[PARTITA] [  0.7s piano 1] ripresa verificata, rientro nel piano",),
                     ("[RIPRESA] id=3 letto=1 monete=1 livello=1 profondo=1 checkpoint=1 verifica=0",)):
            with self.subTest(dati=dati):
                self.assertEqual(self.parziale(*dati)["stato"], "non_valida")

    def test_protocollo_proposto_solo_sintetico(self):
        for ingresso in ("argano", "gabbia"):
            for via, piano in (("uscita", 2), ("corda", 0), ("pietra", 0)):
                r = analizza([passo(1, 0, 1, ingresso), PRENDI, passo(3, 1, piano, via)])
                self.assertTrue(r["riscontro_completo"])
                self.assertEqual(r["ritorno_volontario"], piano == 0)
                self.assertFalse(r["partita_manuale_certificata"])
        r = self.parziale(ENTRA, passo(2, 1, 0, "corda"))
        self.assertTrue(r["ritorno_volontario"])
        self.assertFalse(r["chiave_1_raccolta"])

    def test_protocollo_proposto_esclusioni(self):
        for dati in ((ENTRA, ESCI), (ENTRA, PRENDI, ESCI.replace(ID, "A"*32)),
                     (ENTRA, PRENDI, passo(3, 1, 2, "uscita", 1)),
                     (ENTRA, PRENDI, MORTE, ESCI), (ENTRA, PRENDI, SALTO, ESCI),
                     (ENTRA, PRENDI, ESCI, ESCI), (ENTRA, PRENDI, ESCI, "Fatal error: arresto"),
                     (ENTRA, PRENDI, SOGLIA, PERF.replace("piano 2", "piano 1"), ESCI),
                     ("LogInit: Command Line: -guidata", ENTRA, PRENDI, ESCI),
                     (INIZIO, ENTRA, PRENDI, ESCI), (ENTRA, PRENDI, SOGLIA, ESCI),
                     (ENTRA, passo(2, 1, 1, "chiave", 1), ESCI)):
            with self.subTest(dati=dati):
                self.parziale(*dati)

    def test_salto_doppio_senza_campioni_intermedi(self):
        secondo = "[PARTITA] [150.4s piano 2] salto al piano 3 (giro dei biomi)"
        r = self.parziale(INIZIO, SALTO, secondo, PERF.replace("piano 2", "piano 3"))
        self.assertEqual(r["errori"], {})
        self.assertNotIn("cambio_1_2_osservato", r["prove"])


@unittest.skipUnless(QA, "Impostare LG_QA_PASSAGGI per i due negativi reali")
class RegistriReali(unittest.TestCase):
    def controlla(self, numero, avvio, riga):
        r = leggi(Path(QA) / f"partita_{numero}.log")
        self.assertEqual(r["errori"], {})
        self.assertEqual((r["accesso"], r["motivo_fine"]), (avvio, "timeout"))
        self.assertEqual((r["fine"]["riga"], r["fine"]["piano"], r["fine"]["secondi"]), (riga, 1, 45))
        self.assertEqual((r["morti"], r["blocchi"], r["campioni_vita"]), (0, 0, 3))
        self.assertIn("invulnerabile", r["aiuti"])
        self.assertFalse(any(r[k] for k in ("riscontro_completo", "prima_discesa_giocata",
                                           "chiave_1_osservata", "uscita_1_2_giocata", "ritorno_volontario")))
        return r["prove"]

    def test_nuova(self):
        self.assertEqual(self.controlla(1, "diretto", 1898)["ingresso_diretto"], 1772)

    def test_ripresa(self):
        self.assertEqual(self.controlla(2, "ripresa", 1969)["rientro_da_slot"], 1725)


if __name__ == "__main__":
    unittest.main()
