"""Presa di Varn. La prova geometrica usa i vertici delle copie locali."""
import json
import math
import os
from pathlib import Path
import re
import struct
import unittest

SRC = Path(__file__).resolve().parents[1]/"Source"/"LaGola"
CPP = (SRC/"GolaVarn.cpp").read_text(encoding="utf-8")
POSE = (SRC/"GolaVarnPosa.inl").read_text(encoding="utf-8")


def smooth(t, start, end):
    f = max(0., min(1., (t-start)/(end-start)))
    return f*f*(3.-2.*f)


def minus(a,b):
    return a[0]-b[0], a[1]-b[1], a[2]-b[2]


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def unit(a):
    size = math.hypot(*a)
    return tuple(x/size for x in a)


def camera(eye, focus, angle):
    a,b,c = forward = unit(minus(focus,eye))
    right = unit((-b,a,0.))
    up = -c*right[1], c*right[0], a*right[1]-b*right[0]
    scale = .5/math.tan(math.radians(angle*.5))
    def pixel(p):
        v = minus(p,eye)
        z = dot(v,forward)
        if z <= 0.: raise ValueError("Oggetto dietro la camera")
        return .5+scale*dot(v,right)/z, .5-scale*dot(v,up)*16/(9*z)
    return pixel


def frame(p, yaw, pitch):
    a,b,c,d = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    def world(v):
        x,y,z = v
        v0 = y*c-z*d
        return p[0]+a*x-b*v0, p[1]+b*x+a*v0, p[2]+d*y+c*z
    return world


def pose(age,old=False):
    k = smooth(age,.02,.48)
    h = smooth(age,0.,1.4)
    floor = 15.47 if old else 30.91
    wrist = 14.+4.*k, (-89. if old else -85.8)+5.*k, floor+8.83+14.5*k
    hand = frame(wrist,-.064+.19*k,.092+.13*k)
    fingers = frame((0.,-14.,0.),0.,.78*k)
    thumb = frame((-6.3,-4.5,-.8),.68*k,.43*k)
    x,y,z = hand((0.,-17.,0.))
    if old:
        project = camera((x-36.,y-49.+3.*h,min(42.,max(z-9.,25.))),(x,y-3.,z-4.),65.)
    else:
        project = camera((58.-4.*h,-150.+2.*h,63.-2.*h),(x,y-1.2,z-6.7-3.25*k),69.)
    return (hand,lambda v: hand(fingers(v)),lambda v: hand(thumb(v))),project


def vertices(file):
    raw = file.read_bytes()
    if file.suffix == ".glb":
        size = struct.unpack_from("<I",raw,12)[0]
        doc, buf = json.loads(raw[20:20+size]),raw[28+size:]
    else:
        doc, buf = json.loads(raw),file.with_suffix(".bin").read_bytes()
    if any(set(n)-{"mesh","name"} for n in doc["nodes"]):
        raise ValueError("Trasformazioni da rivalutare")
    seen=set()
    for mesh in doc["meshes"]:
        for piece in mesh["primitives"]:
            if "material" not in piece: continue
            index = piece["attributes"]["POSITION"]
            if index in seen: continue
            seen.add(index)
            a = doc["accessors"][index]
            view = doc["bufferViews"][a["bufferView"]]
            if a["componentType"] != 5126 or a["type"] != "VEC3" or view.get("byteStride",12)!=12:
                raise ValueError("Accessore inatteso")
            pos = view.get("byteOffset",0)+a.get("byteOffset",0)
            for x,z,y in struct.iter_unpack("<fff",buf[pos:pos+12*a["count"]]):
                yield x,y,z


