"""Le vetrate delle botteghe seguono la scala e il pivot di ogni singolo edificio."""
import math
import os
from pathlib import Path
import re
import runpy
import unittest

T = runpy.run_path(str(Path(__file__).with_name("test_vetromiele.py")))
CODE = T["GAME"]
HOUSES = re.findall(r'TEXT\("(\w+)"\), ([-0-9.]+)f, (-?\d+), (-?\d+), (\d+), (\d+)', T["TABLE"])
SIZES = {
    # Dimensioni ai bordi della piazza in centimetri, come nella chiamata a House.
    "S05_S05_Gilda": (700, 500), "S08_S08_Brannock": (600, 500),
    "S09_S09_Maud": (500, 400), "S10_S10_Gradino": (500, 400),
    "S06_S06_Tempio_della_Fiamma_Vigile": (800, 500),
    "Stalla_Stalla_Stalla": (400, 400), "S11_S11_Sela_e_Tam": (400, 300),
    "Ghorza_Ghorza_Ghorza": (400, 300),
}


def levels(name):
    if name.startswith("Casa_"):
        return 1+(int(name[5:7])-1)//4
    section = CODE.split("static int32 LivelliPiazza(",1)[1].split("static void Piazza(",1)[0]
    for condition, count in re.findall(r'if \((Nome == [^;]*?)\) return (\d);', section):
        if name in re.findall(r'TEXT\("(\w+)"\)',condition):
            return int(count)
    return 2


def rotate(degrees, point):
    a = math.radians(degrees)
    x,y,z = point
    return (math.cos(a)*x-math.sin(a)*y, math.sin(a)*x+math.cos(a)*y, z)


def mul(a,b):
    return tuple(x*y for x,y in zip(a,b))


def plus(a,b):
    return tuple(x+y for x,y in zip(a,b))


class Piazza(unittest.TestCase):
    def test_scuola_e_edifici_distinti(self):
        names = {row[0] for row in HOUSES}
        self.assertEqual((len(HOUSES), len(names)), (56,55))
        self.assertEqual(sum(levels(n)*10 for n in names),1190)
        self.assertEqual([levels(n)*10 for n in SIZES],[30,20,20,30,40,10,10,20])
        self.assertIn('TagEsterno(TEXT("GolaEsternoCenere"))', CODE)
        self.assertIn("Visti.Contains(A)", CODE)
        self.assertEqual(CODE.count("GolaFinestre::Piazza("),1)
        self.assertIn("Swap(Scala.X,Scala.Y)", CODE)
        self.assertIn("Luogo.TransformPosition(Polo)", CODE)
        self.assertIn("Posa.Rotator().Yaw-Ed.Yaw", CODE)
        self.assertLess(CODE.index("GolaFinestre::Piazza("), CODE.index("Dati.Miele = Miele;"))

    @unittest.skipUnless(os.getenv("GOLA_CASE_CENERE"),"modelli originali degli esterni")
    def test_corrispondenza_glTF(self):
        base = Path(os.environ["GOLA_CASE_CENERE"])
        covered = 0
        for row in HOUSES:
            name,_,_,_,width,depth = row
            panes = list(T["measured"](base,row))
            floors = levels(name)
            self.assertEqual(len(panes),floors*10,name)
            for origin, face, w, h in T["openings"](float(width),float(depth),floors):
                candidate = min(panes, key=lambda a: math.dist(a[0],origin))
                panes.remove(candidate)
                center, half = candidate
                front = 0 if face[0] else 1
                side = 1-front
                gap = (origin[front]-center[front])*face[front]-half[front]
                self.assertTrue(.65<gap<3.,(name,gap))
                self.assertLess(abs(origin[side]-center[side]),.8,name)
                self.assertAlmostEqual(origin[2],center[2],delta=.02)
                self.assertAlmostEqual(w,half[side]*2.,delta=.1)
                self.assertAlmostEqual(h,half[2]*2.,delta=.1)
                covered += 1
            self.assertFalse(panes)
        self.assertEqual(covered,1210)

    def test_case_scalate_in_piazza(self):
        # Confronto tra il vertice locale originale trasformato da House e la
        # posa riletta dal componente. Comprende rotazioni oblique e di 90 gradi.
        checks = 0
        for name,angle,cx,cy,width,depth in HOUSES:
            a = float(angle)
            w,d = float(width),float(depth)
            size = SIZES.get(name,(470.,380.))
            k = min(size[0]/w,size[1]/d)
            sx,sy = (size[0]/w,size[1]/d) if abs(a) in (0.,90.,180.) else (k,k)
            sz = .65 if name.startswith("S06_") else max(.9,k)
            raw = (sy,sx,sz) if abs(a)==90. else (sx,sy,sz)
            recovered = (raw[1],raw[0],raw[2]) if abs(a)==90. else raw
            anchor = (float(cx),float(cy),-14.78+405.)
            for yaw in (0.,65.,-120.):
                pivot = (1201.5,-905.,708.)
                def world(p):
                    return plus(pivot,rotate(yaw+a,mul(raw,p)))
                for opening,_,_,_ in T["openings"](w,d,levels(name)):
                    reference = world(plus(anchor,rotate(-a,opening)))
                    actual = plus(world(anchor),rotate(yaw,mul(recovered,opening)))
                    self.assertLess(math.dist(reference,actual),1e-8,name)
                    checks += 1
        self.assertEqual(checks,3630)

    def test_anta_fissa_al_cardine(self):
        for depth in (.25, .6, .9, 1.6):
            for width in (.25, .6, .9, 1.6):
                for degrees in range(3,18):
                    for hinge in (48.,53.):
                        for side in (-1,1):
                            a = math.radians(degrees)
                            x,y = math.cos(a)*width,math.sin(a)*depth
                            angle = -side*math.atan2(y,x)
                            edge = -side*11.75*math.hypot(x,y)
                            px = side*(hinge*width+11.75*x)
                            py = -.55*depth-11.75*y
                            self.assertAlmostEqual(px+edge*math.cos(angle),side*hinge*width)
                            self.assertAlmostEqual(py+edge*math.sin(angle),-.55*depth)


if __name__=="__main__":
    unittest.main()
