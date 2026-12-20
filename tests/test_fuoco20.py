"""Eseguire con python -B tests/test_fuoco20.py. Nessun motore."""
import math
from pathlib import Path
import sys
import unittest
from collections import deque
from itertools import product

QUI = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(QUI))
import test_campo20 as t

CPP = (QUI.parent/'Source/LaGola/GolaFuocoCampo20.h').read_text(encoding="utf-8")
def cammino(m,su,giu,nicchia,escludi):
    dist = {su:0}
    coda = deque([su])
    while coda:
        da = coda.popleft()
        if nicchia is not None and da==giu:
            continue
        for d in t.DIR:
            a = t.somma(da,d)
            if a in m and a not in dist and a!=escludi:
                dist[a]=dist[da]+1
                coda.append(a)
    return dist

def valuta(m,su,giu,d,c,f,n=5,*,zona=None,vuoto=(),corda=None,nicchia=None,dir_n=(0,1),quota=t.piano):
    libere=m-set(vuoto)-{c,nicchia}
    accesso=giu if nicchia is None else t.somma(giu,dir_n,-1)
    if n%5 or not 1<=n<=100 or not {su,giu,accesso}<=libere or su==giu:
        return False,f
    z=lambda q: quota(*(v*t.TILE for v in q))
    if nicchia is not None and (dir_n not in t.DIR or nicchia!=t.somma(giu,dir_n) or
                                abs(z(accesso)+92-z(giu)-30)>300):
        return False,f
    asse,passo,_=t.posa(m,su)
    def sicura(q):
        if q not in libere or q in (corda,t.somma(su,d,-1)) or t.anello(q)&{su,c,giu,accesso,nicchia}:
            return False
        dx,dy=t.somma(q,su,-1)
        lungo=min(passo+1,max(0,dx*asse[0]+dy*asse[1]))
        scarto=t.somma((dx,dy),asse,-lungo)
        return max(map(abs,scarto))*t.TILE>=210
    def servito(q,dist):
        uso=False
        for delta in t.DIR:
            p=t.somma(q,delta)
            if p not in libere:
                continue
            if p not in dist:
                return False
            if (q==f or (dist[p]<=6 and dist[p]<dist[q])) and abs(z(p)+92-z(q))<=290:
                uso=True
        return uso
    if sicura(f):
        senza=cammino(libere,su,giu,nicchia,f)
        if accesso in senza and servito(f,senza):
            return True,f
    tutte=cammino(libere,su,giu,nicchia,None)
    if accesso not in tutte:
        return False,f
    costo=math.inf
    scelta=f
    for y,x in product(range(-4,5),repeat=2):
        if x*x+y*y>16:
            continue
        q=t.somma(su,(x,y))
        if q==f or not sicura(q) or (zona is not None and q not in zona) or q not in tutte or not servito(q,tutte):
            continue
        v=(q[0]-f[0])**2+(q[1]-f[1])**2
        if v<costo and t.anello(q)<=libere:
            scelta,costo=q,v
    return scelta!=f,scelta

def dati_nicchia(caso):
    m,su,_,d,c,f=caso
    _,p,delta=max((math.dist(su,p),p,delta) for p in m for delta in t.DIR
                  if any(a<0 or a>=20 for a in t.somma(p,delta)))
    griglia=m|{t.somma(p,delta,k) for k in range(1,5)}
    return (griglia,su,t.somma(p,delta,4),d,c,f),dict(zona=m,nicchia=t.somma(p,delta,5),dir_n=delta)

def prova_congiunta(caso,n,opzioni):
    ok,nuovo=valuta(*caso,n=n,**opzioni)
    assert ok
    m,su,giu,d,c,f=caso
    aggiornato=(*caso[:5],nuovo)
    assert valuta(*aggiornato,n=n,**opzioni)==(True,nuovo)
    # Campiona separatamente tutto il segmento, compreso un passo dopo la posa.
    asse,passo,_=t.posa(m,su)
    for k in range(401):
        a,b=t.somma(t.somma(su,asse,(passo+1)*k/400),nuovo,-1)
        assert math.hypot(max(0,abs(a*260)-155),max(0,abs(b*260)-155))>=38
    assert nuovo not in t.anello(c) and nuovo not in t.anello(su) and nuovo not in t.anello(giu)
    if nuovo!=f:
        assert math.dist(nuovo,su)<=4
    tenda=t.calcolo(*aggiornato,n=n,**opzioni)
    assert tenda is not None
    t.verifica(aggiornato,tenda,n)
    # Anche con tenda chiusa e fuoco considerato solido si arriva alla nicchia.
    accesso=t.somma(giu,opzioni["dir_n"],-1)
    base=m-{c,giu}
    camminabili=base-{nuovo,tenda[0]}
    raggiunte=set(t.visita(camminabili,su))
    assert raggiunte==set(t.visita(base,su))-{nuovo,tenda[0]}
    assert accesso in raggiunte
    assert any(t.somma(nuovo,v) in raggiunte for v in t.DIR)
    assert any(t.somma(c,v) in raggiunte for v in t.DIR)
    return nuovo,tenda