class Presa(unittest.TestCase):
    def test_quota_e_angolo(self):
        for token in ("-85.8+5.*fist","bed+8.83", "ground.roofs > ground.plaza",
                      "58.-4.*drift,-150.+2.*drift,63.-2.*drift","-1.2,-6.7-3.25*curl",
                      "97.-4.*drift,-173.,48.","focus, 69."):
            self.assertIn(token,POSE)
        for token in ("GolaEsternoCenere","GetBoundingBox().TransformBy","Origin.Y-11950.",
                      "(B.Max.Z-Origin.Z)*.01+1.75","VARN_PRESA","liberi=%d/5","W*9 > H*16"):
            self.assertIn(token,CPP)
        self.assertNotIn("plaza.x-36.",POSE)

    def test_avvio_solo_al_fondo(self):
        section = CPP.split("void GolaVarnPrepara(")[1].split("bool GolaVarnCrea(")[0]
        for token in ("GM->FinFase < 1","GM->FinFase > 3","FPackageName::DoesPackageExist",
                      "GVarn::FindStream(GM)","RequestAsyncLoad","FTimerDelegate::CreateWeakLambda",
                      "ClearTimer(Token)","GM->FinFase < 3","GVarn::Modules"):
            self.assertIn(token,section)
        self.assertIn("TArray<TWeakPtr<FStream>>",CPP)
        for token in ("WaitUntilComplete","FinishAllCompilation","AddToRoot","FPlatformProcess::Sleep","LoadSynchronous"):
            self.assertNotIn(token,CPP)
        body=set(re.findall(r'\{TEXT\("(Varn\w+)"\), \{',CPP))
        heart=set(re.findall(r'TEXT\("(Varn\w+)"\)',section))-{"VarnAlFondo"}
        self.assertEqual(len(body),14)
        self.assertEqual(heart,{"VarnCatino","VarnArteria","VarnAfflusso","VarnCuore","VarnTizzone"})
        self.assertEqual(len(body|heart),19)

    def test_cinque_raggi(self):
        for i in range(101):
            forms, project = pose(i*.014)
            for j,pos in [(0,(0.,-7.,0.)),(1,(-6.,-9.,-.5)),(1,(6.,-9.,-.5)),
                          (1,(0.,-15.,-2.)),(2,(-6.,-7.,-1.))]:
                x,y = project(forms[j](pos))
                self.assertTrue(.25<x<.75 and .08<y<.71,(i,x,y))

    @unittest.skipUnless(os.getenv("GOLA_VARN_ARTE") and os.getenv("GOLA_SORGENTI"),"arte privata")
    def test_visibilita_delle_dita(self):
        base = Path(os.environ["GOLA_VARN_ARTE"])/"OggettiDungeon"/"Cenere"
        assets = [list(vertices(base/("Varn"+n+".glb"))) for n in ("ManoD","DitaD","PolliceD")]
        ext = Path(os.environ["GOLA_SORGENTI"])/"FisicaSoglia"/"1_Cenere"/"Esterni"
        temple = [(x*8/13.,-124.+(y-.82)*.25,15.51+(z+21.822-4.05)*.65)
                  for x,y,z in vertices(next(ext.glob("*S06_S06_Tempio*.gltf")))]
        top = max(z for _,_,z in vertices(next(ext.glob("*S10_S10_Gradino.gltf"))))
        roof = 15.51+(2.*top-4.05)*.9
        self.assertAlmostEqual(roof+1.75,30.91,delta=.01)
        old,proj = pose(.366,True)
        x = proj(old[1]((0.,-9.,-.5)))[0]
        horizontal = [proj(p)[0] for p in temple]
        self.assertTrue(min(horizontal) < x < max(horizontal))
        # Il profilo intero della mano deve passare di fianco al campanile.
        # La fascia bassa resta libera per il comando e le dita restano sopra i tetti.
        for age in [j*.02 for j in range(25)]+[.366,.7,1.,1.4]:
            forms,proj = pose(age)
            hand = [f(v) for f,group in zip(forms,assets) for v in group]
            corners = [proj(p) for p in hand]
            top_x = min(proj(p)[0] for p in temple)
            self.assertGreater(min(p[2] for p in hand),roof+.40)
            self.assertGreater(min(p[1] for p in hand),max(p[1] for p in temple)+2.)
            self.assertLess(max(p[0] for p in corners)+.006,top_x)
            self.assertGreater(min(p[0] for p in corners),.22)
            self.assertGreater(min(p[1] for p in corners),.06)
            self.assertLess(max(p[1] for p in corners),.71)


if __name__ == "__main__":
    unittest.main()
