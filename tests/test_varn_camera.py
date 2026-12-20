"""Esame geometrico dei modelli, delle distanze e delle visuali all'arrivo."""
from itertools import permutations
import math
import os
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "Tools" / "Blender"
SRC = ROOT / "Source" / "LaGola"
sys.path[:0] = [str(TOOLS),str(ROOT/"tests")]
import varn_camera as workshop
from varn_pietra import cross, dot, sub, grain, spot
from test_varn_cenere import parse, array
del sys.path[:2]


def faces(model):
    for pts, _, _, ids in model.parts.values():
        for i in range(0,len(ids),3):
            yield tuple(pts[j] for j in ids[i:i+3])


def hit(start, dest, face):
    a,b,c = face
    e1,e2 = sub(b,a),sub(c,a)
    direction = sub(dest,start)
    p = cross(direction,e2)
    det = dot(e1,p)
    if abs(det)<1.e-10:
        return False
    rel = sub(start,a)
    u = dot(rel,p)/det
    if u<0 or u>1:
        return False
    q = cross(rel,e1)
    v = dot(q,direction)/det
    return 0<=v<=1-u and .00001<dot(q,e2)/det<.99999


def visible(start, target, triangles):
    return not any(hit(start,target,f) for f in triangles)


def camera(y, pitch):
    # GolaCharacter usa 470 cm al chiuso e scostamento laterale 115, alto 210.
    a = math.radians(pitch)
    return (-1.15,y-4.7*math.cos(a)-2.1*math.sin(a),.92-4.7*math.sin(a)+2.1*math.cos(a))


def ring_limit(a):
    # Prima delle 24 facce della barriera che il raggio incontra.
    return 17.47/max(math.cos(a-k*math.tau/24) for k in range(24))


