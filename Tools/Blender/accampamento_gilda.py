"""Accampamento dei Discensori e raccolta. Un solo modello per soggetto.

Metri di officina, Z verticale. La tenda è chiusa, con il lembo rivolto a -Y.
Tutti i modelli condividono il suolo locale a zero, le basi vi affondano appena.
"""
import argparse
from hashlib import sha256
from math import cos, sin, tau, pi
from pathlib import Path
import random

from varn_pietra import Stone, PALETTE, add
from varn_pietra import grain, spot, X, Y, Z
from custodia_cenere import arco, anello, trave, blocco

PALETTE.update({
    "TelaGilda": ((.034,.141,.135),.018,.85,None),
    "Cuoio": ((.214,.073,.028),.02,.746,None),
    "Stelo": ((.026,.092,.032),.015,.82,None),
    "Foglia": ((.153,.402,.067),.034,.619,None),
    "Zolfo": ((.964,.547,.067),.05,.479,(.178,.067,.002)),
    "Cristallo": ((.096,.387,.45),.549,.224,(.02,.094,.1)),
    "Rattoppo": ((.263,.043,.027),.015,.847,None),
    "Ferro": ((.089,.091,.103),.598,.573,None),
})


def pedana(m,mat,larg,prof,h,righe,rumore,passo,n=12):
    profilo=[(x*larg,y*prof,z*h,a*larg,b*prof) for x,y,z,a,b in righe]
    m.form(mat,profilo,n,rough=rumore,tile=passo,sharp=.763)


def colmo(u):
    return 2.168-.085*sin(u*pi)+.026*sin(4*pi*u)


