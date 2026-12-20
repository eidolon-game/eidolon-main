"""Cassone, copertura e battistrada sui GLB effettivi. Nessun avvio di Unreal."""
import math
import os
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT/"Tools"/"Blender"
SRC = ROOT/"Source"/"LaGola"
sys.path[:0] = [str(TOOLS),str(ROOT/"tests")]
import carro_cenere as art
from varn_pietra import dot, sub, cross
from test_varn_cenere import parse, array
del sys.path[:2]


def sample_z(points, tri, x, y):
    levels = []
    for a,b,c in zip(tri[::3],tri[1::3],tri[2::3]):
        p,q,r = points[a],points[b],points[c]
        u,v = sub(q,p),sub(r,p)
        det = u[0]*v[1]-v[0]*u[1]
        if abs(det)<.000001:
            continue
        s = ((x-p[0])*v[1]-(y-p[1])*v[0])/det
        t = ((y-p[1])*u[0]-(x-p[0])*u[1])/det
        if min(s,t,1.-s-t)>=-.0001:
            levels.append(p[2]+s*u[2]+t*v[2])
    return max(levels) if levels else None


class Carri(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tex = art.timber()
        cls.body = art.body()
        cls.axle = art.axle()
        cls.blobs = {piece.name:piece.export(tex) for piece in (cls.body,cls.axle)}
        cls.cpp = (SRC/"GolaCarriCenere.cpp").read_text(encoding="utf-8")
        cls.gt = (SRC/"GolaTerreno.cpp").read_text(encoding="utf-8")
        cls.solver = (SRC/"GolaAssaliCenere.inl").read_text(encoding="utf-8")

    def test_sedi(self):
        shapes = re.findall(r"Valido\(\w+,\{([^}]+)\},\{([^}]+)\}\)",self.cpp)
        self.assertEqual(len(shapes),2)
        for (lo,hi),(name,blob) in zip(shapes,self.blobs.items()):
            doc,data = parse(blob)
            self.assertEqual(doc["nodes"],[{"name":name,"mesh":0}])
            self.assertTrue(all("uri" not in item for item in doc["images"]+doc["buffers"]))
            points = []
            for p in doc["meshes"][0]["primitives"]:
                points.extend(array(doc,data,p["attributes"]["POSITION"]))
            for expected,fn in ((lo,min),(hi,max)):
                for value,i in zip(map(float,expected.split(",")),(0,2,1)):
                    self.assertAlmostEqual(value,100.*fn(q[i] for q in points),delta=.1,msg=name)

    def test_facce(self):
        count = 0
        for model,copies in ((self.body,1),(self.axle,2)):
            for kind,(pts,ns,uv,index) in model.parts.items():
                self.assertEqual(len(pts),len(ns))
                self.assertEqual(len(ns),len(uv))
                self.assertTrue(all(math.isfinite(x) for p in pts+uv for x in p))
                self.assertTrue(all(abs(dot(n,n)-1.)<1.e-5 for n in ns))
                self.assertEqual(len(index)%3,0)
                bad = 0
                for a,b,c in zip(index[::3],index[1::3],index[2::3]):
                    e = cross(sub(pts[b],pts[a]),sub(pts[c],pts[a]))
                    self.assertGreater(dot(e,e),1.e-20)
                    bad += sum(dot(e,ns[i]) for i in (a,b,c))<0.
                self.assertLessEqual(bad,len(index)*.001,kind)
                count += copies*len(index)//3
        self.assertLess(count,17000)

    def test_copertura(self):
        cover,_,_,faces = self.body.parts["Guado"]
        bags = self.body.parts["Corda"][0]
        inner = [p for p in bags if -.51<p[1]<.29 and abs(p[0])<.402 and
                 all(abs(p[1]-t)>.06 for t in (-.364,.094))]
        self.assertGreater(len(inner),25)
        for x,y,z in inner:
            altitude = sample_z(cover,faces,x,y)
            if altitude is not None:
                self.assertLess(z,altitude+.001,(x,y,z,altitude))
        # La fascia rivolta alle ruote lascia il fianco aperto.
        self.assertLess(max(abs(p[0]) for p in cover),.61)

    def test_cerchioni_e_mozzi(self):
        pts = self.axle.parts["Ferro"][0]
        for side in (-1,1):
            rim = [p for p in pts if p[0]*side>.74 and abs(math.hypot(*p[1:])-.6)<1.e-5]
            self.assertEqual({round(side*p[0],3) for p in rim},{.762,.878})
            self.assertEqual(len({(round(p[1],5),round(p[2],5)) for p in rim}),40)
            self.assertIn("82.*Lato",self.solver)
            self.assertIn("5.8*J",self.solver)
            self.assertIn("60.*std::cos(A)",self.solver)
        self.assertLess(max(abs(p[0]) for ps,_,_,_ in self.body.parts.values() for p in ps),.75)

    def test_blocco_originale(self):
        self.assertLess(self.gt.index("GolaStradeCostruisci(W, FloorActors, MzVieCenere)"),self.gt.index("GolaCarriCenere(FloorActors, PM)"))
        self.assertIn("Radice->SetVisibility(false,false)",self.cpp)
        self.assertIn("ECollisionEnabled::NoCollision",self.cpp)
        self.assertIn("GolaTerrenoAltezza",self.cpp)
        self.assertLess(self.cpp.index("if (!Dietro)"),self.cpp.index("Radice->SetVisibility(false,false)"))
        for token in ("SpawnActor", "SetActorLocation", "SetActorScale3D", "SetActorEnableCollision",
                      "Radice->SetCollision", "Interactables.", "FMath::Rand"):
            self.assertNotIn(token,self.cpp)

    @unittest.skipUnless(os.getenv("GOLA_CARRO_ARTE"),"originali locali")
    def test_consegna(self):
        folder = Path(os.environ["GOLA_CARRO_ARTE"])/"OggettiDungeon"/"Cenere"
        for name,blob in self.blobs.items():
            self.assertEqual(blob,(folder/(name+".glb")).read_bytes(),name)


if __name__=="__main__":
    unittest.main()
