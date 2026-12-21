"""Casi sintetici. Eseguire con python -B tests/test_verifica_percorso.py."""
import importlib.util
from pathlib import Path
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "Tools/verifica_percorso.py"
SPEC = importlib.util.spec_from_file_location("verifica_percorso", SOURCE)
vp = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vp)

AVVIO = "[  0.4s piano 1] scendo al piano 1"
FINE = "[180.0s piano 2] FINE: piano raggiunto 2, nemici uccisi 9, morti 0, blocchi 0, monete 6"
LOG = "[2026.12.01-04.14.32:909][  1]LogTemp: Warning: [PARTITA] "


class Registri(unittest.TestCase):
    def leggi(self, *righe):
        esito = vp.analizza(iter(righe))
        self.assertFalse(esito["vittoria_verificata"])
        return esito

    def test_vuoto_ignoto_o_solo_titolo(self):
        for righe in ([], [" "], ["Abel sconfitto, finale_fatto"], ["PARTITA AUTOMATICA"]):
            self.assertEqual(self.leggi(*righe)["stato"], "nessuna_prova")

    def test_mappa_e_generazione_non_sono_passaggi(self):
        a = self.leggi("[PERCORSO_GOLA] piano=1 passi=252 raggiunte=330",
                       "[RAGGIUNGIBILE] piano 100: caselle 10/10, uscita si, tana si",
                       "[Gola] piano 101: 420 caselle calpestabili, 44 mostri")
        self.assertEqual(a["piani_generati"], [101])
        self.assertEqual(a["piani_osservati"], [])
        self.assertEqual(a["stato"], "nessuna_prova")

    def test_perf_e_teletrasporto_al_finale(self):
        a = self.leggi("[PERF] ... | piano 100 (1 2 3) | ms:",
                       "[PERF] ... | interno:finale_fondo (1 2 3) | ms:",
                       "[PERF] ... | interno:finale_gigante (0 0 0) | ms:")
        self.assertEqual(a["piani_perf"], [100])
        self.assertEqual(a["stato"], "parziale")

    def test_precarica_e_memoria(self):
        a = self.leggi("[MEMORIA] fase=piano piano=90 attori=401",
                       "[PRECARICA] giro: piano 100 costruito in 9.0 s")
        self.assertIn("ingresso_diretto_precarica", a["aiuti"])
        self.assertEqual(a["piani_generati"], [90, 100])
        self.assertEqual(a["piani_osservati"], [])

    def test_collaudo_e_camminata(self):
        a = self.leggi("OK   Finale: Abel, villaggio, gigante, dentro piano 101, Abel 1; fine 1")
        self.assertEqual(a["stato"], "prova_tecnica")
        self.assertIn("prova_isolata_abel", a["modi"])
        self.assertEqual(self.leggi("[CAMMINATA] FINE: tappe raggiunte 7 su 7")["stato"],
                         "prova_tecnica")

    def test_testo_con_bom_e_fine(self):
        a = self.leggi("\ufeffPARTITA AUTOMATICA — 2026.11.08-09.10.53", AVVIO,
                       "[106.3s piano 1] vita 94/100, chiave 1, uccisi 5, nemico X", FINE)
        self.assertEqual(a["stato"], "parziale")
        self.assertEqual(a["piani_osservati"], [1, 2])
        self.assertEqual(a["chiave_osservata"], [1])
        self.assertIn("parametri_assenti", a["lacune"])

    def test_invulnerabile_anche_prima_del_primo_salto(self):
        for segnale in ("LogInit: Command Line: -partita -PartitaDio -novideo",
                        LOG + "durata 60 s, piani 1-100, invulnerabile"):
            a = self.leggi(segnale, LOG + AVVIO)
            self.assertEqual(a["stato"], "assistita")
            self.assertIn("invulnerabile", a["aiuti"])

    def test_salto_adiacente_e_destinazione_non_osservata(self):
        a = self.leggi(LOG + AVVIO, LOG + "[ 75.4s piano 1] salto al piano 2 (giro dei biomi)")
        self.assertEqual(a["stato"], "salti_forzati")
        self.assertEqual(a["salti"], [{"da": 1, "a": 2, "riga": 2}])
        self.assertEqual(a["piani_osservati"], [1])

    def test_lacuna_non_equivale_a_salto_esplicito(self):
        a = self.leggi(AVVIO, "[ 22.1s piano 101] vita 94/100, chiave 0, uccisi 2")
        self.assertEqual(a["discontinuita"], [{"da": 1, "a": 101, "riga": 2}])
        self.assertFalse(a["salti"])
        self.assertIn("riepilogo_assente", a["lacune"])

    def test_salto_bersaglio_e_sblocco(self):
        a = self.leggi(AVVIO, "[ 11.0s piano 1] NON RIESCO A COLPIRE Goblin (vita 2) — lo salto",
                       "[ 18.0s piano 1] BLOCCATO a (1,2,3) verso (4,5) — scale [parziale]")
        self.assertFalse(a["salti"])
        self.assertFalse(a["aiuti"])
        self.assertEqual(a["blocchi"][0]["riga"], 3)
        self.assertIn("tentativo_sblocco_automatico", a["rischi"])

    def test_sentinella(self):
        for tipo, posizioni, assistita in (("sotto la mappa", 12, True),
                                           ("caduta", 0, False),
                                           ("bloccato (spinge ma non si muove)", 5, False)):
            s = f"[ANOMALIA] {tipo} | Soglia | ultima sicura (1 2 3) su {posizioni}"
            self.assertEqual("rientro_sentinella" in self.leggi(s)["aiuti"], assistita)

    def test_morte_e_rientro_stesso_tempo(self):
        a = self.leggi("[  0.4s piano 12] scendo al piano 12", "[426.9s piano 0] MORTO",
                       "[426.9s piano 12] riscendo al piano 12")
        self.assertEqual(a["conteggi"]["morti"], 1)
        self.assertEqual(a["piani_osservati"], [12, 0, 12])
        self.assertFalse(a["discontinuita"])
        self.assertIn("partenza_da_1_non_documentata", a["lacune"])

    def test_ripresa_non_certifica_progresso(self):
        a = self.leggi("[RIPRESA] id=77 letto=1 monete=500 livello=1 verifica=1",
                       "[  0.4s piano 80] ripresa verificata, rientro nel piano")
        self.assertEqual(a["stato"], "prova_tecnica")
        self.assertIsNone(a["inizio"])
        b = self.leggi("[RIPRESA] id=77 letto=0 monete=500 livello=1 verifica=0")
        self.assertEqual(b["stato"], "non_valida")

    def test_incoerenze_e_crash(self):
        for righe in ([AVVIO, FINE, AVVIO], [AVVIO, AVVIO],
                      [AVVIO, "[  0.1s piano 1] MORTO"], [AVVIO, "Fatal error: crash"],
                      [AVVIO, FINE.replace("raggiunto 2", "raggiunto 100")],
                      [AVVIO, FINE.replace("blocchi 0", "blocchi 42")],
                      [LOG + "durata 12 s, piani 20-30", AVVIO],
                      [LOG + "[ 23.0s piano 199] MORTO"], [LOG + "[ 20.0s pia"]):
            with self.subTest(righe=righe):
                self.assertEqual(self.leggi(*righe)["stato"], "non_valida")

    def test_cento_piani_e_abel_senza_prove_di_gioco(self):
        righe = [AVVIO] + [f"[{i}.0s piano {i}] vita 10/10, chiave 1, uccisi {i}"
                            for i in range(1, 102)]
        righe.extend(["finale_fatto", FINE.replace("piano 2", "piano 101")
                      .replace("raggiunto 2", "raggiunto 101")])
        self.assertEqual(self.leggi(*righe)["stato"], "parziale")