def tetto(m):
    # La sequenza antioraria delle sezioni raccorda telo, falde e colmo.
    # Le onde hanno nodi comuni in corrispondenza di cuciture e tiranti.
    lati=16
    livelli=[(-.09,1.43,1.014),(.055,1.426,1.005),(.26,1.377,.984),(.58,1.351,.962),
             (1.037,1.317,.961),(1.359,1.329,.967),(1.433,1.375,1.022),
             (1.538,1.159,1.03),(1.682,.85,1.018),(1.875,.496,1.009),
             (2.05,.223,1.002),(2.168,.041,.989)]
    sezioni=[]
    for k,(z,w,d) in enumerate(livelli):
        r=[]
        for lato in range(4):
            for i in range(lati):
                u=i/lati
                v=u*2.-1.
                piega=sin(u*pi)*(.022*cos(4*tau*u-z)+.019*sin(9*tau*u+2*z))
                s=-1. if lato<2 else 1.
                if lato%2==0:
                    x=-v*s*w
                    y=s*(d+piega*(1. if k<6 else .28))
                    h=z+.017*sin(6*pi*u)*sin(pi*u)
                else:
                    x=-s*(w+piega*(.19 if k==11 else 1.))
                    y=-s*v*d
                    ascissa=u if lato==1 else 1.-u
                    h=z-(.016 if k<6 else .085)*sin(ascissa*pi)+.026*sin(4*pi*ascissa)
                r.append((x,y,h))
        sezioni.append(r)
    m._surface("TelaGilda",sezioni,[z+.091 for z,_,_ in livelli],.94)
    # Picchetti, colmo, cinghie e cuciture.
    tratti=[(0,-.989+1.978*i/lati,colmo(i/lati)) for i in range(lati+1)]
    m.tube("QuerciaFumo",[(0,-1.065,2.142)]+[(x,y,h-.051) for x,y,h in tratti]+
           [(0,1.062,2.142)],.042,9,axis=X,tile=1.1)
    m.tube("Trama",tratti,[(.063,.025)]*len(tratti),8,axis=X,rough=.008,tile=.54)
    for k in (0,16,32,48):
        m.tube("Trama",[r[k] for r in sezioni],.024,6,rough=.016,tile=1.)
    for k in (1,5,6):
        r=sezioni[k]
        m.tube("Cuoio" if k!=6 else "Trama",r+[r[0]],.027 if k==5 else .018,
               6,rough=.009,axis=Z,tile=.62)
    for s in (-1,1):
        for t in (-1,1):
            # Ogni picchetto e la sua corda sono interni alla base di collisione.
            x=1.432*s
            y=1.032*t
            trave(m,"QuerciaFumo",(x,y,-.066),(x+.019*s,y+.013*t,.237),.051,.051,Y)
            m.tube("Trama",[(1.325*s,.964*t,1.423),(x,y,.156),(x+.021*s,y,.171)],
                   [.016,.014,.013],7,tile=.71)
            palo=(1.327*s,.965*t,1.423)
            trave(m,"QuerciaFumo",(1.381*s,.983*t,-.067),palo,.067,.067,Y)
            m.tube("Ottone",[palo,add(palo,(0,0,.076))],[.051,.027],7,tile=.4)
        for k in (2,6,10,14):
            j=16+k if s==1 else 48+k
            m.tube("Trama",[(x+.009*s,y,z+.004) for x,y,z in (r[j] for r in sezioni)],.011,5,tile=.67)
        for k in (0,32):
            # Le cordicelle visibili da dietro rendono leggibile il profilo.
            j=k+(4 if s>0 else 12)
            m.tube("Cuoio",[(x,y+(-.006 if k==0 else .006),z) for x,y,z in
                             (r[j] for r in sezioni[:6])],.021,6,tile=.77)
    for lato in (16,48):
        for k in range(8):
            # Mantovana a denti alternati sotto la gronda, con bordo chiaro.
            l=sezioni[6][lato+2*k]
            r=sezioni[6][(lato+2*k+2)%64]
            punto=add(spot(l,r,.5),(0,0,-.19-.064*(k%2)))
            m.tube("Cuoio",[(l[0],l[1],l[2]),punto,r],.015,6,tile=.68)
            m.tube("Trama",[add(spot(l,r,.5),(0,0,.014)),punto],
                   [(.105,.014),(.009,.013)],6,axis=Y,faceted=True,tile=.72)
    # Puntali della trave di colmo.
    for s in (-1,1):
        m.tube("Ottone",[(0,s*1.024,2.142),(0,s*1.075,2.142)],.052,10,tile=.51)


