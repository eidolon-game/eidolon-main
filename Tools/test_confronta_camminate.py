"""Eseguire con python -B Tools/test_confronta_camminate.py. Dati sintetici."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from confronta_camminate import confronta


def registro(id_prova="a", tratto=False):
    limite = 45 if tratto else 120
    righe = [
        "Log file open, 12/19/26 15:42:21",
        "         Session CrashGUID >   UECC-Windows-" + id_prova*32,
        "LogInit: Build: ++UE5+Release-5.9-CL-esempio",
        "LogInit: OS: Windows 11, CPU: esempio, GPU: integrata",
        "LogInit: Command Line: /Game/LaGola/Maps/Gola -game -windowed -ResX=960 -ResY=540 "
        f"-camminata -dx12 -GolaLeggera -RenderOffscreen -novideo -senzafoto -camminatasec={limite} "
        f'-log={id_prova}.log -GolaLeggera -CoreLimit=3 -ExecCmds="scalability 0,t.MaxFPS 30"',
        "LogRHI:             Name: GPU di prova",
        "LogRHI:   Driver Version: 1.0",
    ]
    eventi = ["[GOLA_MOLO] lati=2 centro=1", "[CAMMINATA] 6 tappe, parto da (0,-200)"]
    for i, (tappa, xy, m) in enumerate((
        ("orlo della Gola (dalla Gilda)", "0,-200", 44), ("piacere", "398,4089", 65),
        ("emporio", "6854,5218", 58), ("porta_0", "1930,4900", 135),
        ("castello", "-4000,5000", 43), ("di nuovo in piazza (falò)", "0,-2750", 20),
    )):
        eventi.append(f"[CAMMINATA]   verso {tappa}: sono a ({xy}), mancano {m} m")
        if tratto and i == 3:
            break
        eventi.append(f"[CAMMINATA] ARRIVATO a {tappa} in 10 s")
    durata = 41 if tratto else 60
    eventi.append(f"[GOLA_MISURA] frame={30*durata} durata={durata}.0s fps=30.00 "
                  "p50=33.20ms p95=34.50ms p99=42.30ms oltre50=10")
    if tratto:
        eventi.append("[CAMMINATA] Limite di tempo raggiunto, percorso parziale")
    n = 3 if tratto else 6
    eventi.append(f"[CAMMINATA] FINE: tappe raggiunte {n} su 6, blocchi 0, saltate 0, pendenti {6-n}")
    for i, evento in enumerate(eventi):
        livello = "Warning" if evento.startswith("[CAMMINATA]") else "Display"
        righe.append(f"[2026.12.19-14.43.00:868][{i:3}]LogTemp: {livello}: {evento}")
    righe.append("[2026.12.19-14.45.12:963][ 81]Log file closed, 12/19/26 15:45:12")
    return "\n".join(righe)


def coppia(a, b, **kwargs):
    return confronta(a.splitlines(), b.splitlines(), **kwargs)


class Confronto(unittest.TestCase):
    def setUp(self):
        self.a, self.b = registro(), registro("b")

    def scarta(self, b, **kwargs):
        risultato = coppia(self.a, b, **kwargs)
        self.assertFalse(risultato["valido"], risultato)
        self.assertTrue(risultato["motivi"])
        self.assertNotIn("delta_dopo_meno_prima", risultato)

    def test_corte(self):
        def con_via(s, ordine=(1,2,3), x=-4117):
            riga = next(l for l in s.splitlines() if "ARRIVATO a di nuovo in piazza" in l)
            titolo = riga.split("ARRIVATO")[0]
            via = [titolo + f"Porta della Corte, passaggio {i}/3 a ({x},24932)" for i in ordine]
            return s.replace(riga, "\n".join(via + [riga]))
        a = con_via(self.a)
        self.assertTrue(coppia(a, con_via(self.b))["valido"])
        for b in (self.b, con_via(self.b,(2,1,3)), con_via(self.b,(1,2)), con_via(self.b,x=-2000)):
            r = coppia(a,b)
            self.assertFalse(r["valido"])
            self.assertNotIn("delta_dopo_meno_prima",r)

    def test_richiesta_immagini(self):
        self.scarta(self.b.replace("Log file closed,", "[OSS_FOTO] frame=2 richiesta=oss_000_2.png\nLog file closed,"))

    def test_completi_e_delta(self):
        b = self.b.replace("34.50ms", "35.50ms").replace("oltre50=10", "oltre50=12")
        r = coppia("\ufeff" + self.a, b)
        self.assertTrue(r["valido"], r)
        self.assertEqual(r["prima"]["campioni"], 6)
        self.assertEqual(r["delta_dopo_meno_prima"]["p95_ms"], 1.)
        self.assertEqual(r["delta_dopo_meno_prima"]["oltre50_pct"], .111)

    def test_due_tratti_non_sono_due_giri(self):
        a, b = registro(tratto=True), registro("b", True)
        self.assertFalse(coppia(a, b)["valido"])
        self.assertTrue(coppia(a, b, tratto=True)["valido"])
        self.assertFalse(coppia(a, b.replace("1930,4900", "7000,4900"), tratto=True)["valido"])
        self.assertFalse(coppia(a, b.replace("pendenti 3", "pendenti 2"), tratto=True)["valido"])
        self.scarta(b)
        self.scarta(b, tratto=True)
        self.scarta(self.b, tratto=True)

    def test_altra_sessione_obbligatoria(self):
        for b in ("", "registro vuoto", self.a, self.a.replace("a.log", "copia.log"),
                  self.b + "\n" + self.a, self.b.rsplit("\n", 1)[0]):
            self.scarta(b)

    def test_tolleranza_e_tappa_intermedia(self):
        self.assertTrue(coppia(self.a, self.b.replace("398,4089", "678,4089"))["valido"])
        self.scarta(self.b.replace("398,4089", "679,4089"))
        self.scarta(self.b.replace("65 m", "75 m"))
        self.scarta(self.b.replace("parto da (0,", "parto da (999,"))
        self.scarta(self.b.replace("ARRIVATO a emporio", "ARRIVATO a porta_0"))
        self.scarta(self.b.replace("verso emporio", "verso castello"))
        self.scarta(self.b.replace("6 tappe", "7 tappe"))
        self.scarta(self.b.replace("0,-2750", "25000,-2750").replace("20 m", "250 m"))
        self.scarta("\n".join(s for s in self.b.splitlines() if "verso emporio" not in s))

    def test_contatori(self):
        for x, y in (("6 su 6", "5 su 6"), ("blocchi 0", "blocchi 1"), ("saltate 0", "saltate 1"),
                     ("pendenti 0", "pendenti 1"), ("in 10 s", "in 151 s"),
                     ("ARRIVATO a piacere", "NON ARRIVO a piacere"),
                     ("lati=2", "lati=1"), ("centro=1", "centro=0")):
            with self.subTest(y=y):
                self.scarta(self.b.replace(x, y))

    def test_solo_misure_coerenti(self):
        self.scarta(self.b.replace("oltre50=10", "oltre50=600"))
        self.scarta(self.b.replace("p99=42.30", "p99=52.30"))
        self.scarta("\n".join(s for s in self.b.splitlines() if "[GOLA_MISURA]" not in s))
        self.scarta(self.b.replace("ARRIVATO a emporio", "ritorno ciclico verso emporio"))

    def test_tappa_gilda_facoltativa(self):
        def gilda(log):
            return (log.replace("6 tappe", "7 tappe").replace("6 su 6", "7 su 7")
                    .replace("parto da (0,-200)", "parto da (0,-200)\n"
                             "[CAMMINATA]   verso porta della Gilda: sono a (0,-200), mancano 12 m\n"
                             "[CAMMINATA] ARRIVATO a porta della Gilda in 9 s"))
        self.assertTrue(coppia(gilda(self.a), gilda(self.b))["valido"])
        self.scarta(gilda(self.b))

    def test_impostazioni(self):
        for x, y in (("camminatasec=120", "camminatasec=300"), ("-dx12", "-d3d11"),
                     ("-ResX=960", "-ResX=1600"), ("t.MaxFPS 30", "t.MaxFPS 90"),
                     ("CoreLimit=3", "CoreLimit=2"), ("-RenderOffscreen", ""),
                     ("GPU di prova", "altra GPU"), ("Driver Version: 1", "Driver Version: 2"),
                     ("Release-5.9", "Release-5.8")):
            with self.subTest(y=y):
                self.scarta(self.b.replace(x, y))

    def test_stesso_errore_su_entrambi(self):
        for x, y in (("-novideo", ""), ("-senzafoto", ""), ("-camminatasec=120", ""),
                     ("-camminatasec=120", "-camminatasec=30"), ("-camminata ", "-camminata -foto "),
                     ("fps=30.00", "fps=45.00"), ("p99=42.30", "p99=20.00"),
                     ("oltre50=10", "oltre50=1801"), ("44 m", "19 m"), ("frame=1800", "frame=0")):
            with self.subTest(y=y):
                self.assertFalse(coppia(self.a.replace(x, y), self.b.replace(x, y))["valido"])

    def test_foto_o_errori_anche_dopo_fine(self):
        for s in ("LogCore: Display: Tracing Screenshot", "[CAMMINATA] foto: la Gola",
                  "[FOTO] FINE", "Fatal error: prova", "[ANOMALIA] sotto la mappa",
                  "[GOLA_MISURA] frame=1", "[CAMMINATA] FINE: ..."):
            self.scarta(self.b.replace("Log file closed", s + "\nLog file closed"))

    def test_profilo_percorso_senza_delta(self):
        def con_foto(log):
            return "\n".join(s.replace("-senzafoto", "") if "[GOLA_MISURA]" not in s
                             else "LogCore: Display: Tracing Screenshot" for s in log.splitlines())
        a, b = con_foto(self.a), con_foto(self.b)
        self.assertFalse(coppia(a, b)["valido"])
        r = coppia(a, b, prestazioni=False)
        self.assertTrue(r["valido"], r)
        self.assertNotIn("delta_dopo_meno_prima", r)


if __name__ == "__main__":
    unittest.main()
