"""Solo dati sintetici in memoria. Eseguire con python -B tests/test_osservatore.py."""
import importlib.util
from pathlib import Path
import unittest


SOURCE = Path(__file__).resolve().parents[1] / "Tools/verifica_osservatore.py"
SPEC = importlib.util.spec_from_file_location("verifica_osservatore", SOURCE)
vo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vo)

UE = "[2026.01.01-00.01.00:999][ 13]LogTemp: Warning: "
VIS = "[OSS_VIS] frame=1013 tipo=salta id=abc motivo=cambio esito=sospetto"
MISURA = ("[GOLA_MISURA] frame=300 durata=10.0s fps=30.00 p50=30.1ms "
          "p95=39.8ms p99=70.9ms oltre50=17")
FINESTRA = ("[OSSERVA] === 10 s: 30 fps medi, 99% sotto 61 ms, peggiore 88 ms, "
            "scatti >50 ms: 14 (totale 14), popping totale 65")
C = "[CAMMINATA] "
PARTENZA = C + "2 tappe, parto da (0,-200)"
ARRIVO = C + "ARRIVATO a orlo della Gola in 11 s"
SALTO = C + "NON ARRIVO a piazza: dopo 150 s sono a (0,1), mancano 10 m"
LIMITE = C + "Limite di tempo raggiunto, percorso parziale"
FINE = C + "FINE: tappe raggiunte 1 su 2, blocchi 0, saltate 1, pendenti 0"


