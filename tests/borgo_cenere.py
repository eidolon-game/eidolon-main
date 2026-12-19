"""Riscontro offline delle impronte, degli assi glTF e dei pacchetti di collaudo."""
import json
import math
import os
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
HEADER = ROOT / 'Source/LaGola/GolaEsterniCenere.h'
CASES = re.findall(r'TEXT\("(Casa_\d\d_Casa_[^"]+)"\), ([-\d.]+)f, ([-\d]+), ([-\d]+), (\d+), (\d+)', HEADER.read_text(encoding="utf-8-sig"))


class TestCenere(unittest.TestCase):
    def test_varianti(self):
        self.assertEqual(len(CASES), 12)
        self.assertEqual([x[0][:7] for x in CASES], [f'Casa_{i:02}' for i in range(1, 13)])
        self.assertEqual(len(set(x[0] for x in CASES)), 12)

    @unittest.skipUnless(os.getenv('GOLA_FISICA_CENERE'), 'Richiede la consegna locale')
    def test_assi_e_pacchetti(self):
        base = Path(os.environ['GOLA_FISICA_CENERE'])
        for name, yaw, cx, cy, width, depth in CASES:
            with self.subTest(name=name):
                asset = ROOT / 'Content/Eidolon/Esterni' / f'SM_{name}.uasset'
                self.assertGreater(asset.stat().st_size, 1024)
                file, = [p for p in base.glob('*.json') if p.stem[3:].replace('-', '_') == name]
                geom = json.loads(file.read_text(encoding='utf-8-sig'))['convessi']
                a = math.radians(float(yaw))
                # Nel sistema importato X,Z del glTF diventano X,Y in cm.
                def ruota(p):
                    x, y = 100*p[0]-int(cx), 100*p[2]-int(cy)
                    return x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a)
                x, y = zip(*(ruota(p) for volume in geom for p in volume))
                self.assertAlmostEqual(max(x), -min(x), delta=2)
                self.assertLess(min(y), -max(y)-30)
                self.assertLessEqual(max(abs(v) for v in x), int(width)*.5+65)
                self.assertLessEqual(max(abs(v) for v in y), int(depth)*.5+180)
                # Le fondamenta hanno uno zoccolo di 18 cm oltre i muri.
                base_z = min(p[1] for v in geom for p in v)
                bx, by = zip(*(ruota(p) for v in geom for p in v if p[1] < base_z + .05))
                for valori, dim in ((bx, int(width)), (by, int(depth))):
                    self.assertAlmostEqual(max(valori), dim*.5+18, delta=2)
                    self.assertAlmostEqual(min(valori), -dim*.5-18, delta=2)


if __name__ == '__main__':
    unittest.main()
