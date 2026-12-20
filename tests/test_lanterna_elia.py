"""Prove geometriche e di consegna degli indizi di Elia Mezzacorda."""
from collections import Counter
import math
import os
from pathlib import Path
import re
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT/"Tools"/"Blender")]
from test_varn_cenere import parse, array
from varn_pietra import grain, length, cross, sub, dot
import lanterna_mezzacorda as elia
del sys.path[:2]

SRC=(ROOT/"Source/LaGola/GolaLanternaElia.cpp").read_text(encoding="utf-8")
LIM={nome: [tuple(map(float,s.split(","))) for s in (lo,hi)]
     for nome,lo,hi in re.findall(r'\{TEXT\("(Elia\w+)"\), \{([^}]+)\}, \{([^}]+)\}\}',SRC)}


class IndiziElia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tex=grain()
        cls.pezzi={}
        for fabbrica in elia.FABBRICA:
            oggetto=fabbrica()
            cls.pezzi[oggetto.name]=oggetto.export(tex)

    def test_pivot_e_quote_dei_tre_glb(self):
        self.assertEqual(LIM.keys(),self.pezzi.keys())
        self.assertEqual(len(LIM),3)
        totale=0
        for nome,dati in self.pezzi.items():
            doc,buf=parse(dati)
            self.assertEqual(doc["nodes"],[{"name":nome,"mesh":0}])
            self.assertEqual(len(doc["meshes"]),1)
            punti=[]
            for g in doc["meshes"][0]["primitives"]:
                attr=g["attributes"]
                vs=array(doc,buf,attr["POSITION"])
                ns=array(doc,buf,attr["NORMAL"])
                uv=array(doc,buf,attr["TEXCOORD_0"])
                ii=[k[0] for k in array(doc,buf,g["indices"])]
                self.assertEqual(len(vs),len(ns))
                self.assertEqual(len(vs),len(uv))
                self.assertEqual(len(ii)%3,0)
                self.assertTrue(all(abs(length(n)-1.)<.0002 for n in ns))
                self.assertTrue(all(math.isfinite(x) for v in vs+uv for x in v))
                self.assertTrue(all(0<=idx<len(vs) for idx in ii))
                for i in range(0,len(ii),3):
                    a,b,c=[vs[j] for j in ii[i:i+3]]
                    self.assertGreater(length(cross(sub(b,a),sub(c,a))),1.e-10,nome)
                totale+=len(ii)//3
                punti.extend((100*x,100*y,100*z) for x,z,y in vs)
            for op,limite in zip((min,max),LIM[nome]):
                for asse,valore in zip(zip(*punti),limite):
                    self.assertAlmostEqual(op(asse),valore,delta=.03,msg=nome)
        self.assertLess(totale,40000)

    def test_lanterna_senza_luce_e_sopra_bacheca(self):
        lo,hi=LIM["EliaLanterna"]
        self.assertLessEqual(abs(-1050+lo[0]-(-1100)),.5)
        self.assertGreater(370+lo[2],300+24)
        self.assertLess(370+hi[2],700)
        self.assertTrue(75<=hi[2]-lo[2]<=95)
        doc,_=parse(self.pezzi["EliaLanterna"])
        self.assertTrue(all("emissiveFactor" not in p for p in doc["materials"]))
        self.assertNotIn("PointLight",SRC)

    def test_manico_e_targhetta(self):
        lo,hi=LIM["EliaResti"]
        self.assertTrue(-.5<=lo[2]<=0)
        self.assertLess(hi[2],17)
        for segno in ((16,-35,7),(42,-30,12)):
            self.assertTrue(all(a<=x<=b for a,x,b in zip(lo,segno,hi)))
        # Anche a manico rotto la sezione della corda ha tre capi.
        for rotta in (False,True):
            metalli=elia.impugnatura(rotta).parts
            self.assertIn("Trama",metalli)
            self.assertIn("Ottone",metalli)
            self.assertIn("Cannella",metalli)
        visto=[]
        originale=elia.sigla
        def registra(m,testo,*args):
            visto.append(testo)
            originale(m,testo,*args)
        elia.sigla=registra
        try:
            elia.resti()
        finally:
            elia.sigla=originale
        self.assertEqual(visto,["ELIA","MEZZACORDA","S"])

    def test_nessuna_lettera_coperta_dalla_scarsella(self):
        # Un raggio verso il fronte della placca non deve colpire il cuoio.
        m=elia.resti()
        n=(math.sin(.886)*math.sin(.094),-math.sin(.886)*math.cos(.094),math.cos(.886))
        def profondita(p):
            return dot(sub(p,(.16,-.35,.07)),n)
        scritta=m.parts["Avorio"][0]
        self.assertTrue(all(profondita(p)>.0058 for p in scritta))
        for mat in ("QuerciaFumo","Ceralacca"):
            for p in m.parts[mat][0]:
                if abs(p[0]-.16)<.081 and p[1]<-.256:
                    self.assertLess(profondita(p),.0058,(mat,p))

    def test_luna_chiusa_e_centrata_con_rilievo(self):
        doc,buf=parse(self.pezzi["EliaLuna"])
        self.assertEqual(len(doc["materials"]),1)
        self.assertEqual(doc["materials"][0]["emissiveTexture"]["index"],0)
        self.assertEqual(LIM["EliaLuna"],[(-190.,)*3,(190.,)*3])
        mesh=doc["meshes"][0]["primitives"][0]
        v=array(doc,buf,mesh["attributes"]["POSITION"])
        uv=array(doc,buf,mesh["attributes"]["TEXCOORD_0"])
        self.assertTrue(all(.01<t<.99 for cod in uv for t in cod))
        ind=[j[0] for j in array(doc,buf,mesh["indices"])]
        lati=Counter()
        for a,b,c in zip(ind[::3],ind[1::3],ind[2::3]):
            self.assertGreater(dot(cross(sub(v[b],v[a]),sub(v[c],v[a])),v[a]),0.)
            for p,q in ((a,b),(b,c),(c,a)):
                lati[tuple(sorted((p,q)))]+=1
        self.assertEqual(set(lati.values()),{2})
        self.assertEqual(len(v)-len(lati)+len(ind)//3,2)
        raggi=list(map(length,v))
        self.assertGreater(max(raggi)-min(raggi),.046)
        self.assertTrue(min(raggi)>1.77 and max(raggi)<1.96)

    def test_un_attore_per_indizio_senza_collisione(self):
        self.assertIn("EComponentMobility::Movable",SRC)
        self.assertIn("ECollisionEnabled::NoCollision",SRC)
        self.assertIn("Id == Lanterna ? GM->InteriorActors : GM->FloorActors",SRC)
        self.assertIn("Gia->ActorHasTag(Marchio)",SRC)
        self.assertNotIn("Interactables",SRC)
        self.assertNotIn("Flags.Add",SRC)
        self.assertNotIn("SaveGame(",SRC)

    def test_tre_modelli_su_disco(self):
        dir_modelli=os.environ.get("GOLA_ELIA")
        if not dir_modelli:
            self.skipTest("Controllo facoltativo di tre file locali")
        for nome,buf in self.pezzi.items():
            file=Path(dir_modelli)/(nome+".glb")
            self.assertTrue(file.read_bytes()==buf,nome)


if __name__=="__main__":
    unittest.main()