class Osservatore(unittest.TestCase):
    def test_prefisso_ue_e_campi_facoltativi(self):
        dati = vo.analizza(iter(["\ufeff" + UE + VIS + " distanza=4.2 modello=corpo\n"]))
        ev = dati["oss_vis"]["sospetto"]["esempi"][0]
        self.assertEqual(ev["riga"], 1)
        self.assertEqual(ev["evento"]["frame"], 1013)  # Non il numero abbreviato nel prefisso.
        self.assertEqual(ev["evento"]["modello"], "corpo")
        self.assertEqual(ev["evento"]["id"], "abc")

    def test_esiti_distinti_anche_nello_stesso_frame(self):
        dati = vo.analizza([VIS, VIS.replace("sospetto", "atteso"),
                            "[OSS_VIS] esito=incerto motivo=ignoto frame=1013 id=xyz tipo=appare"])
        self.assertEqual([dati["oss_vis"][k]["conteggio"] for k in vo.ESITI], [1, 1, 1])
        self.assertEqual(dati["incompleti"]["conteggio"], 0)
        self.assertEqual(dati["scatti_osserva"]["conteggio"], 0)

    def test_mancanti_duplicati_o_non_validi(self):
        righe = [VIS.replace(token, "") for token in VIS.split()[1:]]
        righe += [VIS + " frame=5", VIS + " spezzato", VIS.replace("1013", "-1"),
                  VIS.replace("abc", ""), VIS.replace("sospetto", "ok"), "[OSS_VIS]"]
        dati = vo.analizza(righe + [VIS])
        self.assertEqual(dati["stato"], "incompleto")
        self.assertEqual(dati["incompleti"]["conteggio"], len(righe))
        self.assertEqual(dati["oss_vis"]["sospetto"]["conteggio"], 1)
        self.assertEqual(dati["oss_vis"]["incerto"]["conteggio"], 0)

    def test_prove_sintetiche_separate(self):
        for dati in (vo.analizza([VIS], sintetico=True), vo.analizza([VIS + " sintetico=1"])):
            self.assertEqual(dati["oss_vis_sintetici"]["sospetto"]["conteggio"], 1)
            self.assertEqual(dati["oss_vis"]["sospetto"]["conteggio"], 0)
            self.assertTrue(any("non verificabile" in nota for nota in dati["limitazioni"]))

    def test_vecchi_eventi_non_diventano_sospetti(self):
        righe = [f"[OSSERVA] {tipo} davanti a 5 m: A (Modello)"
                 for tipo in ("APPARE", "RICOMPARE", "SPARISCE")]
        righe += ["[OSSERVA] SPARISCE (distrutto) davanti a 7 m",
                  "[OSSERVA] SALTA di 31 m davanti: B (Modello)", FINESTRA]
        dati = vo.analizza(righe)
        self.assertEqual(dati["visibilita_precedente"]["conteggio"], 5)
        self.assertEqual(dati["visibilita_precedente"]["ultimo_totale"], 65)
        self.assertEqual(dati["visibilita_precedente"]["per_tipo"]["SPARISCE_DISTRUTTO"], 1)
        self.assertEqual(dati["oss_vis"]["sospetto"]["conteggio"], 0)
        self.assertTrue(dati["limitazioni"])

    def test_scatti_e_cumulativi_non_si_sommano(self):
        dati = vo.analizza([UE + "[OSSERVA] SCATTO 50 ms a (0,-31,2)", FINESTRA,
                            FINESTRA.replace("totale 14", "totale 28"),
                            UE.replace("Warning", "Display") + MISURA])
        self.assertEqual(dati["stato"], "letto")
        s = dati["scatti_osserva"]
        self.assertEqual((s["conteggio"], s["ultimo_totale"], s["finestre"]), (1, 28, 2))
        self.assertEqual(s["peggiore_ms"], 88)
        self.assertEqual(dati["gola_misura"]["oltre50"], 17)
        self.assertEqual(dati["gola_misura"]["p99_ms"], 70.9)
        self.assertEqual(dati["gola_misura"]["durata_s"], 10.0)

    def test_misure_errate(self):
        for riga in (MISURA.replace("17", "350"), MISURA.replace("70.9ms", "20ms"),
                     MISURA.replace("10.0s", "10.0"), MISURA.split(" p50")[0],
                     "[OSSERVA] SCATTO", "[OSSERVA] SALTA di", "[OSSERVA] === 10 s:"):
            with self.subTest(riga=riga):
                dati = vo.analizza([riga])
                self.assertEqual(dati["stato"], "incompleto")
                self.assertIsNone(dati["gola_misura"])

    def test_corte(self):
        castello = C + "ARRIVATO a castello in 75 s"
        fine = [C + "ARRIVATO a di nuovo in piazza (falò) in 108 s",
                C + "FINE: tappe raggiunte 2 su 2, blocchi 0, saltate 0, pendenti 0"]
        via = [C + f"Porta della Corte, passaggio {i}/3 a (-4117,24932)" for i in (1, 2, 3)]
        rapporto = vo.analizza([PARTENZA, castello] + via + fine)
        self.assertEqual(rapporto["stato"], "letto")
        self.assertEqual(rapporto["camminata"]["raggiunte"], 2)
        self.assertEqual(rapporto["camminata"]["corte"][0], [-4117,24932])
        for errore in (via[:2], via[1:], via[::-1], via + via[:1], [via[0]+" extra"]):
            self.assertEqual(vo.analizza([PARTENZA, castello] + errore + fine)["stato"], "incompleto")
        self.assertEqual(vo.analizza([PARTENZA, ARRIVO] + via + fine)["stato"], "incompleto")

    def test_camminata_attuale(self):
        dati = vo.analizza([PARTENZA, ARRIVO, C + "ostacolo verso piazza a (0,0): lo aggiro",
                            C + "BLOCCATO DAVVERO verso piazza a (0,0,0): 6 tentativi di aggirare",
                            SALTO, FINE.replace("blocchi 0", "blocchi 1")])
        c = dati["camminata"]
        self.assertEqual(dati["stato"], "letto")
        self.assertEqual((c["raggiunte"], c["saltate"], c["pendenti"]), (1, 1, 0))
        self.assertEqual((c["blocchi"], c["ostacoli"]), (1, 1))
        self.assertEqual(c["stato"], "parziale")

    def test_camminata_precedente_con_salto(self):
        dati = vo.analizza([PARTENZA, SALTO, ARRIVO,
                            C + "FINE: tappe raggiunte fino alla 2 su 2, blocchi 0"])
        self.assertEqual(dati["stato"], "letto")
        self.assertEqual(dati["camminata"]["raggiunte"], 1)
        self.assertEqual(dati["camminata"]["fine"], "precedente")

    def test_camminata_completa_con_evento_da_verificare(self):
        fine = C + "FINE: tappe raggiunte 2 su 2, blocchi 0, saltate 0, pendenti 0"
        dati = vo.analizza([PARTENZA, ARRIVO, VIS, C + "ARRIVATO a piazza in 24 s", fine])
        self.assertEqual(dati["stato"], "letto")
        self.assertEqual(dati["camminata"]["stato"], "tutte_raggiunte")
        self.assertEqual(dati["oss_vis"]["sospetto"]["conteggio"], 1)

    def test_limite_e_troncamento(self):
        righe = [PARTENZA, ARRIVO, LIMITE]
        self.assertEqual(vo.analizza(righe)["stato"], "incompleto")
        self.assertEqual(vo.analizza(righe + [FINE])["stato"], "incompleto")
        c = vo.analizza(righe + [C + "FINE: tappe raggiunte fino alla 1 su 2, blocchi 0"])
        self.assertEqual(c["camminata"]["pendenti"], 1)
        self.assertEqual(c["camminata"]["stato"], "parziale")
        self.assertEqual(c["stato"], "letto")

    def test_assenza_dati_o_testo_citato(self):
        dati = vo.analizza(["LogInit: Command Line: " + VIS, "[OSSERVA] === OSSERVATORE"])
        self.assertEqual(dati["stato"], "nessun_dato")
        self.assertIsNone(dati["gola_misura"])
        self.assertIsNone(dati["camminata"])
        self.assertIsNone(dati["scatti_osserva"]["ultimo_totale"])

    def test_duplicati_interruzione_e_totali_incoerenti(self):
        for righe in ([MISURA, MISURA], [PARTENZA, PARTENZA], [FINESTRA, FINESTRA],
                      [VIS, "LogWindows: Error: Fatal error:"]):
            self.assertEqual(vo.analizza(righe)["stato"], "incompleto")

    def test_memoria_limitata(self):
        dati = vo.analizza(VIS for _ in range(500))
        self.assertEqual(dati["oss_vis"]["sospetto"]["conteggio"], 500)
        self.assertEqual(len(dati["oss_vis"]["sospetto"]["esempi"]), vo.MAX_ESEMPI)


