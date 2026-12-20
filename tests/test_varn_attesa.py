"""Il caricamento del GLB da solo non autorizza i fotogrammi della risalita."""
import os
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"Tools"))
from verifica_risveglio_varn import leggi
sys.path.pop(0)
CPP=(ROOT/"Source/LaGola/GolaVarn.cpp").read_text(encoding="utf-8")
CLOCK=(ROOT/"Source/LaGola/GolaVarnAttesa.inl").read_text(encoding="utf-8")


def giro():
    righe=[f"[FOTOVARN] inizio={'CA12'*8} passo=83 assistito=1",
           "[VARN] Pronto pezzi=14 regia=1 piazza_m=15.47 orlo=4.30",
           "[VARN_ATTESA] t=0.010 modelli=0 materiali=18 unici=67 sfondo=7",
           "[VARN_ATTESA] t=7.100 modelli=0 materiali=0 unici=67 sfondo=7",
           "[VARN_ATTESA] t=7.142 disegno=4",
           "[VARN_ATTESA] t=8.004 disegno=0",
           "[VARN_ATTESA] esito=pronto t=8.452 conferme=3 unici=67 campioni=48"]
    for i in range(2,12):
        if i in (4,7):
            righe.append(f"[VARN_PRESA] gesto={i-4} t=9.0 liberi=5/5 ostacolo=- camera=V(X=9641.97)")
        righe.append(f"[FOTOVARN] richiesta=varn_{'CA12'*8}_{i:02d}_Scena.png fase=3 passo=0 regia=1 pezzi=14 vene=0")
    righe.append("[VARN] Fine regia, controllo restituito")
    return righe


class Risveglio(unittest.TestCase):
    def test_incrocio_delle_due_verifiche(self):
        for v in ("GetMaterialResource(Platform)", "IsGameThreadShaderMapComplete()",
                  "GetGameThreadShaderMap()", "Busy(Mat)", "Mat->IsComplete()",
                  "GetMaterialNoFallback(Feature)", "IsRenderingThreadShaderMapComplete()",
                  "GetRenderingThreadShaderMap()", "IsValidForRendering()", "CompiledSuccessfully()",
                  "IsCompilationFinalized()", "GM->FinGigante", "GolaEsternoCenere",
                  'Ground(TEXT("Terreno"))', "Prep.PendingDraw.Reset()", "Prep.Clock.Avanza(Dt)"):
            self.assertIn(v,CPP)
        self.assertIn("std::memory_order_acquire",CPP)
        rt=CPP.split("ENQUEUE_RENDER_COMMAND(GolaVarnVerificaMateriali)",1)[1].split("});",1)[0]
        self.assertIn("std::memory_order_release",rt)
        for v in ("GetWorld(","GetMaterialResource(","GM->","Scene->","UStaticMesh","UObject","UMaterialInterface"):
            self.assertNotIn(v,rt)
        for v in ("FinishAllCompilation","WaitUntilComplete","FlushRenderingCommands",
                  "EnsureIsComplete","Sleep(","LoadSynchronous", "GShaderCompilingManager",
                  "FinT +=", "FinT = 0", "FinPasso = 0"):
            self.assertNotIn(v,CPP)
        for v in ("Limite = 24.","Conferme >= 3","Trascorso-PrimaConferma >= .23",
                  "Conferme = 0", "Scaduta = Via = true"):
            self.assertIn(v,CLOCK)

    def test_pronto_e_vista_completa(self):
        t,foto=leggi(giro())
        self.assertEqual(t,8.452)
        self.assertEqual(set(foto),set(range(2,12)))

    def test_rifiuta_anticipo_e_precarica_da_sola(self):
        r=giro()
        for i in (0,1,3,5,6,7,9,10,len(r)-1):
            with self.subTest(i=i), self.assertRaises(ValueError):
                leggi(r[:i]+r[i+1:])
        with self.assertRaises(ValueError):
            leggi([l for l in r if "[VARN_ATTESA]" not in l])
        r[6],r[7]=r[7],r[6]
        with self.assertRaises(ValueError):
            leggi(r)

    def test_rifiuta_attesa_scaduta_buchi_e_ostacoli(self):
        testo="\n".join(giro())
        for prima,dopo in (("esito=pronto","esito=limite"),("t=8.452","t=NaN"),
                           ("t=8.452","t=6.9"),("t=8.452","t=25.2"),
                           ("conferme=3","conferme=2"),("unici=67 campioni=48","unici=0 campioni=48"),
                           ("liberi=5/5","liberi=4/5"),("ostacolo=-","ostacolo=Tempio"),
                           ("disegno=0","disegno=10"), ("_02_Scena","_03_Scena"),
                           ("pezzi=14 vene=0","pezzi=0 vene=0"), ("CA12CA12","CA13CA12")):
            self.assertIn(prima,testo)
            with self.subTest(dopo=dopo), self.assertRaises(ValueError):
                leggi(testo.replace(prima,dopo,1).splitlines())
        with self.assertRaises(ValueError):
            leggi(giro()+giro())

    @unittest.skipUnless(os.environ.get("GOLA_VARN_PRIMA"),"Indicare le riprese di controllo precedenti")
    def test_rifiuta_le_riprese_reali_a_scacchi(self):
        files=os.environ["GOLA_VARN_PRIMA"].split(os.pathsep)
        self.assertGreaterEqual(len(files),2)
        for f in files:
            r=Path(f).read_text(encoding="utf-8",errors="replace").splitlines()
            self.assertTrue(any("in_preparazione=0" in x for x in r))
            self.assertTrue(any("_02_Risveglio.png" in x for x in r))
            with self.assertRaisesRegex(ValueError,"immagine senza conferma"):
                leggi(r)


if __name__=="__main__":
    unittest.main()
