"""Il Fondo, ingresso reale, memoria della culla, tiranti e spazi del duello."""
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
import fondo_di_sale as arte
del sys.path[:2]

SRC=(ROOT/"Source/LaGola/GolaFondoSale.cpp").read_text(encoding="utf-8")
LIMITI={nome: [tuple(map(float,s.split(","))) for s in (lo,hi)]
        for nome,lo,hi in re.findall(r'\{TEXT\("(Fondo\w+)"\), \{([^}]+)\}, \{([^}]+)\}\}',SRC)}


def vertici(forma,materiale=None):
    for nome,(pos,_,_,_) in forma.parts.items():
        if materiale is None or nome==materiale:
            yield from pos


def apotema(x,y):
    passo=math.tau/28
    a=math.atan2(y,x)
    return math.hypot(x,y)*math.cos(a-round(a/passo)*passo)


def progetto(p):
    # Posizione e assi della fotocamera del primo ingresso assistito.
    occhio=(-14.98,-15.06,3.56)
    d=sub(p,occhio)
    c,s=math.cos(math.radians(6.5)),math.sin(math.radians(6.5))
    asse=.6*d[0]+.8*d[1]
    fondo=c*asse-s*d[2]
    return (480+480*(-.8*d[0]+.6*d[1])/fondo,270-480*(s*asse+c*d[2])/fondo,fondo)


