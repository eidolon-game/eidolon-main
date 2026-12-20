from itertools import product
import math
from pathlib import Path
import os
import re
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
src=ROOT/"Source/LaGola"
CPP=(src/"GolaFotoRefettorio.cpp").read_text(encoding="utf-8")
HEADER=(src/"GolaFotoRefettorio.h").read_text(encoding="utf-8")
MODEL=(src/"GolaRefettorio.cpp").read_text(encoding="utf-8")
BOXES={name: (tuple(map(float,lo.split(","))),tuple(map(float,hi.split(","))))
       for name,lo,hi in re.findall(r'\{TEXT\("(Refettorio\w+)"\), \{([^}]+)\}, \{([^}]+)\}\}',MODEL)}


def valori(chiave):
    return tuple(map(float,re.search(r"const double "+chiave+r"\[\] = \{([^}]+)\}",CPP)[1].split(",")))


def pose(camino):
    for a,d in product(valori("Parete" if camino else "Tavola"),valori("Distanze")):
        r=math.radians(a)
        yield (d*math.sin(r),-d*math.cos(r),170.)


def proiezione(camino,occhi,dimensioni=(960,540)):
    limite=BOXES["RefettorioCamino" if camino else "RefettorioMensa"]
    mira=(0,-27,161) if camino else (0,0,85)
    x,y,z=(a-b for a,b in zip(mira,occhi))
    yaw=math.atan2(y,x)
    pitch=math.atan2(z,math.hypot(x,y))
    l,h=dimensioni
    f=.5/math.tan(math.radians(72/2))
    pixel=[]
    for p in product(*zip(*limite)):
        i,j,k=(a-b for a,b in zip(p,occhi))
        orizz=i*math.cos(yaw)+j*math.sin(yaw)
        profondita=orizz*math.cos(pitch)+k*math.sin(pitch)
        assert profondita>0
        u=-i*math.sin(yaw)+j*math.cos(yaw)
        v=k*math.cos(pitch)-orizz*math.sin(pitch)
        pixel.append((.5+f*u/profondita,.5-l/h*f*v/profondita))
    return [(min(x),max(x),max(x)-min(x)) for x in zip(*pixel)]


class ProvaFotoMensa(unittest.TestCase):
    def test_isolamento(self):
        for testo in (CPP,HEADER):
            self.assertIn("#if !UE_BUILD_SHIPPING",testo)
        self.assertIn('!FParse::Param(Riga, TEXT("foto")) || !FParse::Param(Riga, TEXT("fotorefettorio"))',CPP)
        self.assertIn("Piano >= 1 && Piano <= 10",CPP)
        for t in ("GolaFotoRefettorioPiano() != Piano",'TEXT("accampamento")','TEXT("il refettorio dei monaci")'):
            self.assertIn(t,HEADER)
        for t in ("SaveGameToSlot","DeleteFile","bGodMode","FMath::Rand","SetActorHiddenInGame",
                  "P->SetActorLocation","Map[","ForceGarbageCollection","LoadObject<"):
            self.assertNotIn(t,CPP+HEADER)

    def test_margini(self):
        self.assertEqual(len(BOXES),2)
        self.assertIn("SetFieldOfView(72.f)",CPP)
        self.assertIn("FVector(0.,-27.,161.) : FVector(0.,0.,85.)",CPP)
        self.assertIn("FVector(0.,0.,170.)",CPP)
        self.assertIn("ProjectWorldLocationToScreen",CPP)
        prove=0
        for schermo in [(960,540),(1280,720),(1600,900),(1920,1080)]:
            for camino in (False,True):
                for occhio in pose(camino):
                    prove+=1
                    (x1,x2,sx),(y1,y2,sy)=proiezione(camino,occhio,schermo)
                    self.assertGreater(min(x1,1-x2,y1,1-y2),.07)
                    self.assertGreater(sx,.36)
                    self.assertGreater(sy,.28)
        self.assertEqual(prove,144)

    def test_guardie(self):
        for t in ("IsWalkableWorld","IsVoid(Cella)","IsNicchia(Cella)","Passo->IsWalkable",
                  "MakeCapsule(38.f,90.f)","SweepTestByChannel","GetNumRemainingAssets",
                  "GetNumWantingResources","Serie.Ultimo+1<GFrameCounter","Attesa<5.",
                  "Serie.Frame<30","Ora-Serie.Stabile<1.5","Attesa>=120.","GetViewTarget",
                  "IsScreenshotRequested()","IFileManager::Get().FileSize","refettorio_%s_%s",
                  "01_Mensa","02_Camino","FGuid::NewGuid","oggetto_tagliato","vista_coperta"):
            self.assertIn(t,CPP)
        self.assertLess(CPP.index("if (!Margini"),CPP.index("Scatta(*Serie.Nome)"))
        self.assertLess(CPP.index("FileSize"),CPP.index("if (bCamino) return Fine(true"))
        self.assertEqual(CPP.count("Scatta(*Serie.Nome)"),1)

    @unittest.skipUnless(os.getenv("GOLA_DATI"),"piante originali")
    def test_pianta_unica(self):
        trovate=[]
        for fonte in ["sezioni","mano","catalogo"]:
            file=Path(os.environ["GOLA_DATI"])/(fonte+"_cripte.txt")
            for riga in file.read_text(encoding="utf-8-sig").splitlines():
                if riga.lower().startswith("@sezione il refettorio dei monaci |"):
                    trovate.append(riga.split("|")[1].strip())
        self.assertEqual(trovate,["accampamento"])

    @unittest.skipUnless(os.getenv("GOLA_TEST_CAMPO"),"test di integrazione del campo")
    def test_piedi_fuori_dalle_panche(self):
        sys.path.insert(0,str(ROOT/"tests"))
        from test_refettorio import con_campo, tocca
        del sys.path[:1]
        prove=0
        for chiave,row,opt,out,camp in con_campo(os.environ["GOLA_TEST_CAMPO"]):
            prove+=1
            q,libere,_,tenda,fuoco,_,_=out
            for camino in (False,True):
                liberi=0
                for (x,y),b,yaw in q:
                    if (177 in b)!=camino: continue
                    a=math.radians(yaw)
                    for dx,dy,_ in pose(camino):
                        p=((x+math.cos(a)*dx-math.sin(a)*dy)/260,
                           (y+math.sin(a)*dx+math.cos(a)*dy)/260)
                        if (round(p[0]),round(p[1])) not in libere:continue
                        if any(tocca(m,p,38) for m in q):continue
                        if math.dist(p,row[4])*260<160:continue
                        if math.dist(p,tenda[0])*260<230:continue
                        if chiave[2]%5==0 and math.dist(p,fuoco)*260<240:continue
                        liberi+=1
                self.assertGreater(liberi,0,(chiave,camino))
        self.assertEqual(prove,64)


if __name__=="__main__":
    unittest.main()
