"""Sala della Custodia. Poligoni, perni, spazio per il giocatore, messa in scena."""
from collections import deque
from hashlib import sha256
import math
import os
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "Tools" / "Blender"
sys.path.insert(0,str(ROOT / "tests"))
sys.path.insert(0,str(TOOLS))
import custodia_cenere as bottega
from test_varn_cenere import parse, array
from varn_pietra import grain, length, cross, sub
del sys.path[:2]

ARREDO = (ROOT / "Source/LaGola/GolaCustodiaArredo.cpp").read_text(encoding="utf-8")
POSTI = {}
for modello,tipo,testo,numeri in re.findall(
        r'\{TEXT\("(Custodia\w+)"\), TEXT\("(cust_\w+)"\), TEXT\("([^"]+)"\), ([-\d, ]+)\}', ARREDO):
    POSTI[tipo] = modello,testo,tuple(int(i) for i in numeri.split(","))
QUOTE = {nome: [tuple(map(float,s.split(","))) for s in (lo,hi)]
         for nome,lo,hi in re.findall(r'\{TEXT\("(Custodia\w+)"\), \{([^}]+)\}, \{([^}]+)\}\}',ARREDO)}

# Ciascuna prova parte dall'ingresso e conserva l'uscita a sud.
PUNTI = {"cust_fila":(-420,-80),"cust_registro":(280,-480),"cust_fornace":(0,440),
         "cust_macine":(580,440),"cust_sacchi":(640,-80),"cust_ceri":(-560,420)}


def nel_mondo(x,y,gradi,a,b):
    ang=math.radians(gradi)
    return (x+math.cos(ang)*a-math.sin(ang)*b,y+math.sin(ang)*a+math.cos(ang)*b)


def ostacoli(furto):
    for tipo,(_,_,(x,y,yaw,sx,sy,_,scarto)) in POSTI.items():
        if tipo=="cust_sacchi" and furto:
            continue
        def pezzo(y0,largo,lungo):
            px,py=nel_mondo(x,y,yaw,0,y0)
            a=math.radians(yaw)
            return px,py,math.cos(a),math.sin(a),largo*.5,lungo*.5
        yield pezzo(scarto,sx,sy)
        if tipo=="cust_macine":
            yield pezzo(-141,49,61)


def libero(p,blocchi,raggio):
    # Le fasce perimetrali occupano gli ultimi 42 cm. La prova tiene altri
    # 12 cm di margine intorno alla capsula e 10 a ogni lato delle stazioni.
    if abs(p[0])>1257-raggio-12 or abs(p[1])>857-raggio-12:
        return False
    for px,py,c,s,w,d in blocchi:
        dx,dy=p[0]-px,p[1]-py
        x=max(abs(c*dx+s*dy)-w,0.)
        y=max(abs(-s*dx+c*dy)-d,0.)
        if x*x+y*y<(raggio+12)**2:
            return False
    return True


def raggiungibili(furto,raggio):
    blocchi=list(ostacoli(furto))
    inizio=(0,-640)
    frontiera=deque([inizio])
    passati={inizio}
    visitati=set()
    while frontiera:
        x,y=frontiera.popleft()
        if not libero((x,y),blocchi,raggio):
            continue
        visitati.add((x,y))
        for dx,dy in ((20,0),(0,20),(-20,0),(0,-20)):
            altro=x+dx,y+dy
            if altro not in passati:
                passati.add(altro)
                frontiera.append(altro)
    return visitati


class CustodiaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tex = grain()
        cls.pezzi = {}
        for fabbrica in bottega.FABBRICA:
            m = fabbrica()
            cls.pezzi[m.name] = m.export(tex)

    def test_sei_stazioni_con_un_solo_tipo(self):
        self.assertEqual(len(POSTI),6)
        self.assertEqual(POSTI.keys(),PUNTI.keys())
        self.assertEqual(len(QUOTE),10)
        self.assertEqual(QUOTE.keys(),self.pezzi.keys())
        for modello,invito,dati in POSTI.values():
            self.assertEqual(len(dati),7)
            self.assertLessEqual(len(invito),34)
            self.assertIn(modello,self.pezzi)
        self.assertIn("GM->Interactables.Add({A, P.Tipo, P.Invito})",ARREDO)
        self.assertIn("GM->InteriorActors.Add(A)",ARREDO)
        self.assertNotIn("FloorActors.Add",ARREDO)

    def test_glb_completi_e_quote_del_codice(self):
        tot=0
        for nome,dati in self.pezzi.items():
            doc,buf=parse(dati)
            self.assertEqual(doc["nodes"],[{"name":nome,"mesh":0}])
            self.assertEqual(len(doc["images"]),2)
            self.assertTrue(all(i["mimeType"]=="image/png" and "uri" not in i for i in doc["images"]))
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
                tot+=len(ii)//3
                punti.extend((100*x,100*y,100*z) for x,z,y in vs)
            for op,limite in zip((min,max),QUOTE[nome]):
                for asse,valore in zip(zip(*punti),limite):
                    self.assertAlmostEqual(op(asse),valore,delta=.11,msg=nome)
        self.assertLess(tot,55000)

    def test_consegna_quando_indicata(self):
        cartella=os.environ.get("GOLA_CUSTODIA")
        if not cartella:
            self.skipTest("Confronto facoltativo con i dieci file locali")
        for nome,buf in self.pezzi.items():
            file=Path(cartella)/(nome+".glb")
            self.assertEqual(sha256(file.read_bytes()).digest(),sha256(buf).digest(),nome)

    def test_scala_e_soglia(self):
        for nome,_,(x,y,yaw,*_) in POSTI.values():
            lo,hi=QUOTE[nome]
            self.assertLessEqual(abs(lo[2]),4.)
            self.assertLessEqual(hi[2],550.)
            for a in (lo[0],hi[0]):
                for b in (lo[1],hi[1]):
                    xx,yy=nel_mondo(x,y,yaw,a,b)
                    self.assertLess(abs(xx),1300.)
                    self.assertLess(abs(yy),900.)
        self.assertGreaterEqual(5.465-1.953,3.5)
        for condizione in (False,True):
            blocchi=list(ostacoli(condizione))
            for x in range(-150,151,10):
                for y in range(-745,451,10):
                    self.assertTrue(libero((x,y),blocchi,58),(x,y))

    def test_cammino_con_e_senza_sacchi(self):
        for furto in (False,True):
            for raggio in (38,45,58):
                vie=raggiungibili(furto,raggio)
                self.assertIn((0,-720),vie)
                self.assertTrue(set(PUNTI.values()).issubset(vie),set(PUNTI.values())-vie)
                self.assertEqual((800,60) in vie,furto)
                self.assertNotIn((0,660),vie)
                self.assertNotIn((-600,-80),vie)

    def test_raggio_di_selezione_senza_conflitti(self):
        for tipo,(x,y) in PUNTI.items():
            bersaglio=POSTI[tipo][2][:2]
            self.assertLess(math.dist((x,y),bersaglio),300.)
            # Nessun altro punto resta selezionato con l'isteresi di FocusInteractable.
            altri=[dati[:2] for k,(_,_,dati) in POSTI.items() if k!=tipo]+[(0,-845)]
            self.assertTrue(all(math.dist((x,y),p)>300 for p in altri),tipo)
            for dx in (-9,0,9):
                for dy in (-9,0,9):
                    self.assertLess(math.dist((x+dx,y+dy),bersaglio),340.)

    def test_numero_singolo_per_ogni_grigio(self):
        chiamate=[]
        vero=bottega.numero
        def conta(m,n,p):
            chiamate.append(n)
            vero(m,n,p)
        bottega.numero=conta
        try:
            bottega.fila()
        finally:
            bottega.numero=vero
        self.assertEqual(chiamate,list(range(226,232)))

    def test_dita_dietro_la_grata(self):
        # Le sbarre sono centrate a Y=-53.6 cm, sezione 6.4 cm.
        # Per tutta l'escursione, nessun dito attraversa il metallo.
        self.assertIn("FVector(50.9,-35.8,144.5)",ARREDO)
        m=bottega.dita()
        for i in range(-17,18):
            r=math.radians(i)
            for pos,_,_,_ in m.parts.values():
                for x,y,z in pos:
                    self.assertGreater(-35.8+100*(y*math.cos(r)-z*math.sin(r)),-50.4)
                    self.assertLess(abs(x),.09)

    def test_reazione_alle_scelte_e_all_uscita(self):
        self.assertIn('GM->Flags.Contains(TEXT("cust_spenta"))',ARREDO)
        self.assertIn('GM->Flags.Contains(TEXT("cust_furto"))',ARREDO)
        self.assertIn("SetActorHiddenInGame(bFurto)",ARREDO)
        self.assertIn("SetActorEnableCollision(!bFurto)",ARREDO)
        self.assertIn("C->SetVisibility(!bSpenta)",ARREDO)
        self.assertIn("GM->FocusActor.Reset()",ARREDO)
        self.assertIn("CreateWeakLambda(A,",ARREDO)
        self.assertIn("Gia->ActorHasTag(TagArredo)",ARREDO)
        self.assertNotIn("Interactables.Remove",ARREDO)
        self.assertNotIn("Flags.Add",ARREDO)
        self.assertNotIn("SaveGame(",ARREDO)
        self.assertIn("Modelli += Architettura(", ARREDO)


if __name__=="__main__":
    unittest.main()