class Dettagli(unittest.TestCase):
    def test_scatti_e_foto(self):
        dati = vo.analizza([UE + "[OSS_BASE] frame=1 piano=0", UE + VIS,
                            UE + "[OSS_SCATTO] frame=1013 ms=60.10 t=23.45 x=11 y=-3 z=20",
                            UE + "[OSS_FOTO] richiesta=oss_001_1020.png frame=1020 t=23.89",
                            UE + "[OSS_GIRO] frame=1010 t=23.36 tappa=0 x=11 y=-3 z=20",
                            UE + FINESTRA], sintetico=True)
        for tag in ("OSS_SCATTO", "OSS_FOTO", "OSS_GIRO", "OSS_BASE"):
            self.assertEqual(dati["dettagli"][tag]["conteggio"], 1)
        self.assertIsNone(dati["visibilita_precedente"]["ultimo_totale"])
        self.assertTrue(any("Richieste di foto" in limite for limite in dati["limitazioni"]))
        self.assertEqual(dati["incompleti"]["conteggio"], 0)

    def test_rifiuta_eventi_troncati(self):
        for riga in ("[OSS_GIRO] frame=1", "[OSS_FOTO] frame=1", "[OSS_SCATTO] frame=1 ms=nan"):
            self.assertEqual(vo.analizza([UE + riga])["incompleti"]["conteggio"], 1)

    def test_formato_emesso(self):
        sorgente = (SOURCE.parents[1] / "Source/LaGola/GolaOssEventi.h").read_text(encoding="utf-8")
        formato = sorgente.split('TEXT("[OSS_VIS] ', 1)[1].split('")', 1)[0].replace("%llu", "%d")
        dati = (112, "ricambio", "Corpo", "ricambio", "sospetto", "personaggio",
                15, 17, "SK_A", "SK_A", 1, 0, *range(9), 12, 3, 5, 6, 0)
        prova = vo.analizza([UE + "[OSS_VIS] " + formato % dati], sintetico=True)
        esempio = prova["oss_vis_sintetici"]["sospetto"]["esempi"][0]["evento"]
        self.assertEqual((esempio["agente0"], esempio["agente1"]), ("15", "17"))
        self.assertEqual(esempio["da"], "0,1,2")


if __name__ == "__main__":
    unittest.main()