def chiusura(m):
    # I due lembi sono annodati, la tenda non ha un varco attraversabile.
    for s in (-1,1):
        bordo=[(.052*s,-1.034,.009),(.066*s,-1.015,.382),
                (.085*s,-1.004,.987),(.061*s,-1.034,1.424),
                (.03*s,-1.056,1.832),(0.,-1.026,2.09)]
        m.tube("Trama",bordo,[(.039,.02),(.037,.022),(.056,.026),(.058,.024),
                               (.036,.021),(.018,.014)],9,axis=X,sharp=.69,tile=.85)
        for j in range(5):
            z=.215+.231*j
            z0=z+.039*s
            anello(m,"Ottone",(.085*s,-1.036,z0),Y,.026,.008,10,5)
            m.tube("Cuoio",[(.094*s,-1.054,z0),(-.081*s,-1.057,z+.188-.039*s)],.011,6,tile=.4)
    for t in (-1,1):
        y=t*1.059
        # Rattoppo di cuoio a scudo su cui è battuto il gancio dei Discensori.
        m.form("Cuoio",[(0,1.011*t,1.281,.049,.043),(0,1.012*t,1.421,.222,.044),
                        (0,1.011*t,1.583,.288,.046),(0,1.012*t,1.825,.276,.042),
                        (0,1.014*t,1.894,.067,.039)],14,sharp=.253,tile=.73,rough=.009)
        for s in (-1,1):
            m.tube("Ottone",[(s*.214,y,1.754),(s*.203,y,1.639),
                              (s*.066,y,1.518),(0,y,1.46)],[.016,.025,.023,.012],7)
            m.tube("Trama",[(s*.238,y,1.528),(s*.121,y,1.429),(0,y,1.337)],.013,6)
        anello(m,"Ottone",(0,y,1.751),Y,.093,.017,18)
        m.tube("Ottone",[(0,y,1.824),(0,y,1.503)],[.013,.018],7)
    for s in (-1,1):
        trave(m,"QuerciaFumo",(1.324*s,-.974,-.035),(1.298*s,-.986,1.541),.082,.071,Y)
    # Sacca delle corde e due rotoli di ricambio sotto la falda destra.
    blocco(m,"Cuoio",(.844,-1.014,.303),(.428,.131,.423),.044)
    for s in (-1,1):
        x=.84+s*.124
        m.tube("Cuoio",[(x,-1.064,.479),(x,-1.007,.609),(x,-.993,1.275),
                         (x,-1.027,1.394),(x,-1.011,1.439)],
               [(.027,.013)]*5,7,axis=X,tile=.75)
        trave(m,"Trama",(x,-1.082,.143),(x,-1.072,.514),.029,.018,Y)
        blocco(m,"Ottone",(x,-1.084,.359),(.067,.017,.041))
    # Coda intrecciata che prende la corda di gronda.
    m.tube("Cuoio",[(-.75,-1.039,1.235),(-.745,-1.021,1.394),
                     (-.73,-.993,1.46)],[.024,.02,.018],6)
    for k in range(4):
        anello(m,"Trama",(-.75,-.994-.022*k,.94),Y,.197-.013*k,.018,23,6)
    trave(m,"Cuoio",(-.75,-1.059,1.062),(-.75,-1.029,1.323),.043,.034,Y)
    m.tube("Trama",[(-.716,-1.069,.772),(-.652,-1.069,.505),(-.774,-1.064,.281)],
           [.018,.017,.014],6,tile=.53)


def rammendo(m):
    # Lo strappo sul fianco è chiuso con una toppa cucita a mano.
    def punto(y,z):
        return (-1.409+.116*(z-.15)+.018*sin(y*13.),y,z)
    m.tube("Rattoppo",[punto(.431,.204),punto(.447,.266),punto(.428,.452),
                         punto(.46,.591),punto(.464,.624)],
           [(.178,.033),(.212,.04),(.197,.047),(.169,.045),(.133,.027)],
           9,axis=Y,rough=.016,sharp=.321,tile=.53)
    for j in range(5):
        h=.24+.075*j
        for sign in (-1,1):
            y=.438+sign*(.211-.013*j)
            m.tube("Trama",[punto(y+sign*.025,h-.018),add(punto(y,h),(-.047,0,0)),
                            add(punto(y-sign*.056,h+.013),(-.029,0,0))],.007,5)


def tenda():
    m=Stone("CampoGilda")
    tetto(m)
    chiusura(m)
    rammendo(m)
    return m


def crosta(m,radice,r,h):
    pedana(m,"Basalto",r,r*.93,h,
           [(0,0,-1.,.794,.88),(0,0,.104,.931,.983),(.083,-.028,.77,.847,.692),
            (.11,.0,1.04,.416,.574)],.052,.56)
    rng=random.Random(radice)
    for k in range(7):
        a=k*tau/7+.029*rng.random()
        d=r*(.81+.127*rng.random())
        p=(cos(a)*d,sin(a)*d*.925,h*.244)
        m.bulb("Serena",p,(r*.155,r*.159,h*(.321+.44*rng.random())),7,3,rough=.172,tile=.35)