class Fondo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tex=grain()
        cls.forme={m.name:m for m in (crea() for crea in arte.FABBRICA)}
        cls.pezzi={n:m.export(tex) for n,m in cls.forme.items()}

    def test_struttura_e_limiti(self):
        self.assertEqual(LIMITI.keys(),self.pezzi.keys())
        self.assertEqual(len(LIMITI),5)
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
                    self.assertTrue(mat["name"].endswith(("_Luna","_Tiepido")))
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
        self.assertEqual(totale,92458)
        self.assertLess(sum(map(len,self.pezzi.values())),5500000)


    def test_pareti_duello_e_volta(self):
        sala=self.forme["FondoVolta"]
        bassi=[(x,y) for x,y,z in vertici(sala) if z<3]
        self.assertGreater(len(bassi),10000)
        # Collisioni originali dei 28 cubi, r=28,50 m, capsula di 38 cm.
        self.assertGreater(min(apotema(x,y) for x,y in bassi),28.50-.38)
        lunette={round(math.atan2(y,x)*28/math.tau)%28
                 for x,y,z in vertici(sala,"Luna") if z<7}
        self.assertEqual(lunette,set(range(0,28,4)))
        pavimento=self.forme["FondoSale"]
        r=max(math.hypot(x,y) for x,y,z in vertici(pavimento) if z<.007)
        self.assertGreater(r*math.cos(math.pi/112),28.5/math.cos(math.pi/28))
        self.assertLess(max(v[2] for v in vertici(pavimento)),.03)

    def test_cento_segni_e_dieci_padroni(self):
        trovati={}
        for m in ("Salamoia","Foglia"):
            p=[(x,y) for x,y,z in vertici(self.forme["FondoSale"],m)
               if abs(z-.022)<1e-6 and 13.10<math.hypot(x,y)<14.67]
            self.assertEqual(len(p),40 if m=="Foglia" else 360)
            for i in range(0,len(p),4):
                x,y=[sum(v)/4 for v in zip(*p[i:i+4])]
                k=round(math.atan2(y,x)*100/math.tau)%100
                self.assertNotIn(k,trovati)
                trovati[k]=m
        self.assertEqual(trovati,{k:("Foglia" if k%10==0 else "Salamoia") for k in range(100)})

    def test_campana_cava_e_tiranti(self):
        campana=self.forme["FondoCampana"]
        self.assertGreater(min(z for _,_,z in vertici(campana)),6.15)
        libero=min(math.hypot(x-10.65,y-14.2) for x,y,z in vertici(campana) if z<8.)
        self.assertGreater(libero,1.)
        sospensioni=[p for p in vertici(campana,"Piombo") if p[2]>17.]
        for i in (-1,0,1):
            # Ogni tirante attraversa la superficie della volta.
            x=10.65+i*2.841
            y=14.2+(1.72 if i else -2.72)
            r=math.hypot(x,y)
            if r>19.69:
                h=18.015-(r-19.69)*2.555/4.43
            else:
                h=20.05-(r-14.62)*2.035/5.07
            self.assertGreater(max(c for a,b,c in sospensioni if math.hypot(a-x,b-y)<.09),h)

    def test_ingresso_e_culla(self):
        # I raggi dal primo fotogramma alla culla restano interni all'anello
        # e sotto la campana. L'occlusione del corpo di Abel si verifica in gioco.
        mem=self.forme["FondoMemorie"]
        self.assertTrue(all(abs(x)>.45 or abs(y-6.)>.30 for x,y,_ in vertici(mem)))
        intarsio=max(z for x,y,z in vertici(self.forme["FondoSale"]) if math.hypot(x,y-6.)<1.6)
        self.assertGreater(min(z for x,y,z in vertici(mem,"Cera")),intarsio+.0005)
        for x in (-.45,0.,.45):
            for y in (5.7,6.,6.3):
                for z in (.08,.25,.5):
                    a,b,d=progetto((x,y,z))
                    self.assertTrue(441<a<531 and 224<b<320 and 24<d<28)
                    for i in range(101):
                        t=i/100
                        v=tuple(u+(f-u)*t for u,f in zip((-14.98,-15.06,3.56),(x,y,z)))
                        self.assertTrue(.07<v[2]<6.15 and math.hypot(*v[:2])<25)

    def test_arco_a_terra_e_fuori_dal_corpo(self):
        a=math.radians(62)
        arco=self.forme["FondoArco"]
        for x,y,z in vertici(arco):
            u,v=.85+x*math.cos(a)-y*math.sin(a),.13+x*math.sin(a)+y*math.cos(a)
            self.assertGreater(math.hypot(u,v),.47)
            self.assertTrue(.016<.008+z<.09)
            for mx,my in [(3.5,4.7),(5.10,2.8)]:
                self.assertGreater(math.hypot(mx+u,my+v-6.),1.8)
        for voce in ("GM->FinMiraA.Get()", "GM->InteriorActors.Contains(Mira)",
                     "mira_morta", "bArco ? Totale : Arco", "Piedi.X + 85.", "Piedi.Y + 13.",
                     "Centro.Z + .8", "Rot.Yaw = 62."):
            self.assertIn(voce,SRC)

    def test_luci_ed_esclusione_dal_gioco(self):
        for parola in ("CurrentFloor != 101", 'TEXT("finale_fondo")', "Annulla()",
                       "NoCollision","SetCanEverAffectNavigation(false)", "SetGenerateOverlapEvents(false)",
                       "SetCastShadows(false)","SetCastShadow(false)","SetCullDistance(0.f)",
                       "bNeverDistanceCull = true","ActorHasTag(TagRadice)","GolaEpilogo::Canto(GM)",
                       "3400.f / 9000.f","A->Destroy()","GM->InteriorActors.Add(Creati[N])"):
            self.assertIn(parola,SRC)
        for parola in ("Flags.Add","Flags.Remove","GM->FloorActors","SetActorLocation",
                       "SetLifeSpan","GM->Interactables","AddToRoot", "FTimerHandle"):
            self.assertNotIn(parola,SRC)
        self.assertLess(SRC.index("if (!Accendi("),SRC.index("GM->InteriorActors.Add"))
        dati=SRC.split("static const FLume Luci[] = {",1)[1].split("};",1)[0]
        righe=[r for r in dati.splitlines() if "{{" in r]
        luci=[list(map(float,re.findall(r"-?(?:\d+\.?\d*|\.\d+)",r))) for r in righe]
        self.assertEqual(len(luci),5)
        for l in luci:
            self.assertEqual(len(l),8)
            self.assertTrue(0<l[3]<=4900 and 0<l[4]<=12600)
            self.assertTrue(all(0<q<=1 for q in l[5:]))
        for punto in [(0,600,26),(0,300,150),(510,280,10),(1065,1420,700)]:
            self.assertGreaterEqual(sum(math.dist(punto,l[:3])<l[3] for l in luci),2)

    @unittest.skipUnless(os.environ.get("GOLA_FONDO"),"Fornire la radice della consegna dei modelli")
    def test_identita_consegna(self):
        cartella=Path(os.environ["GOLA_FONDO"])/"OggettiDungeon"/"Cenere"
        for nome,dati in self.pezzi.items():
            disco=(cartella/(nome+".glb")).read_bytes()
            self.assertEqual(len(disco),len(dati))
            self.assertTrue(disco==dati,nome)


if __name__=="__main__":
    unittest.main()
