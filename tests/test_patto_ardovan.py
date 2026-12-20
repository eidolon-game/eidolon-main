"""Il baratto del primo re nei tre modelli, senza avviare l'editor."""
import math
import os
from pathlib import Path
import re
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT/"Tools"/"Blender")]
from test_varn_cenere import parse, array
from varn_pietra import cross, sub, length, grain
import patto_ardovan as arte
del sys.path[:2]

SRC=(ROOT/"Source/LaGola/GolaPattoArdovan.cpp").read_text(encoding="utf-8")
LIMITI={nome: [tuple(map(float,s.split(","))) for s in (lo,hi)]
        for nome,lo,hi in re.findall(r'\{TEXT\("(Ardovan\w+)"\), \{([^}]+)\}, \{([^}]+)\}\}',SRC)}


def visibili(re, x0, d, z0):
    """Proiezione della spalla dal cartello. Il reticolo ha passo di un centimetro."""
    def proietta(p):
        x,y,z=p
        e=d/(d+y)
        return 100*((x-x0)*e+x0),100*((z-z0)*e+z0),e

    # Solo i frammenti di Sale sopra il gomito e a destra del fermaglio
    # appartengono alla mano della regina. Le dita del re possono coprirli.
    mano={}
    profondita={}
    for mat,(pos,_,_,facce) in re.parts.items():
        vert=[proietta(p) for p in pos]
        for j in range(0,len(facce),3):
            i1,i2,i3=facce[j:j+3]
            a,b,c=vert[i1],vert[i2],vert[i3]
            if max(a[0],b[0],c[0])<27 or min(a[0],b[0],c[0])>88: continue
            if max(a[1],b[1],c[1])<246 or min(a[1],b[1],c[1])>351: continue
            u,v=b[0]-a[0],b[1]-a[1]
            r,s=c[0]-a[0],c[1]-a[1]
            det=u*s-v*r
            if abs(det)<.00001: continue
            regina=mat=="Sale" and min(pos[i][0] for i in (i1,i2,i3))>.27
            for y in range(math.ceil(min(a[1],b[1],c[1])),1+math.floor(max(a[1],b[1],c[1]))):
                for x in range(math.ceil(min(a[0],b[0],c[0])),1+math.floor(max(a[0],b[0],c[0]))):
                    f=((x-a[0])*s-(y-a[1])*r)/det
                    g=((y-a[1])*u-(x-a[0])*v)/det
                    if min(f,g,1.-f-g)<0.: continue
                    e=f*b[2]+g*c[2]+(1.-f-g)*a[2]
                    p=(x,y)
                    if regina: mano[p]=max(mano.get(p,0.),e)
                    profondita[p]=max(profondita.get(p,0.),e)
    return sum(e>=profondita[p]-.0001 for p,e in mano.items()),len(mano)