class Fuoco(unittest.TestCase):
    def setUp(self):
        self.m=set(product(range(-8,9),repeat=2))
        self.base=(self.m,(0,0),(8,0),(-1,0),(-3,-3))

    def test_isolamento_e_salvataggio(self):
        for s in ("const AGolaGameMode& GM, const FIntPoint& Cassa, FIntPoint& Fuoco",
                  "GM.CurrentFloor % 5", "GM.IsWalkableWorld(Origine + Asse * GM.Tile * K)",
                  "Tratto - 0.5f", "Avanzo + GM.Tile", ">= 210.", "Vicina(T, Cassa)", "Vicina(T, Accesso)",
                  "Visita(true)", "Visita(false)", "GM.ZoneMap[Indice(T)] != 1", "Passi <= 6",
                  "X * X + Y * Y > 16", "if (Scelta == Fuoco) return false;"):
            self.assertIn(s,CPP)
        self.assertNotRegex(CPP,r"SpawnActor|SetActor|Destroy\(|SaveGame\(|FRand|Prop\(")
        self.assertEqual(CPP.count("Fuoco = "),1)
        self.assertTrue(CPP.rstrip().endswith("Fuoco = Scelta;\n    return true;\n}"))
        for s in ('if (K == "fire") { P->RestAtFire(); SaveGame(TEXT("fuoco"));',
                  'Interactables.Add({Fire, TEXT("fire")','TileToWorld(CasellaFuoco, 150)',
                  'TileToWorld(CasellaFuoco, 0)', 'TileToWorld(CasellaFuoco, 10)',
                  'if (F == 5 || F == 10) CasellaFuoco = Vicino(CasellaFuoco);'):
            self.assertIn(s,t.GM)

    def test_refettorio_ruotato_piani_5_e_10(self):
        conteggio=0
        for nome,r,s,caso in t.varianti():
            if "refettorio" not in nome or r!=1:
                continue
            for n in (5,10):
                with self.subTest(piano=n,specchio=s):
                    m,su,_,_,_,f=caso
                    self.assertEqual(t.posa(m,su)[2],f)
                    self.assertEqual(f,(5,10))
                    nuovo,tenda=prova_congiunta(*self.argomenti(caso,n))
                    self.assertEqual(nuovo,(5,9))
                    self.assertEqual(tenda[0],(5,7))
                    self.assertEqual(tenda[1],180)
                    self.assertEqual(math.dist(f,nuovo)*260,260)
                    self.assertEqual(math.dist(tenda[0],nuovo)*260,520)
                    conteggio+=1
        self.assertEqual(conteggio,4)

    @staticmethod
    def argomenti(caso,n):
        c,op=dati_nicchia(caso)
        return c,n,op

    def test_altre_rotazioni_e_tenda(self):
        invariati=0
        for nome,r,s,caso in t.varianti():
            for n in (5,10):
                with self.subTest(nome=nome,r=r,s=s,n=n):
                    nuovo,_=prova_congiunta(*self.argomenti(caso,n))
                    if "refettorio" not in nome or r!=1:
                        self.assertEqual(nuovo,caso[-1])
                        invariati+=1
        self.assertEqual(invariati,28)
        print("32 casi con nicchia e tenda chiusa, 28 invariati e 4 correzioni")

    def test_fallimento_non_scrive(self):
        for op in [dict(zona=set()),dict(vuoto={(4,y) for y in range(-8,9)}),
                   dict(nicchia=(9,0),dir_n=(1,0),vuoto={(7,0)}),dict(n=1),dict(n=0)]:
            self.assertEqual(valuta(*self.base,(2,0),**op),(False,(2,0)))
        budello={(x,0) for x in range(9)}
        self.assertEqual(valuta(budello,*self.base[1:],(2,0)),(False,(2,0)))

    def test_posizione_sicura_non_riposizionata(self):
        for n in range(5,101,5):
            self.assertEqual(valuta(*self.base,(0,2),n=n),(True,(0,2)))
        self.assertEqual(valuta(*self.base,(0,2),zona=set()),(True,(0,2)))
        self.assertEqual(valuta(*self.base,(5,4)),(True,(5,4)))

    def test_rischi_e_ripiego(self):
        for f,op in [((0,0),{}),((1,0),{}),((2,0),{}),((3,0),{}),((-3,-3),{}),
                     ((0,3),dict(corda=(0,3))),((8,0),{}),((7,0),dict(nicchia=(9,0),dir_n=(1,0))),
                     ((2,2),dict(vuoto={(2,2)})),((0,2),dict(quota=lambda x,y:450 if (x,y)==(0,520) else 0))]:
            ok,q=valuta(*self.base,f,**op)
            self.assertTrue(ok)
            self.assertNotEqual(q,f)
            self.assertLessEqual(math.dist(q,(0,0)),4)

    def test_diagonale_e_passo_successivo(self):
        m=self.m-{(4,0)}
        self.assertAlmostEqual(t.posa(m,(0,0))[2][0],math.sqrt(2))
        for f in [(1,1),(2,2),(2,1)]:
            ok,q=valuta(m,*self.base[1:],f)
            self.assertTrue(ok)
            self.assertNotEqual(q,f)

    def test_strettoia_bloccata(self):
        m=set(product(range(-4,4),range(-4,5)))|{(x,0) for x in range(4,9)}
        ok,q=valuta(m,*self.base[1:],(4,0))
        self.assertTrue(ok)
        self.assertNotEqual(q,(4,0))
        self.assertIn((8,0),t.visita(m-{q,(-3,-3)},(0,0)))

if __name__=="__main__":
    unittest.main(verbosity=2)
