"""Prove della sequenza di controllo e del lettore, senza simulare una partita ordinaria."""
from pathlib import Path
import math
import runpy
import unittest

root = Path(__file__).resolve().parents[1]
leggi = runpy.run_path(str(root/"Tools/verifica_cuore83.py"))["verifica"]
src = root/"Source/LaGola"
prova = (src/"GolaProvaCuore83.inl").read_text(encoding="utf-8")
step = (src/"GolaTest.cpp").read_text(encoding="utf-8").split("case 83:",1)[1].split("case 84:",1)[0]


def esempio(m=0,r=0,b=0):
    v = [f"[CUORE83] assistita=1 mappa={m} rifiuto={r} bevi={b}"]
    if m:
        v += ["[NERYS] mappa ricevuta","[CUORE83] nerys=accettata"]
    if r:
        v += ["[CUORE83] nerys=rifiutata"]
    v += [f"[CUORE83] azione=fin_squarcia distanza=175.0 prima={x} dopo={x+1}" for x in range(m,3)]
    v += ["[CUORE83] azione=fin_fuoco distanza=285.0 prima=3 dopo=3","[EPILOGO] concluso sonno=0",
          "[CUORE83] esito=" + ("esito_tredicesimo" if b else "esito_promessa"),
          f"[COLLAUDO] OK   Finale: Abel, assistito fase 11, tasti 7/7, vene {3-m}, mappa {m}, epilogo verificato",
          "[COLLAUDO] FINE 1 ok 0 ko"]
    return "\n".join(v)


class Cuore(unittest.TestCase):
    def test_scelte(self):
        for m,r in ((0,0),(1,0),(0,1)):
            for b in (0,1):
                self.assertIn("assistita",leggi(esempio(m,r,b)))

    def test_negativi(self):
        log = esempio(1)
        for falso in (log+log,esempio(1,1),log.replace("285.0","340.1"),log.replace("7/7","6/7"),
                      log.replace("mappa ricevuta","assente"),log.replace("esito_promessa","esito_tredicesimo"),
                      log.replace("sonno=0","sonno=1"),log.replace("prima=2","prima=1"),
                      log.split("[COLLAUDO]")[0],log.replace("fin_fuoco","fin_squarcia"),log+"\n[COLLAUDO] KO"):
            with self.assertRaises(ValueError):
                leggi(falso)

    def test_focus(self):
        self.assertIn("FVector(0.,-285.,-80.)",prova)
        self.assertLess(prova.index("GM->FocusInteractable(P)"),prova.index("GM->Interact(P)"))
        self.assertIn("Presa->Actor != Punto",prova)
        self.assertNotIn("FinaleInteract(",prova+step)
        for a in (.5,.5+2*math.pi/3,.5+4*math.pi/3):
            x,y=1300*math.cos(a),1300*math.sin(a)
            self.assertGreater(math.hypot(x-120,y-900),340)
            self.assertGreater(math.hypot(x,y-615),340)
        self.assertGreater(285,200+55)
        self.assertLess(285,340)

    def test_protezione(self):
        gm = (src/"GolaGameMode.cpp").read_text(encoding="utf-8").split("void AGolaGameMode::SaveGame(",1)[1]
        self.assertLess(gm.index("P->TestStep == 83"),gm.index("CreateSaveGameObject"))
        self.assertLess(step.index("LaGola_collaudo"),step.index("GolaTracciaAiuto()"))
        self.assertLess(step.index("GolaTracciaAiuto()"),step.index("Prova.Inizia"))
        self.assertIn("GM->Flags = MoveTemp(Memoria)",prova)
        self.assertIn("GM->Npcs = MoveTemp(Persone)",prova)
        self.assertIn("GM->World = Stato",prova)
        for flag in ("ninna_nyx","ninna_erebo","nerys_","fin_","finale_fatto"):
            self.assertIn('TEXT("'+flag+'")',prova)

    def test_foto(self):
        self.assertLess(step.index("GolaFotoVarn(GM);"),step.index("Prova.Inizia"))
        with self.assertRaises(ValueError):
            leggi(esempio(0,1).replace("nerys=rifiutata","nerys=accettata"))

    def test_tempi(self):
        for segno in ("Foto ? .70f : .30f","Attesa >= .70f","GM->FinT >= 1.25f","Attesa >= 1.f && GM->FinAbel.IsValid()"):
            self.assertIn(segno,prova)
        for hz in (10,15,20,30,60):
            self.assertTrue(.68<=math.ceil(hz*.70)/hz<1.10)


if __name__=="__main__":
    unittest.main()