class Patto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tex=grain()
        cls.forme={m.name:m for m in (crea() for crea in arte.FABBRICA)}
        cls.pezzi={n:m.export(tex) for n,m in cls.forme.items()}

    def test_struttura_e_limiti(self):
        self.assertEqual(LIMITI.keys(),self.pezzi.keys())
        self.assertEqual(len(LIMITI),3)
        totale=0
        for nome,contenuto in self.pezzi.items():
            doc,buf=parse(contenuto)
            self.assertEqual(doc["nodes"],[{"name":nome,"mesh":0}])
            self.assertEqual(len(doc["meshes"]),1)
            self.assertLessEqual(len(doc["materials"]),8)
            self.assertEqual(len(doc["images"]),2)
            punti=[]
            for g in doc["meshes"][0]["primitives"]:
                mat=doc["materials"][g["material"]]
                self.assertNotIn("emissiveFactor",mat)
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
            for op,limite in zip((min,max),LIMITI[nome]):
                for asse,valore in zip(zip(*punti),limite):
                    self.assertAlmostEqual(op(asse),valore,delta=.03,msg=nome)
        self.assertLess(totale,30000)

    def test_piedi_e_ingombro(self):
        basso,alto=LIMITI["ArdovanRe"]
        self.assertEqual(basso[2],0.)
        self.assertTrue(345.<alto[2]<365.)
        self.assertLessEqual(max(map(abs,basso[:2]+alto[:2])),110.)
        re_pos=self.forme["ArdovanRe"].parts["Basalto"][0]
        for s in (1,-1):
            appoggi=[v for v in re_pos if v[2]==0 and v[0]*s>0]
            self.assertGreater(len(appoggi),12)
            self.assertGreater(max(p[1] for p in appoggi)-min(p[1] for p in appoggi),.46)

    def test_terza_mano_visibile_dal_cartello(self):
        for x,d,z in [(0,3.,.46),(-.74,3.8,.46),(.74,3.8,.46),(0,4.55,.61)]:
            chiari,tot=visibili(self.forme["ArdovanRe"],x,d,z)
            self.assertGreater(chiari,230,(x,d,z,chiari,tot))
            self.assertGreater(chiari/tot,.6,(x,d,z,chiari,tot))

    def test_stessa_corona_e_interno_cavo(self):
        piccola=self.forme["ArdovanCorona"]
        grande=arte.corona()
        re_piazza=self.forme["ArdovanRe"]
        for mat,(punti,_,_,_) in grande.parts.items():
            recupero=piccola.parts[mat][0]
            self.assertEqual(len(recupero),len(punti))
            presenti=set(re_piazza.parts[mat][0])
            for i,(x,y,z) in enumerate(punti):
                self.assertIn((x,y-.043,z+3.264),presenti)
                self.assertLess(math.dist(recupero[i],(.888*x,.888*y,.888*z)),1.e-7)
        for pos,_,_,indici in piccola.parts.values():
            for i in range(0,len(indici),3):
                # Un piano tangente a un cilindro interno separa la faccia dall'asse.
                vs=[pos[j] for j in indici[i:i+3]]
                x=sum(v[0] for v in vs)
                y=sum(v[1] for v in vs)
                self.assertGreater(min(x*p+y*q for p,q,_ in vs),.125*math.hypot(x,y))
        minimo,massimo=LIMITI["ArdovanCorona"]
        self.assertEqual(minimo[2],0.)
        for k in (0,1):
            self.assertTrue(40.<massimo[k]-minimo[k]<50.)

    def test_parete_e_verso_del_fagotto(self):
        modello=self.forme["ArdovanRilievo"]
        punti=[p for vs,_,_,_ in modello.parts.values() for p in vs]
        self.assertGreater(min(p[0] for p in punti),-.0001)
        self.assertLess(max(p[0] for p in punti),.13)
        self.assertEqual(LIMITI["ArdovanRilievo"][1][1:],(65.,41.))
        # Il lino è a sinistra di chi guarda verso -X, le mani vuote a destra.
        lino=[p for p in modello.parts["Sale"][0] if p[1]<0]
        mani=[p for p in modello.parts["Sale"][0] if p[1]>0]
        self.assertTrue(lino and mani)
        self.assertLess(max(p[1] for p in lino),-.145)
        self.assertGreater(min(p[1] for p in mani),.36)
        for deg in range(360):
            c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg))
            for x,y,z in (p for p in punti[::51]):
                wx,wy=c*x-s*y,s*x+c*y
                self.assertAlmostEqual(c*wx+s*wy,x)
                self.assertAlmostEqual(c*wy-s*wx,y)

    def test_ritorno_e_ripiego(self):
        for firma in ("GolaStatuaArdovan","GolaIncisionePatto","GolaCoronaPatto"):
            self.assertIn("AActor* "+firma+"(",SRC)
        for frammento in ("ECollisionEnabled::NoCollision","SetCanEverAffectNavigation(false)",
                          'TEXT("GolaNoTerreno")',"Gia->ActorHasTag(Marchio)",
                          "GetActorLocation().Equals(Punto","GetActorRotation().Equals(Direzione",
                          "Corpo->SetStaticMesh(Forma)","Oggetto->Destroy();","GM->FloorActors.Add(Oggetto)"):
            self.assertIn(frammento,SRC)
        for frammento in ("Interactables","World.","SaveGame","Tick(","PointLight","GolaTerrenoAltezza"):
            self.assertNotIn(frammento,SRC.replace('#include "Engine/World.h"',''))

    @unittest.skipUnless(os.getenv("GOLA_ARDOVAN"),"modelli originali")
    def test_corrispondenza_dei_tre_glb(self):
        base=Path(os.environ["GOLA_ARDOVAN"])/"OggettiDungeon"/"Cenere"
        for nome,dati in self.pezzi.items():
            self.assertEqual(dati,(base/(nome+".glb")).read_bytes())


if __name__=="__main__":
    unittest.main()
