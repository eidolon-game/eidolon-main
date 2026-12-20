"""Verifica sala, materiali e passaggio con le disposizioni del campo."""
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
import refettorio_dei_monaci as arte
del sys.path[:2]

SRC=(ROOT/"Source/LaGola/GolaRefettorio.cpp").read_text(encoding="utf-8")
LIMITI={nome: [tuple(map(float,s.split(","))) for s in (lo,hi)]
        for nome,lo,hi in re.findall(r'\{TEXT\("(Refettorio\w+)"\), \{([^}]+)\}, \{([^}]+)\}\}',SRC)}


HELPER=(ROOT/"Source/LaGola/GolaRefettorio.inl").read_text(encoding="utf-8")
CAMPO=Path(os.environ.get("GOLA_TEST_CAMPO",ROOT/"tests"))
def ruota(x,y,r,limite=19):
    return ((x,y),(limite-y,x),(limite-x,limite-y),(y,limite-x))[r]


def tavole(r):
    return {ruota(x,y,r) for x in range(4,16) for y in (5,7,11,13)}


def orientamento(segni):
    return next((r for r in range(4) if segni==tavole(r)),-1)


def lotti(r,passo=260):
    for y in (4,6,11,13):
        for x in (5,13):
            corona={ruota(i,j,r) for i in range(x-1,x+3) for j in (y,y+1)}
            p=ruota(passo*x+130,passo*y+130,r,19*passo)
            yield (p,(243,75) if r%2==0 else (75,243), (r*90+(180 if x==5 else 0))%360),corona,set()
    for x in (9,8,10,7,11,6,12):
        parete={ruota(i,1,r) for i in range(x-1,x+3)}
        davanti={ruota(i,2,r) for i in range(x-1,x+3)}
        p=ruota(x*passo+130,426,r,19*passo)
        yield (p,(177,39) if r%2==0 else (39,177),(180+90*r)%360),davanti,parete


def tocca(lotto,t,r=38):
    (x,y),(a,b),_ = lotto
    return abs(t[0]*260-x)<=a+r and abs(t[1]*260-y)<=b+r


def allestisci(camp,fire,caso,r,livello,dati):
    if livello%5==0:
        ok,f=fire.valuta(*caso,n=livello,**dati)
        assert ok
        caso=(*caso[:5],f)
    m,su,giu,d,c,f=caso
    t=camp.calcolo(*caso,n=livello,**dati)
    nicchia=dati.get("nicchia")
    accesso=camp.somma(giu,dati.get("dir_n",(0,1)),-1) if nicchia else giu
    libere=set(m)-{c,nicchia,t[0] if t else None}
    if livello%5==0:
        libere.discard(f)
    padri=camp.visita(libere-({giu} if nicchia else set()),su)
    assert accesso in padri
    rotta=[accesso]
    while rotta[-1]!=su:
        rotta.append(padri[rotta[-1]])
    lati=[((a[0]+b[0])*.5,(a[1]+b[1])*.5) for a,b in zip(rotta,rotta[1:])]
    asse,passo,_=camp.posa(m,su)
    accessi=[su,giu,camp.somma(su,d,-1),camp.somma(giu,dati.get("dir_n",(0,1)),-1)]
    if nicchia: accessi.append(nicchia)
    segnali=[ruota(x,y,r) for x,y in [(4,3),(15,3),(4,15),(10,15),(15,15)]]
    uscita=[]
    for q,libere_q,muro in lotti(r):
        if not libere_q<=libere or muro&m: continue
        if any(tocca(q,a,310) for a in accessi) or tocca(q,c,170): continue
        if t and tocca(q,t[0],230): continue
        if livello%5==0 and tocca(q,f,240): continue
        if any(tocca(q,camp.somma(su,asse,(passo+1)*k/40),80) for k in range(41)):continue
        if any(tocca(q,a,50) for a in rotta+lati): continue
        if any(tocca(q,a,136) for a in segnali):continue
        uscita.append(q)
        if muro:break
    return uscita,libere,rotta,t,f,asse,passo


def con_campo(path):
    sys.path.insert(0,str(path))
    import test_campo20 as camp
    import test_fuoco20 as fire
    del sys.path[:1]
    for nome,r,spec,caso in camp.varianti():
        if nome!="il refettorio dei monaci": continue
        for livello in (1,5,9,10):
            for ha_nicchia in (False,True):
                row,opt=fire.dati_nicchia(caso) if ha_nicchia else (caso,{})
                out=allestisci(camp,fire,row,r,livello,opt)
                yield (r,spec,livello,ha_nicchia),row,opt,out,camp


def incontri(mappa):
    for i,riga in enumerate(mappa):
        if not riga.startswith("@sezione "):continue
        nome=riga[9:].split("|")[0].strip()
        m=mappa[i+1:i+21]
        if len(m)!=20 or any(len(row)!=20 for row in m):
            raise ValueError("Sezione troncata")
        for r in range(4):
            for spec in (False,True):
                segnali={ruota(19-x if spec else x,y,r) for y,s in enumerate(m)
                         for x,c in enumerate(s) if c=="="}
                yield nome,r,orientamento(segnali)


def raggiunte(libere,su,lotti):
    # Verifica indipendente degli archi tra caselle. La capsula di raggio 38
    # deve poter percorrere l'intero segmento, non solo i suoi estremi.
    viste={su}
    fila=[su]
    for x,y in fila:
        for i,j in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
            if (i,j) not in libere or (i,j) in viste:continue
            x0,x1=min(x,i)*260,max(x,i)*260
            y0,y1=min(y,j)*260,max(y,j)*260
            if any(x0<=u+a+38 and x1>=u-a-38 and y0<=v+b+38 and y1>=v-b-38
                   for (u,v),(a,b),_ in lotti):continue
            fila.append((i,j))
            viste.add((i,j))
    return viste