def erbe():
    """Rosetta di foglie, tre tralci fioriti e capsule color miele."""
    m=Stone("CampoErbe")
    crosta(m,162,.214,.054)
    rng=random.Random(1352)
    for j in range(14):
        a=j*2.39996323
        lungo=(j%3)==0
        r=.16+.096*rng.random()
        h=.164+(.2 if lungo else .09)*rng.random()
        x,y=cos(a),sin(a)
        q=(x*r,y*r,h*(.78 if lungo else .64))
        bordo=(-y,x,0.)
        # Il profilo della foglia ha una costa in rilievo e una punta ricurva.
        m.tube("Foglia" if j%3 else "Stelo",
               [(0,0,.023),(.086*x,.086*y,h*.771),
                (r*.68*x,r*.68*y,h),(.886*r*x,.886*r*y,.893*h),q],
               [(.006,.009),(.043,.009),(.048,.011),(.032,.009),(.002,.003)],
               5,rough=.051,axis=bordo,faceted=True,tile=.45)
    for k in range(3):
        ang=k*tau/3+.491
        x,y=.137*cos(ang),.158*sin(ang)
        h=.51-.081*k
        path=[(0,0,.041),(.25*x,.25*y,.116),(.4*x,.47*y,h*.61),
              (.99*x,.91*y,h*.76),(x,y,h)]
        m.tube("Stelo",path,[.014,.012,.011,.008,.006],6,tile=.37)
        for i in range(5):
            phi=tau*i/5
            u,v=.052*cos(phi),.052*sin(phi)
            m.tube("Zolfo",[path[-1],(x+.5*u,y+.5*v,h+.016),(x+u,y+v,h+.026)],
                   [(.004,.006),(.016,.01),(.011,.005)],5,axis=(-v,u,0),tile=.39)
        m.bulb("Sale",(x,y,h+.015),(.017,.017,.024),7,3)
        p=spot(path[2],path[3],.638)
        m.bulb("Zolfo",p,(.016,.013,.024),7,3)
    return m


def minerale():
    """Vena di ferro nel basalto. Il cristallo ha superficie incisa a sei facce."""
    m=Stone("CampoVena")
    crosta(m,117,.322,.111)
    for p,r,h in (((-.114,.063,.149),.222,.157),((.148,.036,.114),.192,.142),
                  ((.092,-.143,.093),.144,.112)):
        m.bulb("Ferro",p,(r,r*.8,h),9,4,rough=.079,sharp=.583,tile=.59)
    for i,(x,y,h,r,tx,ty) in enumerate((
        (-.088,.038,.548,.077,-.16,.06),(.016,.052,.435,.075,.038,.16),
        (.134,-.041,.34,.068,.241,-.102),(-.093,-.061,.308,.054,-.215,-.194),
        (.171,.075,.28,.05,.255,.192),(-.18,.024,.299,.061,-.269,.101),
        (.001,-.127,.243,.052,.018,-.217),(-.019,-.05,.351,.041,-.044,-.14))):
        a=(x,y,.077)
        b=(tx,ty,h)
        m.tube("Cristallo" if i%3!=1 else "Verderame",[a,spot(a,b,.284),spot(a,b,.793),
               spot(a,b,.885),b],[.81*r,r,.907*r,.72*r,.094*r],6,
               axis=X,faceted=True,rough=.035,phase=.42*i,tile=.46)
    # Vene nel basalto e piccole facce di pirite riunite nei suoi incavi.
    for x,y,z in ((-.205,-.074,.159),(.161,-.223,.116),(-.043,-.156,.184),(.199,.142,.139)):
        for j in range(3):
            ang=j*2.174
            d=(.043*cos(ang),.042*sin(ang),.037+.019*j)
            p=(x+.014*cos(ang),y+.024*sin(ang),z-.029)
            m.tube("Ottone",[p,add(p,d),add(add(p,d),(.012,-.01,.018))],
                   [.032,.021,.009],5,phase=j*.8,rough=.043,faceted=True,tile=.24)
    m.tube("Ottone",[(-.17,-.186,.071),(-.069,-.188,.088),(-.03,-.23,.117),
                      (.052,-.267,.101),(.093,-.274,.072)],
           [.007,.011,.014,.013,.004],6,axis=Y,tile=.32)
    return m