class CameraDiVarn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tex = grain()
        cls.models = {stone.name:stone for stone in workshop.parts()}
        cls.blobs = {key:stone.export(tex) for key,stone in cls.models.items()}
        cls.cpp = (SRC/"GolaVarnCamera.cpp").read_text(encoding="utf-8")
        cls.points = [workshop.polar(a,13.,1.2) for a in workshop.ANGLES]

    def test_sedi_dei_cinque_modelli(self):
        forms = re.findall(r'\{TEXT\("(Varn\w+)"\), \{([^}]+)\}, \{([^}]+)\}\}', self.cpp)
        self.assertEqual(len(forms),5)
        self.assertEqual(list(self.blobs),[name for name,_,_ in forms])
        for name,lo,hi in forms:
            doc,data = parse(self.blobs[name])
            self.assertEqual(doc["nodes"],[{"name":name,"mesh":0}])
            self.assertTrue(all("uri" not in v for v in doc["images"]+doc["buffers"]))
            self.assertEqual(len(doc["images"]),2)
            points = []
            for p in doc["meshes"][0]["primitives"]:
                points.extend(array(doc,data,p["attributes"]["POSITION"]))
            for limit,fn in ((lo,min),(hi,max)):
                for expected,axis in zip(map(float,limit.split(",")),(0,2,1)):
                    self.assertAlmostEqual(expected,100.*fn(q[axis] for q in points),delta=.1,msg=name)

    def test_facce_materiali_e_costo_massimo(self):
        totals = {}
        for name,blob in self.blobs.items():
            ntri = 0
            doc,data = parse(blob)
            self.assertLessEqual(len(doc["materials"]),10)
            for primitive in doc["meshes"][0]["primitives"]:
                attrs = primitive["attributes"]
                points = array(doc, data, attrs["POSITION"])
                normals = array(doc, data, attrs["NORMAL"])
                uv = array(doc, data, attrs["TEXCOORD_0"])
                self.assertEqual(len(points),len(normals))
                self.assertEqual(len(points),len(uv))
                self.assertTrue(all(abs(dot(v,v)-1.)<2e-6 for v in normals))
                self.assertTrue(all(math.isfinite(x) for v in points + uv for x in v))
                idx = [v for v, in array(doc,data,primitive["indices"])]
                self.assertEqual(len(idx)%3,0)
                ntri += len(idx)//3
                for a,b,c in zip(idx[::3],idx[1::3],idx[2::3]):
                    e = cross(sub(points[b],points[a]),sub(points[c],points[a]))
                    self.assertGreater(dot(e,e),1.e-19,name)
            totals[name] = ntri
        self.assertLessEqual(sum(totals.values())+2*(totals["VarnArteria"]+totals["VarnAfflusso"]),52000)

    def test_volta_chiusa_e_pavimento_interno(self):
        mesh = self.models["VarnCatino"]
        shell = list(faces(mesh))
        for k in range(24):
            a = math.tau*(k+.431)/24
            p = (0.,0.,3.8)
            self.assertFalse(visible(p,workshop.polar(a,23.,7.),shell))
            self.assertFalse(visible(p,workshop.polar(a,12.,23.),shell))
        self.assertFalse(visible((1.,1.,.51),(1.,1.,-.51),shell))
        # Il bordo non può far uscire dai 20 metri del pavimento portante.
        self.assertIn("FVector(78.,252.,725.)",self.cpp)
        self.assertIn("1825.,0.,660.",self.cpp)
        for k in range(1440):
            a = math.tau*k/1440
            r = ring_limit(a)
            self.assertLess(r,20.)
            self.assertGreaterEqual(r,17.47)
            self.assertLessEqual(r*math.sin(math.pi/24),2.52)

    def test_camera_di_arrivo_e_passaggio(self):
        # Il giocatore deve vedere il centro del cuore mentre la vena dietro
        # di lui è ancora intatta. Prova anche il vecchio caso per regressione.
        p = self.points[2]
        a = workshop.ANGLES[2]
        vein = [tuple(workshop.local(p,a,q) for q in f) for f in faces(self.models["VarnArteria"])]
        new = [camera(-6.9,d) for d in (-19,-15,-12,-9,-6,-3,0,6)]
        self.assertTrue(all(visible(eye,(0.,7.65,2.28),vein) for eye in new))
        self.assertTrue(all(visible(eye,(0.,-6.9,1.4),vein) for eye in new))
        old = [camera(-12.,d) for d in (-19,-15,-12,-9,-6,-3,0,6)]
        self.assertTrue(any(not visible(eye,(0.,-12.,1.4),vein) for eye in old))
        # Finestra di passaggio di 100 cm dal punto a -12 m fino a +6,30 m.
        self.assertGreater(math.dist(p[:2],(0.,-12.)),.5+.37)
        self.assertGreater(9.-6.3,1.95+.5)
        self.assertTrue(all(math.dist(p[:2],(0.,-6.9))>3.4 for p in self.points))
        self.assertLess(max(q[1] for face in vein for q in face),-12.5)

    def test_sequenze_con_e_senza_mappa(self):
        # Queste posizioni di prova mantengono il centro della capsula
        # raggiungibile a piedi e tutti e tre i tagli separati.
        def viable(pos,active):
            if math.hypot(*pos)>17.47-.5:
                return False
            if math.dist(pos,(0.,9.))<1.95+.5:
                return False
            if any(math.dist(pos,(d*3.83,15.12))<1.16+.5 for d in (-1,1)):
                return False
            return all(math.dist(self.points[i][:2],pos)>=.37+.5 for i in active)
        count = 0
        for n in (3,2,1,0):
            for seq in permutations(range(n)):
                here = (0.,-6.9)
                live = set(range(n))
                for i in (*seq,3):
                    actor = self.points[i] if i<3 else workshop.PULSE
                    there = tuple(x*.84 for x in actor[:2]) if i<3 else (0.,6.3)
                    self.assertLess(math.dist(actor[:2],there),3.4)
                    self.assertLess(abs(actor[2]-.92),3.)
                    for j in range(161):
                        x,y = (a+(b-a)*j/160 for a,b in zip(here,there))
                        self.assertTrue(viable((x,y),live), (seq,i,(x,y)))
                    live.discard(i)
                    here = there
                count += 1
        self.assertEqual(count,10)

    def test_canali_ancorati_ai_due_estremi(self):
        for p,a in zip(self.points,workshop.ANGLES):
            delta = sub(workshop.PULSE,p)
            length = math.hypot(*delta[:2])
            angle = math.atan2(delta[1],delta[0])-a
            for t in (0.,.05,.25,.5,.75,.95,1.):
                q = workshop.local((0.,0.,-1.2),angle,(length*t,0.,0.))
                real = workshop.local(p,a,q)
                expected = spot(p,workshop.PULSE,t)
                self.assertLess(math.dist(real[:2],expected[:2]),1.e-10)
                self.assertAlmostEqual(real[2],0.)
        self.assertIn("Asse.Size()/1000.",self.cpp)
        self.assertIn("Ornamento(Vaso, Modelli[Afflusso]",self.cpp)

    def test_ripiego_e_scelta(self):
        self.assertLess(self.cpp.index("!Valida("),self.cpp.index("SpawnActor<AStaticMeshActor>"))
        self.assertLess(self.cpp.rindex("return Ripiego()"),self.cpp.index("GM->InteriorActors.Add("))
        self.assertLess(self.cpp.index("Parte->Destroy()"),self.cpp.index("GM->Interactables.Add("))
        self.assertEqual(self.cpp.count('TEXT("fin_squarcia")'),1)
        self.assertEqual(self.cpp.count('TEXT("fin_fuoco")'),1)
        self.assertIn("bDeciso ? 0 : FMath::Clamp(3-GM->FinSquarci",self.cpp)
        self.assertIn("Ritmo.Fine = bDeciso ? 3.f : -1.f",self.cpp)
        self.assertIn("GM->Flags.Contains(TEXT(\"fin_brucia\"))", self.cpp)
        self.assertNotRegex(self.cpp,r"GM->(World|FinSquarci|FinPasso|FinT|FinFase)\s*=(?!=)")
        for forbidden in ("SaveGame(", "TakeDamage(", "GM->Flags.Add", "SpawnActor<APointLight>"):
            self.assertNotIn(forbidden,self.cpp)

    @unittest.skipUnless(os.environ.get("GOLA_CAMERA_ARTE"),"cartella privata facoltativa")
    def test_consegna(self):
        folder = Path(os.environ["GOLA_CAMERA_ARTE"])/"OggettiDungeon"/"Cenere"
        for name,blob in self.blobs.items():
            self.assertEqual(blob,(folder/(name+".glb")).read_bytes(),name)


if __name__=="__main__":
    unittest.main()
