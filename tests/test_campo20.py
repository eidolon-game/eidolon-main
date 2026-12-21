"""Modello geometrico senza motore. Eseguire dalla radice del progetto con python -B."""
import math
import subprocess
import unittest
from collections import deque
from pathlib import Path
from itertools import product
from random import Random

ROOT = Path(__file__).resolve().parents[1]
DIR = ((1,0),(-1,0),(0,1),(0,-1))
VICINI = tuple(product(range(-1,2), repeat=2))
TILE = 260
def leggi(nome):
    if (ROOT / nome).is_file():
        return (ROOT / nome).read_text(encoding="utf-8-sig")
    # Dati delle sezioni già versionati, esclusi in alcuni checkout parziali.
    return subprocess.check_output(["git","show","HEAD:"+nome], cwd=ROOT).decode("utf-8-sig")

GM = leggi("Source/LaGola/GolaGameMode.cpp")
SEZ = leggi("Source/LaGola/GolaSezioni.cpp")
DATI = leggi("Content_Raw/Dati/sezioni_cripte.txt").splitlines()
HEADER = (ROOT/"Source/LaGola/GolaTendaCampo20.h").read_text(encoding="utf-8")

def somma(p,q,s=1):
    return (p[0]+s*q[0],p[1]+s*q[1])

def anello(p):
    return {somma(p,d) for d in VICINI}

def visita(mappa,su):
    if su not in mappa:
        return {}
    pred = {su: su}
    coda = deque([su])
    while coda:
        p = coda.popleft()
        for d in DIR:
            q = somma(p,d)
            if q in mappa and q not in pred:
                pred[q] = p
                coda.append(q)
    return pred

def posa(mappa,su):
    best = -1
    for d in range(8):
        v = (math.cos(d*math.pi/4), math.sin(d*math.pi/4))
        passi = 0
        for k in range(1,9):
            if tuple(math.floor(a+.5) for a in somma(su,v,k)) not in mappa:
                break
            passi += 1
        if passi>best:
            best, verso = passi,v
    spostamento = min(2.,best-.5) if best>=2 else 0.
    return verso,spostamento,somma(su,verso,spostamento)

def piano(x,y):
    return 0.

def calcolo(mappa,su,giu,direzione,cassa,fuoco,n=5,*,vuoto=(),nicchia=None,dir_n=(0,1),
            corda=None,zona=None,quota=piano,soffitto=lambda x,y:465, tile=260):
    if tile<260 or su==giu or not 1<=n<=100:
        return None
    libere = mappa-set(vuoto)-{nicchia,cassa}
    if n%5==0:
        libere.discard(fuoco)
    accesso = giu
    if nicchia is not None:
        accesso = somma(giu,dir_n,-1)
        if nicchia!=somma(giu,dir_n) or dir_n not in DIR or tile>340:
            return None
        if abs(quota(*(v*tile for v in accesso))+92-quota(*(v*tile for v in giu))-30)>300:
            return None
    padri = visita(libere-({giu} if nicchia is not None else set()),su)
    if giu not in libere or accesso not in padri:
        return None
    rotta = {giu,accesso}
    p = accesso
    while p!=su:
        p = padri[p]
        rotta.add(p)
    asse, passo, arrivo = posa(mappa,su)
    riserva = {su,somma(su,direzione,-1),giu,somma(giu,dir_n,-1),corda}
    costo, risultato = math.inf, None
    for y,x in product(range(-6,7),repeat=2):
        d2 = x*x+y*y
        if not 9<=d2<=36 or abs(d2-13)>=costo:
            continue
        t = somma(su,(x,y))
        if t not in padri or t in rotta or (zona is not None and t not in zona):
            continue
        if not anello(t)<=libere-riserva:
            continue
        lungo = min(passo+1,max(0,x*asse[0]+y*asse[1]))
        if math.dist(t,somma(su,asse,lungo))*tile<270:
            continue
        dx,dy = somma(arrivo,t,-1)
        if abs(dx)>abs(dy):
            yaw,rx,ry = (90 if dx>0 else -90),110,150
        else:
            yaw,rx,ry = (180 if dy>0 else 0),150,110
        cx,cy = (a*tile for a in t)
        z = quota(cx,cy)
        campioni = [(cx+i*rx/2,cy+j*ry/2) for i,j in product(range(-2,3),repeat=2)]
        quote = [quota(*v) for v in campioni]
        if max(quote)-min(quote)>6 or any(soffitto(*v)<240 for v in campioni):
            continue
        costo, risultato = abs(d2-13),(t,yaw,z+110,rx,ry,rotta)
    return risultato

