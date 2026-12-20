"""Controlli sui modelli originali e sulle otto pose di ogni stanza delle Cripte."""
from pathlib import Path
import json
import math
import os
import re
import struct
import sys
import unittest

REPO=Path(__file__).resolve().parents[1]
SRC=REPO/"Source"/"LaGola"
ALBERI=(SRC/"GolaAlberiVivi.cpp").read_text(encoding="utf-8-sig")
CASCATA=(SRC/"GolaFormeGiganti.cpp").read_text(encoding="utf-8-sig")
PASSI=(SRC/"GolaSalina.inl").read_text(encoding="utf-8-sig")
MARCHE=(SRC/"GolaSezioni.cpp").read_text(encoding="utf-8-sig")


def stanze(radice):
    for nome in ("sezioni","mano","catalogo"):
        righe=(radice / (nome+"_cripte.txt")).read_text(encoding="utf-8-sig").splitlines()
        for i,s in enumerate(righe):
            if s.startswith("@sezione "):
                yield s.split("|")[0][9:].strip(),s.split("|")[1].strip(),righe[i+1:i+21]


def varianti(m):
    for j in range(4):
        yield m
        yield [r[::-1] for r in m]
        m=list(map("".join,zip(*m[::-1])))


def gruppi(m):
    segni={(x,y) for y,s in enumerate(m) for x,t in enumerate(s) if t=="*"}
    while segni:
        a=min(segni,key=lambda q:(q[1],q[0]))
        segni.remove(a)
        pila=[a]
        for x,y in pila:
            for i,j in list(segni):
                if abs(i-x)<=1 and abs(j-y)<=1:
                    pila.append((i,j))
                    segni.remove((i,j))
        yield tuple(sum(q)/len(q) for q in zip(*pila))


def libera(m,i,j):
    return 0<=i<len(m[0]) and 0<=j<len(m) and m[j][i] not in "#oVlNOZuXQIWCATSBL=~ "


def radici(m,centri):
    ammesse=[]
    for x,y in centri[:10]:
        possibili=[]
        for j in range(int(y)-3,int(y)+3):
            for i in range(int(x)-3,int(x)+3):
                d=(i+.5-x)**2+(j+.5-y)**2
                if d>=6.26: continue
                if not all(libera(m,i+a,j+b) for a in range(-1,3) for b in range(-1,3) if a in (0,1) or b in (0,1)): continue
                if any(m[j+b][i+a] in "RKM" for a in range(2) for b in range(2)): continue
                if not all(260.*math.hypot(i-u,j-v)>=685. for u,v in ammesse): continue
                possibili.append((d,j,i))
        if possibili:
            _,j,i=min(possibili)
            ammesse.append((i,j))
    return ammesse


def casi():
    for nome,_,m in stanze(Path(os.environ["GOLA_DATI"])):
        for v in varianti(m):
            g=list(gruppi(v))[:10]
            yield nome,v,g,radici(v,g)


def originale(cartella,nome):
    d=Path(os.environ["GOLA_SORGENTI"])/cartella/"Modelli"
    doc=json.loads((d/(nome+".gltf")).read_text(encoding="utf-8-sig"))
    buf=(d/(nome+".bin")).read_bytes()
    punti=[]
    for n in doc["nodes"]:
        if set(n)-{"mesh","name"}: raise ValueError("Trasformazione non esaminata")
        mesh=doc["meshes"][n["mesh"]]
        for ix in {e["attributes"]["POSITION"] for e in mesh["primitives"]}:
            att=doc["accessors"][ix]
            gv=doc["bufferViews"][att["bufferView"]]
            if att["componentType"]!=5126 or att["type"]!="VEC3":
                raise ValueError("Coordinate inattese")
            off=gv.get("byteOffset",0)+att.get("byteOffset",0)
            step=gv.get("byteStride",12)
            for i in range(att["count"]):
                x,z,y=struct.unpack_from("<3f",buf,off+i*step)
                punti.append((100*x,100*y,100*z))
    return punti


