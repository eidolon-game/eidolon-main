"""Prove sintetiche. Eseguire con python -B tests/test_occlusioni.py."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools"))
from verifica_occlusioni import analisi, riscontri


def evento(frame=2, corpo="A", agente=5, modello="M"):
    return (f"[OSS_VIS] frame={frame} tipo=ricompare id={corpo} motivo=occlusione esito=incerto "
            f"gruppo=personaggio agente0=-1 agente1={agente} modello0={modello} modello1={modello} "
            f"vista0=0 vista1=-1 da=-3000,0,0 a=2700,0,0 cam=0,0,0 yaw=0 pitch=-6 giro=0 t={frame/10} piano=0")


def registro(*righe):
    return ["[OSS_BASE] frame=1 piano=0", "[CAMMINATA] 1 tappe, parto da (0,0)",
            *righe, "[CAMMINATA] ARRIVATO a piazza in 1 s",
            "[GOLA_MISURA] frame=30 durata=1.0s fps=30 p50=33ms p95=34ms p99=35ms oltre50=0",
            "[CAMMINATA] FINE: tappe raggiunte 1 su 1, blocchi 0, saltate 0, pendenti 0"]


class Prove(unittest.TestCase):
    def test_occlusione_non_assolve(self):
        r, _ = analisi(registro(evento().replace("2700", "2450")))
        self.assertEqual(r["esiti"], {"incerto":1,"atteso":0,"sospetto":0})
        self.assertEqual(r["occlusioni"]["righe_fuori_fascia"], [3])

    def test_rientro(self):
        sparisce = (evento(3).replace("ricompare","sparisce").replace("agente0=-1 agente1=5","agente0=5 agente1=-1")
                    .replace("vista0=0 vista1=-1","vista0=-1 vista1=0"))
        r, es = analisi(registro(evento(), sparisce, evento(4,"B",5,"N")))
        self.assertEqual(r["continuita"]["anomalie"], [])
        self.assertTrue(es[-1]["rientro"]["altro_modello"])
        self.assertEqual(es[-1]["rientro"]["da_riga"], 4)

    def test_doppia_assegnazione(self):
        r, _ = analisi(registro(evento(), evento(3,"B")))
        self.assertTrue(r["continuita"]["anomalie"])

    def test_camera_e_campi(self):
        for riga in [evento().replace("yaw=0","yaw=nan"), evento().replace("cam=0,0,0","cam=0"),
                     evento().replace("vista1=-1","vista1=1"), evento()+" sintetico=1",
                     evento().replace("frame=2","frame=3 frame=2")]:
            with self.assertRaises(ValueError):
                analisi(registro(riga))
        with self.assertRaises(ValueError):
            analisi(registro(evento(), evento(2,"B",6).replace("yaw=0","yaw=10")))

    def test_incompleto(self):
        with self.assertRaises(ValueError):
            analisi(registro(evento())[:-1])
        with self.assertRaises(ValueError):
            analisi(registro(evento(),"[OSS_BASE] frame=3 piano=0"))

    def test_passaggio_corte(self):
        passaggi = [f"[CAMMINATA] Porta della Corte, passaggio {i}/3 a (-1,2)" for i in range(1,4)]
        def tragitto(*via):
            righe = registro("[CAMMINATA] ARRIVATO a castello in 75 s", evento(), *via)
            return [r.replace("1 tappe", "2 tappe").replace("1 su 1","2 su 2")
                    .replace("a piazza in", "a di nuovo in piazza (falò) in") for r in righe]
        r, _ = analisi(tragitto(*passaggi))
        self.assertEqual((r["camminata"]["raggiunte"],len(r["camminata"]["corte"])),(2,3))
        with self.assertRaises(ValueError):
            analisi(tragitto(passaggi[1]))

    def test_sospetto_mantenuto(self):
        s = evento().replace("incerto","sospetto").replace("occlusione","ricompare").replace("vista1=-1","vista1=1")
        prima, _ = analisi(registro(s))
        dopo, eventi = analisi(registro(evento(3,"B",5,"N").replace("cam=0,0,0","cam=100,0,0")))
        a = riscontri(prima,eventi)[0]
        self.assertEqual(len(prima["sospetti"]),1)
        self.assertEqual(dopo["esiti"]["incerto"],1)
        self.assertFalse(a["confrontabile"])
        self.assertEqual(a["stesso_indice"][0]["distanza_camere_m"],1)

    def test_scatto_condiviso(self):
        r, _ = analisi(registro("[OSS_SCATTO] frame=2 ms=70", evento(), evento(2,"B",6)))
        self.assertEqual(r["occlusioni"]["frame_con_scatto"],1)
        self.assertEqual(len(r["dettaglio_occlusioni"]),2)


if __name__=="__main__":
    unittest.main()