class Refettorio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tex=grain()
        cls.forme={m.name:m for m in (crea() for crea in arte.FABBRICA)}
        cls.pezzi={n:m.export(tex) for n,m in cls.forme.items()}

    def test_struttura_e_limiti(self):
        self.assertEqual(LIMITI.keys(),self.pezzi.keys())
        self.assertEqual(len(LIMITI),2)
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
        self.assertLess(totale,13000)


    def test_ingombri_e_rotazioni(self):
        for v in ("GolaSezioniPunti(TEXT('='))","GM->ZoneRects[0]","IsVoid(Q)","Percorribile",
                  "GM->StairsDown-GM->NicchiaDir","GM->StairsUp-GM->IngressoDir","Rotta(GM",
                  "GM->Interactables","Corpo->CanCharacterStepUpOn = ECB_No","GM->FloorActors.Add(A)",
                  "OverlapBlockingTestByChannel","GolaCaminoSpento","GolaMensa","SetCanEverAffectNavigation(true)"):
            self.assertIn(v,SRC)
        for v in ("IsHiddenInGame(true)","SpawnActor<APointLight>","FMath::Rand","AddToRoot",
                  "GM->Map[","GM->Interactables.Add","CubeMesh","SphereMesh"):
            self.assertNotIn(v,SRC)
        for v in ("Totale != 48","{5,7,11,13}","{4,6,11,13}","{5,13}","130+36"):
            self.assertIn(v,HELPER)
        for r in range(4):
            q=list(lotti(r))
            self.assertEqual(len(q),15)
            for (p,(rx,ry),yaw),vicine,muro in q:
                for x,y in vicine:
                    self.assertFalse(tocca((p,(rx,ry),yaw),(x,y),54))
                if muro:
                    # La facciata guarda dentro la sala.
                    t=math.radians(yaw)
                    u,v=p[0]+300*math.sin(t),p[1]-300*math.cos(t)
                    self.assertLess(math.dist((u,v),(2470,2470)),math.dist(p,(2470,2470)))
                else:
                    # Metà dei corridoi centrali dopo la rotazione della sala.
                    orlo_x=abs(p[0]-2470)-rx
                    orlo_y=abs(p[1]-2470)-ry
                    lungo,tra_file=(orlo_y,orlo_x) if r%2 else (orlo_x,orlo_y)
                    self.assertEqual(lungo,4*260-243)
                    self.assertIn(tra_file,{2*260-75,3*260-75,4*260-75,5*260-75})

    def test_identita(self):
        for r in range(4):
            s=tavole(r)
            self.assertEqual(orientamento(s),r)
            for p in s:
                self.assertEqual(orientamento(s-{p}),-1)
                self.assertEqual(orientamento((s-{p})|{(0,0)}),-1)
        self.assertEqual(orientamento({(x,y) for x in range(12) for y in range(4)}),-1)

    @unittest.skipUnless(os.getenv("GOLA_DATI"),"schede delle Cripte")
    def test_cripte(self):
        prove=0
        identificate=0
        for nome in ("sezioni","mano","catalogo"):
            dati=(Path(os.environ["GOLA_DATI"])/(nome+"_cripte.txt")).read_text(encoding="utf-8-sig")
            for stanza,r,trovato in incontri(dati.splitlines()):
                prove+=1
                if stanza=="il refettorio dei monaci":
                    identificate+=1
                    self.assertEqual(r,trovato)
                else:
                    self.assertEqual(trovato,-1,stanza)
        self.assertGreaterEqual(prove,912)
        self.assertEqual(identificate,8)

    @unittest.skipUnless((CAMPO/"test_fuoco20.py").is_file() and (CAMPO/"test_campo20.py").is_file(),
                         "raccordo del campo in integrazione")
    def test_campo_reale(self):
        numero=0
        for chiave,row,opt,out,camp in con_campo(CAMPO):
            numero+=1
            q,m,rotta,tenda,fuoco,asse,passo=out
            su,cassa=row[1],row[4]
            self.assertIsNotNone(tenda)
            self.assertEqual(sum(177 in b for _,b,_ in q),1)
            self.assertTrue(7<=len(q)-1<=8,chiave)
            self.assertEqual(raggiunte(m,su,q),set(camp.visita(m,su)),chiave)
            for arredo in q:
                for j in range(401):
                    punta=camp.somma(su,asse,(passo+1)*j/400)
                    self.assertFalse(tocca(arredo,punta,38))
                for a,b in zip(rotta,rotta[1:]):
                    for j in range(11):
                        p=camp.somma(a,camp.somma(b,a,-1),j/10)
                        self.assertFalse(tocca(arredo,p,38))
                self.assertFalse(tocca(arredo,cassa,170))
                self.assertFalse(tocca(arredo,tenda[0],230))
                if chiave[2]%5==0:
                    self.assertFalse(tocca(arredo,fuoco,240))
                if opt:
                    self.assertFalse(tocca(arredo,opt["nicchia"],310))
                    self.assertFalse(tocca(arredo,camp.somma(row[2],opt["dir_n"],-1),310))
        self.assertEqual(numero,64)

    @unittest.skipUnless(os.getenv("GOLA_REFETTORIO"),"modelli originali")
    def test_consegna(self):
        folder=Path(os.environ["GOLA_REFETTORIO"])/"OggettiDungeon"/"Cenere"
        for nome,dati in self.pezzi.items():
            self.assertEqual((folder/(nome+".glb")).read_bytes(),dati)


if __name__=="__main__":
    unittest.main()