def vicino(mappa,su,d,q):
    for r in range(5):
        for y,x in product(range(-r,r+1),repeat=2):
            t = somma(q,(x,y))
            if t in mappa and t not in {su,somma(su,d,-1)}:
                return t
    return q

def varianti():
    for i,r in enumerate(DATI):
        if not r.startswith("@sezione") or "| accampamento |" not in r:
            continue
        righe = DATI[i+1:i+21]
        assert len(righe)==20 and all(len(l)==20 for l in righe)
        for rot,spec in product(range(4),range(2)):
            mappa = set()
            for x,y in product(range(20), repeat=2):
                sx,sy = [(x,y),(y,19-x),(19-x,19-y),(19-y,x)][rot]
                if spec:
                    sx=19-sx
                if righe[sy][sx] not in "#oVlNOZuXQIW ":
                    mappa.add((x,y))
            candidati = []
            for x,y in mappa:
                for j,d in enumerate(DIR):
                    p = (-d[1],d[0])
                    if somma((x,y),d) not in mappa and somma((x,y),d,-1) in mappa and any(
                            somma((x,y),p,s) in mappa for s in (-1,1)):
                        candidati.append(((x-10)**2+(y-10)**2,y,x,j))
            _,y,x,j = min(candidati)
            su,d = (x,y),DIR[j]
            giu = max(mappa,key=lambda t:(math.dist(t,su),t))
            cassa = vicino(mappa,su,d,somma(su,(-2,-2)))
            fuoco = vicino(mappa,su,d,somma(su,(2,0)))
            yield r.split("|")[0][9:].strip(),rot,spec,(mappa,su,giu,d,cassa,fuoco)

def verifica(caso,ris,n=5):
    m,su,giu,d,c,f = caso
    t,yaw,z,rx,ry,rotta = ris
    libere = m-{c}
    if n%5==0:
        libere.discard(f)
    # Verifica indipendente: conserva tutti i centri raggiungibili tranne il posto della tenda.
    assert set(visita(libere,su))-{t} == set(visita(libere-{t},su))
    assert t not in rotta and giu in rotta and su in rotta
    assert anello(t)<=libere
    # Verifica continua dei segmenti della griglia, con capsula di raggio 38 cm.
    for q in anello(t)-{t}:
        assert max(abs((q[0]-t[0])*TILE)-rx,abs((q[1]-t[1])*TILE)-ry)>=110
    for q,hx,hy in [(su,120,120),(c,50,50)]+([(f,105,105)] if n%5==0 else []):
        assert abs((q[0]-t[0])*TILE)>=hx+rx+76 or abs((q[1]-t[1])*TILE)>=hy+ry+76
    asse,passo,arrivo = posa(m,su)
    for k in range(101):
        a,b = somma(somma(su,asse,(passo+1)*k/100),t,-1)
        assert math.hypot(max(0,abs(a*TILE)-rx),max(0,abs(b*TILE)-ry))>=76
    fronte = (math.sin(math.radians(yaw)),-math.cos(math.radians(yaw)))
    a,b = somma(arrivo,t,-1)
    assert a*fronte[0]+b*fronte[1]>=max(abs(a),abs(b))-1e-6
    assert rx*ry*4==300*220 and z==110