def osso(m,a,b,r):
    m.tube("Osso",[a,spot(a,b,.26),add(spot(a,b,.57),(0,.006,.003)),b],
           [r*1.17,r*.843,r*.807,r*1.28],7,tile=.32)
    for p in (a,b):
        for s in (-1,1):
            m.bulb("Sale",add(p,(0,.014*s,0)),(r*1.32,r,r*1.22),7,3,rough=.061,tile=.32)


def ossa():
    """Resti minerali di una bestia cornuta, tra le costole un laccio antico."""
    m=Stone("CampoOssa")
    crosta(m,931,.234,.061)
    osso(m,(-.213,-.148,.058),(.135,.037,.099),.023)
    osso(m,(.196,-.139,.067),(-.181,.037,.103),.021)
    for i in range(4):
        arco(m,"Osso",(-.109+.061*i,.129,.054),X,.081-.004*i,0.,pi,.009,9,5)
    # La testa è lunga e bassa. Incavi scuri anziché occhi.
    m.form("Osso",[(0,-.071,.074,.041,.09),(0,-.054,.108,.064,.125),
                   (0,-.021,.18,.102,.127),(0,.014,.251,.119,.101),
                   (0,.021,.291,.092,.071),(0,.033,.304,.047,.046)],
           12,rough=.04,sharp=.76,tile=.37)
    m.tube("Osso",[(0,-.046,.227),(0,-.123,.199),(0,-.195,.132),(0,-.217,.107)],
           [(.077,.054),(.051,.047),(.046,.036),(.049,.031)],9,axis=X,tile=.38)
    m.bulb("Osso",(0,-.207,.116),(.052,.043,.038),11,5,sharp=.717,tile=.33)
    for s in (-1,1):
        m.bulb("Carbone",(.071*s,-.099,.214),(.036,.024,.032),8,4,sharp=.716,tile=.31)
        m.bulb("Basalto",(.019*s,-.245,.119),(.009,.009,.014),7,3)
        m.tube("Sale",[(.039*s,-.113,.245),(.087*s,-.097,.256),(.119*s,-.068,.217)],
               [.015,.019,.012],6,tile=.23)
        corn=[(.087*s,.018,.25),(.156*s,.041,.296),(.234*s,.084,.269),
              (.259*s,.049,.177),(.242*s,-.02,.124),(.186*s,-.081,.131),(.167*s,-.074,.167)]
        m.tube("Tufo",corn,[.046,.048,.036,.029,.022,.015,.006],7,
               axis=Y,faceted=True,tile=.36,rough=.071)
        m.tube("Bronzo",[spot(corn[0],corn[1],.62),spot(corn[0],corn[1],.88)],[.053,.052],8,axis=Y)
    m.tube("Cuoio",[(-.171,-.166,.061),(-.146,-.203,.053),(-.112,-.148,.087),
                    (-.072,-.089,.117),(-.053,-.098,.089)],[.006,.009,.009,.007,.006],6)
    return m


FABBRICA=(tenda,erbe,minerale,ossa)


def costruisci(radice):
    radice=Path(radice)/"OggettiDungeon"/"Cenere"
    radice.mkdir(exist_ok=True,parents=True)
    trama=grain()
    for crea in FABBRICA:
        m=crea()
        dati=m.export(trama)
        file=radice/(m.name+".glb")
        if file.exists():
            if file.read_bytes()!=dati:
                raise FileExistsError("Modello diverso. Usare una nuova cartella.")
        else:
            with file.open("xb") as flusso:
                flusso.write(dati)
        punti=[v for vs,_,_,_ in m.parts.values() for v in vs]
        limiti=[[round(op(a)*100,2) for a in zip(*punti)] for op in (min,max)]
        print(m.name,sum(len(f)//3 for _,_,_,f in m.parts.values()),limiti,sha256(dati).hexdigest())


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("radice",type=Path)
    costruisci(cli.parse_args().radice)
