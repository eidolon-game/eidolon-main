"""Dimensioni, orientamento e stabilità del corredo dei Discensori."""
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
import accampamento_gilda as arte
del sys.path[:2]

SRC=(ROOT/"Source/LaGola/GolaCampoGilda.cpp").read_text(encoding="utf-8")
LIMITI={nome: [tuple(map(float,s.split(","))) for s in (lo,hi)]
        for nome,lo,hi in re.findall(r'\{TEXT\("(Campo\w+)"\), \{([^}]+)\}, \{([^}]+)\}\}',SRC)}


class Campo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tex=grain()
        cls.forme={m.name:m for m in (crea() for crea in arte.FABBRICA)}
        cls.pezzi={n:m.export(tex) for n,m in cls.forme.items()}

    def test_struttura_e_limiti(self):
        self.assertEqual(LIMITI.keys(),self.pezzi.keys())
        self.assertEqual(len(LIMITI),4)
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
                if "emissiveFactor" in mat:
                    self.assertIn(nome,("CampoErbe","CampoVena"))
                    self.assertLess(max(mat["emissiveFactor"]),.18)
                else:
                    self.assertIn("normalTexture",mat)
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
        self.assertLess(totale,22000)

    def test_volume_tenda_e_paletti(self):
        punti=[p for vs,_,_,_ in self.forme["CampoGilda"].parts.values() for p in vs]
        for x,y,z in punti:
            self.assertLess(abs(x),1.5)
            self.assertLess(abs(y),1.1)
            self.assertLess(z,2.2)
            self.assertGreater(z,-.14)
        # Affondano i quattro angoli. Non resta sospesa la falda davanti.
        for s in (-1,1):
            for t in (-1,1):
                self.assertTrue(any(x*s>1.3 and y*t>.9 and z<0 for x,y,z in punti))
        tela=self.forme["CampoGilda"].parts["TelaGilda"][0]
        self.assertGreater(max(p[2] for p in tela),2.16)
        self.assertLess(min(p[2] for p in tela if p[1]<-.96 and abs(p[0])<.4),.0)

    def test_chiusura_rivolta_a_sud(self):
        tenda=self.forme["CampoGilda"].parts
        occhielli=[(x,y,z) for x,y,z in tenda["Ottone"][0] if abs(x)<.126 and z<1.27]
        self.assertGreater(len(occhielli),200)
        self.assertTrue(all(y<-1.02 for x,y,z in occhielli))
        self.assertTrue(all(any(x*s>.06 for x,_,_ in occhielli) for s in (-1,1)))
        self.assertGreater(max(p[2] for p in occhielli)-min(p[2] for p in occhielli),.91)

    def test_risorse_distinte_e_radicamento(self):
        for nome,sagoma,h in (("CampoErbe","Foglia",.53),("CampoVena","Cristallo",.53),
                              ("CampoOssa","Osso",.31)):
            modello=self.forme[nome]
            self.assertIn(sagoma,modello.parts)
            v=modello.parts["Basalto"][0]
            self.assertLess(min(p[2] for p in v),-.04)
            self.assertGreater(max(p[2] for p in v),0)
            basso,alto=LIMITI[nome]
            self.assertGreater(alto[2]*.01,h)
            self.assertLess(alto[2],60.)
            r=40. if nome=="CampoVena" else 30.
            self.assertLess(max(abs(a) for a in basso[:2]+alto[:2]),r)

    def test_muso_senza_parti_sospese(self):
        parti=self.forme["CampoOssa"].parts
        for sign in (-1,1):
            narici=[p for p in parti["Basalto"][0] if p[2]>.097 and p[1]<-.23 and p[0]*sign>0]
            self.assertGreater(len(narici),10)
            # La conca ossea è una superficie chiusa. Parte del segno è
            # all'interno e parte fuori della sua sezione frontale.
            superficie=[p for p in parti["Osso"][0] if abs(p[0]-.019*sign)<.017 and
                        .10<p[2]<.14 and p[1]<-.226]
            self.assertTrue(superficie)
            taglio=min(p[1] for p in superficie)
            self.assertLess(min(p[1] for p in narici),taglio)
            self.assertGreater(max(p[1] for p in narici),taglio)

    def test_rotazione_unica_e_offset(self):
        # Controprova del calcolo di SetAbsolute(false,false,true) su marcatori
        # scalati in modo non uniforme. I 360 orientamenti sono già sulla radice.
        for nome,(sx,sy,sz),h in (("CampoGilda",(3.,2.2,2.2),110.),
                                  ("CampoVena",(.8,.8,.6),30.),
                                  ("CampoErbe",(.6,.6,.4),30.),
                                  ("CampoOssa",(.6,.6,.4),30.)):
            b,a=LIMITI[nome]
            for ang in range(360):
                c=math.cos(math.radians(ang))
                s=math.sin(math.radians(ang))
                for x,y,z in (a,b,(0.,-100.,0.)):
                    # Avanti in -Y, la pianta resta nel riferimento del cubo.
                    u,v,w=c*x-s*y,s*x+c*y,z+h+(-h/sz)*sz
                    self.assertAlmostEqual((u*c+v*s)/sx,x/sx)
                    self.assertAlmostEqual((v*c-u*s)/sy,y/sy)
                    self.assertAlmostEqual(w,z)
                    if y==-100.:
                        self.assertAlmostEqual(u*s-v*c,100.)

    def test_visibilita_e_gestione_del_segnalino(self):
        for firma in ("GolaTendaGilda","GolaRisorsaCenere"):
            self.assertIn("bool "+firma+"(",SRC)
        for tipo in ("erbe","minerale","ossa"):
            self.assertIn('FCString::Strcmp(Tipo,TEXT("'+tipo+'")) == 0',SRC)
        for frammento in ("ECollisionEnabled::NoCollision","SetCanEverAffectNavigation(false)",
                          "BodyInstance.bAutoWeld = false","SetGenerateOverlapEvents(false)",
                          "IsRegistered()","GetAttachParent() != Base","SetupAttachment(Base)",
                          "Parte->ComponentHasTag(Marchio)","SetAbsolute(false,false,true)",
                          "SetRelativeRotation(FRotator::ZeroRotator)","Appoggio / Scala",
                          "110. : 30.","Base->SetVisibility(false,false)","Vista->DestroyComponent()"):
            self.assertIn(frammento,SRC)
        for frammento in ("Interactables","SetActor","Base->SetCollision","SetWorld",
                          "SpawnActor","Tick(","PointLight","GolaTerrenoAltezza"):
            self.assertNotIn(frammento,SRC)
        self.assertGreater(SRC.index("Base->SetVisibility"),SRC.index("Vista->RegisterComponent"))
        self.assertEqual(SRC.count("SetRelativeRotation("),1)

    @unittest.skipUnless(os.getenv("GOLA_CAMPO"),"modelli originali")
    def test_corrispondenza_dei_quattro_glb(self):
        base=Path(os.environ["GOLA_CAMPO"])/"OggettiDungeon"/"Cenere"
        for nome,dati in self.pezzi.items():
            self.assertEqual(dati,(base/(nome+".glb")).read_bytes())


if __name__=="__main__":
    unittest.main()