class Salina(unittest.TestCase):
    def test_fuori_campo_e_corridoi(self):
        vuota=["."*20 for _ in range(20)]
        for larghezza in (1,2,3):
            stretta=[("#"*6+"."*larghezza).ljust(20,"#") for _ in range(20)]
            self.assertFalse(radici(stretta,[(7.,9.)]))
        presa=radici(vuota,[(9.5,9.5),(9.5,9.5)])
        self.assertEqual(presa,[(9,9)])
        due=radici(vuota,[(9.,9.),(9.2,9.3)])
        self.assertEqual(len(due),2)
        self.assertGreaterEqual(260.*math.dist(*due),685.)
        for segno in "ATSBLRKM=~VC":
            ostacolo=[list(row) for row in vuota]
            for i in range(6,14):
                for j in range(6,14): ostacolo[i][j]=segno
            self.assertFalse(radici(ostacolo,[(9.,9.)]))
        self.assertGreater(260./2.-46.-38.,40.)

    def test_sicurezza_e_reazioni(self):
        for v in ("N01_albero_A","GavFusto","ECB_No","GavPostiSale",
                  "GM->ZoneMap[Y*GM->MapN+X] > 1","GM->StairsUp,GM->StairsDown,GM->Lair,GM->CordaSu",
                  "Fusto->InitCapsuleSize","Fusto->BodyInstance.bAutoWeld = false",
                  "GavLibero()","D < 1000.f && GavLibero()","D < 500.f && GavLibero()",
                  "G.Tronco->GetWorld() != W","G.AvvisoT >= 0.f && !bContrario",
                  "G.bDono = true","G.AvvisoT >= 1.2f","bBassa ? 358.f","FMath::Min(P->MaxHP"):
            self.assertIn(v,ALBERI)
        self.assertIn("~*CRYrfwgnPHbqciGFJxkavsALTBS=KM",MARCHE)
        for s in ("46.","685.","1620.","6.26","bU || bV","bU && bV"):
            self.assertIn(s,PASSI)
        self.assertIn('TEXT("Monumenti"),TEXT("M01_A")',CASCATA)
        self.assertIn("GolaCascataSale",CASCATA)
        self.assertIn("Corpi->SetCanEverAffectNavigation(false)",CASCATA)
        self.assertIn("Corpi->SetCollisionEnabled(ECollisionEnabled::NoCollision)",CASCATA)

    @unittest.skipUnless(os.getenv("GOLA_DATI"),"piante delle sezioni")
    def test_stanze_e_margini(self):
        totale=presente=radici_ok=frutteti=0
        for nome,m,g,r in casi():
            totale+=1
            if g: presente+=1
            if "frutteto di sale vivo" in nome:
                frutteti+=1
                self.assertEqual(len(r),8)
            radici_ok+=len(r)
            for n,(x,y) in enumerate(r):
                for u,v in r[n+1:]:
                    self.assertGreaterEqual(260.*math.hypot(x-u,y-v),685.)
                for j,riga in enumerate(m):
                    for i,c in enumerate(riga):
                        if not libera(m,i,j):
                            dx=max(abs(x+.5-i)-.5,0.)
                            dy=max(abs(y+.5-j)-.5,0.)
                            self.assertGreater(260.*math.hypot(dx,dy),360.)
                        if c in "RKM":
                            self.assertGreater(260.*math.hypot(x+.5-i,y+.5-j),400.)
        self.assertGreaterEqual(totale,912)
        self.assertGreaterEqual(presente,336)
        self.assertGreaterEqual(frutteti,8)
        self.assertGreater(radici_ok,420)

    @unittest.skipUnless(os.getenv("GOLA_SORGENTI"),"sorgenti di Cenere")
    def test_chioma_corteccia_e_radici(self):
        punti=originale("NaturaLuci","N01_albero_A")
        lo,hi=min(z for x,y,z in punti),max(z for x,y,z in punti)
        for misura,valore in zip(zip(*punti),(720.55,506.75,787.19)):
            self.assertAlmostEqual(max(misura)-min(misura),valore,delta=.1)
        for h in (358.,620.):
            sc=h/(hi-lo)
            self.assertLess(lo*sc,-5.)
            self.assertLess(hi*sc,h)
            self.assertLess(max(math.hypot(x,y) for x,y,z in punti)*sc,324.)
            self.assertLess(max(math.hypot(x,y)*sc for x,y,z in punti if z*sc < 17.),149.)
            if h<400.: self.assertGreater(385.-hi*sc,30.)

    @unittest.skipUnless(os.getenv("GOLA_SORGENTI"),"sorgenti di Cenere")
    def test_cascata_esterna(self):
        punti=originale("Monumenti","M01_A")
        w,b,h=[max(v)-min(v) for v in zip(*punti)]
        cima=max(z for _,_,z in punti)
        self.assertGreater(h,3800.)
        self.assertLess(h,3960.)
        for n in (127,157,191):
            mezzo=n*130.
            corona=mezzo*1.42+3000.
            d=.5*(mezzo+corona)
            for gradi in range(-150,151):
                ang=math.radians(gradi*.1)
                lato=d*math.cos(ang)-mezzo
                margine=min(lato,corona-d)-225.
                verticale=d*.79/h
                piano=min(verticale,margine/math.hypot(.5*w,.5*b))
                self.assertGreater(piano/verticale,.42)
                r=math.hypot(w*.5,b*.5)*piano
                self.assertGreater(lato-r,224.)
                self.assertGreater(corona-d-r,224.)
                self.assertGreater(verticale*cima-410.,15000.)

    @unittest.skipUnless(os.getenv("GOLA_CONTENUTI"),"pacchetti di gioco")
    def test_misure_importate(self):
        for rel,atteso in (("Monumenti/SM_M01_A",(2610,2576,3932)),
                           ("Natura/SM_N01_albero_A",(721,507,787))):
            with (Path(os.environ["GOLA_CONTENUTI"])/(rel+".uasset")).open("rb") as f:
                dati=f.read(65536)
            trovato=re.search(rb"ApproxSize.{1,12}?(\d+)x(\d+)x(\d+)",dati,re.S)
            self.assertIsNotNone(trovato)
            self.assertEqual(tuple(map(int,trovato.groups())),atteso)


if __name__=="__main__":
    if "--casi" in sys.argv:
        for _,m,g,r in casi():
            print(len(g))
            print(*m,sep="\n")
            for x,y in g: print(x,y)
            print(len(r))
            for x,y in r: print(x,y)
    else:
        unittest.main()
