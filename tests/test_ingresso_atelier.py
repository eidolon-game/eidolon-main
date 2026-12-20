"""Controlli offline della patch. Nessun avvio di Unreal."""
from pathlib import Path
import argparse
import re
import unittest


HERE = Path(__file__).resolve().parents[1]
REL = Path("Source/LaGola/GolaProvaAtelier.cpp")
SERIE = ["atelier_00_ingresso"] + [f"atelier_{i:02}" for i in (0,5,10,15,20,25,27,30)]
SERIE += [f"presa_{i:02}" for i in range(20)] + ["atelier_31_ingresso","atelier_31"]

def verifica(log, cartella=None):
    """Verifica una prova completa -provaatelier -provaprese -fotoprese."""
    nomi = re.findall(r'Tracing Screenshot "((?:atelier|presa)_\w+)"', log)
    if nomi != SERIE:
        raise ValueError("Occorrono le 31 catture in ordine, inclusi i due ingressi")
    if "[PROVA_ATELIER] PASS profili=30 errori=0" not in log or "NON_PRONTO" in log or "[ATELIER_FOTO] KO" in log:
        raise ValueError("Esito mancante o negativo")
    for vista, minimo in (("00",2.8),("31",5.)):
        pref = r"\[ATELIER_FOTO\] vista="+vista+" "
        richieste = re.findall(pref+r"file=(\w+)\.png frame=(\d+)",log)
        if [x[0] for x in richieste] != ["atelier_"+vista+"_ingresso","atelier_"+vista]:
            raise ValueError("Richieste non distinte "+vista)
        if int(richieste[1][1]) - int(richieste[0][1]) < 30:
            raise ValueError("Fotogrammi insufficienti "+vista)
        stato = re.findall(pref+r"stato=PRONTO attesa=([\d.]+) stabile=([\d.]+) frame_stabili=(\d+) vista_ok=1 pg_attesa=0 compilazioni=0 richieste=0\b",log)
        if len(stato)!=1 or float(stato[0][0])<minimo or float(stato[0][1])<1.5 or int(stato[0][2])<30:
            raise ValueError("Assestamento non confermato "+vista)
        ordine = [log.index('Tracing Screenshot "' + richieste[0][0] + '"'),
                  log.index('[ATELIER_FOTO] vista='+vista+' stato=PRONTO'),
                  log.index('Tracing Screenshot "' + richieste[1][0] + '"')]
        if ordine != sorted(ordine):
            raise ValueError("Ordine diagnostica "+vista)
    if cartella is not None:
        precedente = 0
        for nome in SERIE:
            file = cartella / (nome+".png")
            with file.open("rb") as f:
                if f.read(8)!=b"\x89PNG\r\n\x1a\n":
                    raise ValueError("PNG non valido "+nome)
            tempo = file.stat().st_mtime_ns
            if tempo <= precedente:
                raise ValueError("Controllare la provenienza di "+nome)
            precedente = tempo

def simulato():
    righe=[]
    for nome in SERIE:
        if nome in ("atelier_00_ingresso","atelier_31_ingresso","atelier_00","atelier_31"):
            vista=nome[8:10]
            ingresso=nome.endswith("_ingresso")
            prefisso="[ATELIER_FOTO] vista="+vista
            if not ingresso:
                righe.append(prefisso+" stato=PRONTO attesa=7.20 stabile=2.00 frame_stabili=40 vista_ok=1 pg_attesa=0 compilazioni=0 richieste=0 pacchetti=0")
            righe.append(prefisso+" file="+nome+".png frame="+str(int(vista)*100+(1 if ingresso else 101)))
        righe.append('Tracing Screenshot "'+nome+'"')
    return "\n".join(righe)+"\n[PROVA_ATELIER] PASS profili=30 errori=0"

class Doppie(unittest.TestCase):
    def test_simulazione(self):
        log=simulato()
        verifica(log)
        for vecchio,nuovo in (("PRONTO","NON_PRONTO"), ("frame=101","frame=1"),
                              ("stabile=2.00","stabile=0.01"),("compilazioni=0","compilazioni=1"),
                              ("richieste=0","richieste=2"),("pg_attesa=0","pg_attesa=1"),
                              ('Tracing Screenshot "atelier_31_ingresso"',''),("PASS","KO")):
            with self.subTest(caso=vecchio),self.assertRaises(ValueError):
                verifica(log.replace(vecchio,nuovo,1))

    def test_perimetro(self):
        nuovo=(HERE/REL).read_text(encoding="utf-8-sig")
        self.assertEqual(nuovo.count("P->ManoSx = Casi[Caso].Richiesta;"),1)
        self.assertIn("GolaDiagnosiPreseCripte14(Mondo",nuovo)
        self.assertEqual(nuovo.count("Doppia.Scatta(Passo, true)"),2)
        self.assertIn("GM->EnterFloor(1);\n            Doppia.Scatta(Passo, true);",nuovo)
        self.assertIn("Passo == 0 || Passo == 31",nuovo)
        for testo in ("Trascorsi >= 120.", "FrameStabili >= 30", "Stabili >= 1.5",
                      "GolaPgInPreparazione(P)", "GetNumRemainingAssets()", "GetNumWantingResources()",
                      "GFrameCounter != UltimoFrame", "StabileDa = -1.;", "NON_PRONTO"):
            self.assertIn(testo,nuovo)
        for testo in ("FinishAllCompilation(", "Sleep(", "FlushRenderingCommands(", "FlushAsyncLoading(",
                      "BlockTillAllRequestsFinished(", "SetMaterial(", "WaitForStreaming("):
            self.assertNotIn(testo,nuovo)

    def test_palmo_e_scudo(self):
        carattere=(HERE/REL.parent/"GolaCharacter.cpp").read_text(encoding="utf-8-sig")
        mostra=carattere.split("static void GolaMostraPrese(")[1].split("void AGolaCharacter::AdeguaStileAllArma")[0]
        self.assertEqual(mostra.count("GolaPalmo::Allinea("),2)
        self.assertTrue(mostra.index("GolaScudoCenere::AggiornaPresa") > mostra.rindex("SetVisibility("))
        scudo=(HERE/REL.parent/"GolaScudoPresa.cpp").read_text(encoding="utf-8-sig")
        for token in ("SM_W_Scudo", "GolaArmaSinistra", "hand_l", "Ponte->DestroyComponent()", "Presa::Allinea("):
            self.assertIn(token,scudo)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--foto",nargs=2,type=Path,metavar=("LOG","CARTELLA"))
    args=p.parse_args()
    if args.foto:
        verifica(args.foto[0].read_text(encoding="utf-8",errors="replace"),args.foto[1])
    else:
        unittest.main()
