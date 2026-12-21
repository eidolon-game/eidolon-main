"""Riemersione di Abel. Verifica delle quote e della camera interna, esclusi i movimenti in gioco."""
import math
import unittest
from pathlib import Path


class Ritorno(unittest.TestCase):
    def test_spazio_e_direzione(self):
        for gradi in range(360):
            ang = math.radians(gradi)
            x, y = math.cos(ang), math.sin(ang)
            for fianco in (-500., 500.):
                dx, dy = 350*x - fianco*y, 350*y + fianco*x
                self.assertGreater(math.hypot(dx, dy), 200+68)
                self.assertLess(math.hypot(dx, 900+dy)+68, 1747)
                for r in (240., 285., 340.):
                    sx, sy = dx-r*x, dy-r*y
                    d = math.hypot(sx, sy)
                    self.assertGreaterEqual(d, 500)
                    yaw = math.atan2(sy, sx)-math.asin(115/d)
                    lato = -math.sin(yaw)*sx+math.cos(yaw)*sy
                    self.assertAlmostEqual(lato, 115)
                    # Durante l'interazione la linea fra i due corpi resta fuori dal cuore.
                    for k in range(21):
                        self.assertGreater(math.hypot(r*x+sx*k/20, r*y+sy*k/20), 200)

    def test_transizione(self):
        cpp = (Path(__file__).resolve().parents[1]/'Source/LaGola/GolaFinale.cpp').read_text(encoding="utf-8-sig")
        inizio = cpp.index('if (FinPasso == 1 && FinT > 3.f)')
        fase = cpp[inizio:cpp.index('if (FinPasso == 2)', inizio)]
        self.assertIn('MzVerso * 350.', fase)
        self.assertIn('{ -1., 1. }', fase)
        self.assertIn('MzSegno * 500.', fase)
        self.assertIn('Asin(115. / MzAsse.Size2D())', fase)
        self.assertIn('GetSafeNormal2D(), -MzVerso) >= .6', fase)
        self.assertNotIn('SetActorLocation', fase)
        self.assertEqual(fase.count('SetControlRotation'), 1)
        self.assertEqual(fase.count('FinaleAbel('), 1)
        ordine = ['fin_abel_caduto','OverlapBlockingTestByChannel','LineTraceTestByChannel','FinaleAbel(', 'if (!MzRiemerso)', 'SetControlRotation', 'FinPasso = 2;', 'abel_riemerso']
        self.assertEqual(sorted(ordine, key=fase.index), ordine)
        self.assertIn('if (!FinAbel->bRigged)', cpp.rsplit('GolaTraccia(TEXT("abel_sconfitto"));', 1)[1])


if __name__ == '__main__':
    unittest.main()