class Campo(unittest.TestCase):
    def setUp(self):
        self.m = set(product(range(-9,10),repeat=2))
        self.args = (self.m,(0,0),(9,0),(-1,0),(-2,-2),(2,2))

    def test_base_e_funzione_isolata(self):
        for stringa in ["FVector(3.f, 2.2f, 2.2f)", "Vicino(StairsUp + FIntPoint(-2, -2))",
                        "d < 8", "k <= 8", "BestRun - 0.5f", "if (F % 5 == 0)"]:
            self.assertIn(stringa,GM)
        self.assertIn("ZoneMap[Ix(gx, gy)] = (uint8)(z + 1)",SEZ)
        self.assertIn("InitCapsuleSize(38.f, 92.f)",leggi("Source/LaGola/GolaCharacter.cpp"))
        for s in ["D < 8", "K <= 8", "Tratto - 0.5f", "Piano % 5", "GM.IsVoid(T)", "GM.IsNicchia(T)",
                  "Padre[I] = -2", "Q == Giu - GM.NicchiaDir", "Q == GM.CordaSu", "Q == Su - GM.IngressoDir",
                  "GM.ZoneMap[Indice(T)] != 1", "270. * 270.", "D2 < 9 || D2 > 36", "FMath::Abs(D2 - 13)",
                  "110. : 150.", "150. : 110.", "MaxZ - MinZ > 6.", "240.f", "110.", "Migliore != MAX_int32",
                  "Mira.X > 0. ? 90. : -90.", "Mira.Y > 0. ? 180. : 0.", "J = -2", "I = -2",
                  "Padre[Indice(Accesso)]", "DeltaUso.Size2D() > 340.", "FMath::Abs(DeltaUso.Z) > 300.",
                  "if (bNicchia && Da == Giu) continue;"]:
            self.assertIn(s,HEADER)
        self.assertNotRegex(HEADER,r"SpawnActor|LoadObject|FRand|SetActor|Prop\(")

    def test_sezioni_cripte(self):
        casi = list(varianti())
        self.assertEqual(len(casi),16)
        for nome,rot,spec,caso in casi:
            for n in (1,5,10):
                with self.subTest(stanza=nome,rot=rot,spec=spec,piano=n):
                    r = calcolo(*caso,n=n)
                    self.assertIsNotNone(r)
                    self.assertEqual(r,calcolo(*caso,n=n))
                    verifica(caso,r,n)

    def test_refettorio_ingresso_e_fuoco(self):
        # Sezione 20x20 ruotata di un quarto di giro con origine (70,21).
        for nome,rot,spec,caso in varianti():
            if "refettorio" not in nome or rot!=1:
                continue
            m,su,giu,d,c,f = caso
            def mondo(q):
                return ((70+q[0]-78)*260,(21+q[1]-78)*260)
            self.assertEqual(mondo(su),(-1300,-12220))
            vecchia = vicino(m,su,d,somma(su,(-3,2)))
            self.assertEqual(mondo(vecchia),(-1300,-12480))
            self.assertIn(su,anello(vecchia))
            self.assertEqual(posa(m,su)[2],f)
            self.assertEqual(mondo(f),(-780,-12220))
            for n in (1,5,10):
                r = calcolo(*caso,n=n)
                self.assertEqual((mondo(r[0]),r[1]),((-780,-13000),180))
                self.assertNotIn(su,anello(r[0]))
                self.assertNotIn(f,anello(r[0]))
                self.assertEqual(math.dist(mondo(f),mondo(r[0])),780)
                verifica(caso,r,n)

    def test_rotazioni_e_riserva_nicchia(self):
        angoli = {calcolo(*c,n=1)[1] for _,_,_,c in varianti()}
        self.assertEqual(angoli,{-90,0,90,180})
        m,su,_,d,c,f = self.args
        # Davanti alla nicchia non si piazza la tenda nemmeno con la via libera.
        self.assertIsNone(calcolo(m,su,(5,2),d,c,f,nicchia=(6,2),dir_n=(1,0),zona={(3,2)}))

    def test_quattro_fronti_chiusi(self):
        # Con la posa in (2,0), casi in cui il lato corto punta verso ciascun asse.
        for centro,atteso in [((2,-4),180),((2,4),0),((-4,1),90),((5,-1),-90)]:
            with self.subTest(centro=centro):
                r = calcolo(*self.args,zona={centro})
                self.assertIsNotNone(r)
                self.assertEqual(r[1],atteso)
                self.assertNotIn(centro,r[-1])
                verifica(self.args,r)

    def test_quota_estremi_e_campione_interno(self):
        t,_,_,rx,ry,_ = calcolo(*self.args)
        x,y = (a*TILE for a in t)
        def pendio(dz):
            return lambda a,b: (a-x)*dz/(2*rx)
        solo = dict(zona={t})
        self.assertIsNotNone(calcolo(*self.args,quota=pendio(6),**solo))
        self.assertIsNone(calcolo(*self.args,quota=pendio(6.1),**solo))
        dosso = lambda a,b: 7 if (a,b)==(x+rx/2,y-ry/2) else 0
        self.assertIsNone(calcolo(*self.args,quota=dosso,**solo))
        self.assertNotEqual(calcolo(*self.args,quota=dosso)[0],t)

    def test_nicchia_su_tutte_le_sezioni(self):
        # Prolunga un varco vero della sezione con un corridoio di quattro celle.
        # La nicchia di prova è nella parete finale, mai nel grafo di cammino.
        verifiche = 0
        for nome,rot,spec,(m,su,_,d,c,f) in varianti():
            varchi = [(math.dist(su,p),p,delta) for p in m for delta in DIR
                      if any(a<0 or a>=20 for a in somma(p,delta))]
            _,p,delta = max(varchi)
            griglia = m|{somma(p,delta,k) for k in range(1,5)}
            giu = somma(p,delta,4)
            foro = somma(p,delta,5)
            accesso = somma(p,delta,3)
            for n in (1,5,10):
                with self.subTest(stanza=nome,rot=rot,spec=spec,n=n):
                    caso = (griglia,su,giu,d,c,f)
                    r = calcolo(*caso,n=n,nicchia=foro,dir_n=delta,zona=m)
                    self.assertIsNotNone(r)
                    verifica(caso,r,n)
                    libere = griglia-{c,giu,foro,r[0]}-({f} if n%5==0 else set())
                    self.assertIn(accesso,visita(libere,su))
                    self.assertIn(accesso,r[-1])
                    self.assertLessEqual(math.dist(giu,accesso)*260,340)
                    self.assertLessEqual(abs(92-30),300)
                    self.assertIsNone(calcolo(*caso,n=n,nicchia=foro,dir_n=delta,vuoto={accesso}))
                    verifiche += 1
        self.assertEqual(verifiche,48)

    def test_nicchia_fuori_portata(self):
        op = dict(nicchia=(10,0),dir_n=(1,0))
        self.assertIsNone(calcolo(*self.args,**op,tile=341))
        self.assertIsNone(calcolo(*self.args,**op,quota=lambda x,y:239 if x==8*260 else 0))
        self.assertIsNotNone(calcolo(*self.args,**op,quota=lambda x,y:238 if x==8*260 else 0))
        self.assertIsNone(calcolo(*self.args,nicchia=(9,1),dir_n=(1,0)))
        # Accesso isolato: dev'essere raggiungibile senza passare sulle scale.
        self.assertIsNone(calcolo(*self.args,**op,vuoto={(7,0),(8,1),(8,-1)}))

    def test_ripiego_e_ingombri(self):
        r = calcolo(*self.args)
        verifica(self.args,r)
        t = r[0]
        for opzioni in (dict(vuoto={t}),dict(corda=t),
                        dict(vuoto={somma(t,(1,0))}),dict(zona=self.m-{t})):
            altro = calcolo(*self.args,**opzioni)
            self.assertIsNotNone(altro)
            self.assertNotEqual(t,altro[0])
            verifica(self.args,altro)
        for indice in (4,5):
            prova = list(self.args)
            prova[indice] = t
            altro = calcolo(*prova)
            self.assertNotEqual(t,altro[0])
            verifica(prova,altro)
        self.assertEqual(calcolo(*self.args[:5],t,n=1)[0],t)

    def test_rinuncia_senza_spazio(self):
        self.assertIsNone(calcolo(*self.args,zona=set()))
        self.assertIsNone(calcolo(*self.args,quota=lambda x,y:0.1*x))
        self.assertIsNone(calcolo(*self.args,soffitto=lambda x,y:239))
        self.assertIsNone(calcolo(*self.args,tile=240))
        self.assertIsNone(calcolo(*self.args,vuoto={(9,0)}))
        self.assertIsNone(calcolo(*self.args,vuoto={(5,y) for y in range(-9,10)}))
        for larghezza in (1,2):
            m = set(product(range(10),range(larghezza)))
            self.assertIsNone(calcolo(m,*self.args[1:]))
        self.assertEqual(calcolo(*self.args,quota=lambda x,y:73.)[2],183.)

    def test_protegge_rotta_e_diagonale(self):
        self.assertIsNone(calcolo(*self.args,zona={(5,0)}))
        m = self.m-{(4,0)}
        self.assertEqual(posa(m,(0,0))[0][0],math.cos(math.pi/4))
        self.assertIsNone(calcolo(m,*self.args[1:],zona={(3,2)}))
        verifica((m,*self.args[1:]),calcolo(m,*self.args[1:]))

    def test_semi_ripetibili(self):
        esiti = []
        for seed in range(128):
            rng = Random(seed)
            m = {p for p in sorted(self.m) if rng.random()>.19} | {(x,0) for x in range(10)}
            caso = (m,*self.args[1:])
            r = calcolo(*caso)
            esiti.append(r is not None)
            if r:
                verifica(caso,r)
        print("Semi 0..127, posizioni verificate",sum(esiti),"rinunce",128-sum(esiti))
        self.assertTrue(any(esiti) and not all(esiti))

if __name__=="__main__":
    unittest.main(verbosity=2)