def simulazione():
    # Costruzione indipendente dalla sequenza attesa nello strumento.
    eventi = ["inizio nuova_partita"]
    for i in range(1, 101):
        eventi.extend([f"ingresso {i}", f"chiave {i}"])
        if i % 10 == 0:
            eventi.extend([f"tana_aperta {i}", f"padroni_sconfitti {i}"])
        eventi.append(f"uscita_giocata {i}")
        if i % 20 == 0 and i < 100:
            eventi.extend([f"avamposto {i}", f"discesa_avamposto {i}"])
    eventi.extend(["finale_fondo 101", "abel_prima_fase", "soglia_servi_superata",
                   "gigante_qte 7/7", "finale_gigante", "vene 3/3", "cuore_acceso",
                   "abel_riemerso", "abel_sconfitto", "fine finale_fatto"])
    return [f"id=esempio seq={i+1} ms={i*10000} aiuti=0 evento={ev}"
            for i, ev in enumerate(eventi)]


class ContrattoProposto(unittest.TestCase):
    def test_coerenza_sintetica_senza_attestazione(self):
        righe = simulazione()
        a = vp.verifica_traccia(righe)
        self.assertTrue(a["percorso_verificabile"])
        self.assertFalse(a["provenienza_verificata"])
        self.assertEqual(vp.analizza(righe)["stato"], "nessuna_prova")

    def test_mancanze_anche_a_numerazione_regolare(self):
        righe = simulazione()
        for i in range(len(righe)):
            copia = righe.copy()
            copia[i] = copia[i].split("evento=")[0] + "evento=teletrasporto"
            self.assertFalse(vp.verifica_traccia(copia)["percorso_verificabile"], i)

    def test_ordine_aiuti_e_dati_estranei(self):
        righe = simulazione()
        for sost in ("id=altra", "seq=1", "ms=0", "aiuti=1", "evento=abel_sconfitto"):
            copia = righe.copy()
            campi = copia[10].split(" ", 4)
            campi[["id", "seq", "ms", "aiuti", "evento"].index(sost.split("=")[0])] = sost
            copia[10] = " ".join(campi)
            a = vp.verifica_traccia(copia)
            self.assertFalse(a["percorso_verificabile"])
            self.assertEqual(a["riga"], 11)
        for copia in ([], righe[:-1], righe[1:], righe + ["Fatal error:"],
                      righe + righe, righe[:9] + [AVVIO] + righe[9:]):
            self.assertFalse(vp.verifica_traccia(copia)["percorso_verificabile"])


if __name__ == "__main__":
    unittest.main()
