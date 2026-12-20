"""Prove geometriche e verifica facoltativa degli scatti in una cartella di sessione."""
from pathlib import Path
import math
import re
import sys
import unittest

root = Path(__file__).resolve().parents[1]
src = (root / "Source/LaGola/GolaProvaAtelier.cpp").read_text(encoding="utf-8-sig")
cases = re.findall(r'\{TEXT\("([^"]+)"\), TEXT\("([^"]+)"\), (\d), (\d), (true|false)\}', src)
def check(log, folder):
    hands = re.findall(r"\[QA_PRESE\] (\d+) .*? (OK|KO)\s*$",log,re.M)
    views = re.findall(r"\[VISTA_PRESE\] (\d+) distanza=(\d+) cm coppia=(\d) scudo=(\d)", log)
    if hands != [(f"{i:02}", "OK") for i in range(20)]:
        raise ValueError("Prese incomplete o fallite")
    if len(views) != 20 or log.count("[VISTA_PRESE]") != 20 or "[PROVA_ATELIER] PASS profili=30 errori=0" not in log:
        raise ValueError("Viste o profili incompleti")
    previous = (folder/"atelier_30.png").stat().st_mtime_ns
    for i, (n,d,pair,shield) in enumerate(views):
        p = cases[i][4]=="true"
        s = cases[i][3]=="1"
        expected = (152 if p else 120) if i in (7,8,18) else (170 if s else 235)
        if (int(n),int(d),int(pair),int(shield)) != (i,expected,p,s):
            raise ValueError(f"Inquadratura errata al caso {i}")
        file = folder/f"presa_{i:02}.png"
        with file.open("rb") as f:
            if f.read(8)!=b"\x89PNG\r\n\x1a\n":
                raise ValueError(str(file))
        stamp = file.stat().st_mtime_ns
        if stamp <= previous:
            raise ValueError(f"Controllare la provenienza di {file}")
        previous = stamp
    if (folder/"atelier_31.png").stat().st_mtime_ns <= previous:
        raise ValueError("Arrivo nelle Cripte assente o precedente alle prese")

class Camera(unittest.TestCase):
    def test_isolamento(self):
        self.assertEqual(len(cases),20)
        self.assertIn('if (FParse::Param(FCommandLine::Get(), TEXT("fotoprese")))',src)
        self.assertIn("PC->SetViewTarget(Ritorno.IsValid()",src)
        self.assertLess(src.index("Dettaglio.Chiudi(P)"),src.index("++Caso;"))
        self.assertIn("Camera->Destroy()",src)
        self.assertLess(src.index("!Dettaglio.Attiva(P)"),src.index("FScreenshotRequest::RequestScreenshot("))
        self.assertNotIn("SetControlRotation(",src)

    def test_mani(self):
        self.assertIn("SetFieldOfView(65.f)",src)
        self.assertIn("bCoppia ? 152. : 120.",src)
        self.assertIn("Indice == 7 || Indice == 8 || Indice == 18",src)
        # Diametro della zona inquadrata al centro a 16:9.
        for distance in (120,152,170,235):
            height = 2*distance*math.tan(math.radians(32.5))*9/16
            self.assertGreater(height,85)
            self.assertLess(height,170)
        for i in (7,18):
            self.assertEqual(cases[i][4],"true")
        self.assertEqual(cases[8][4],"false")
        self.assertEqual([i for i,c in enumerate(cases) if c[3]=="1"],[1,5,16,19])

    def test_rifiuta_prove_incomplete(self):
        with self.assertRaisesRegex(ValueError,"Prese"):
            check("[QA_PRESE] 17 arma KO",None)
        with self.assertRaisesRegex(ValueError,"Viste"):
            check("\n".join(f"[QA_PRESE] {i:02} arma OK" for i in range(20)),None)

if __name__=="__main__":
    if len(sys.argv)==3:
        check(Path(sys.argv[1]).read_text(encoding="utf-8",errors="replace"), Path(sys.argv[2]))
        print("20 foto in sequenza e 20 verifiche tecniche. Esaminare tutte le immagini.")
    else:
        unittest.main()
