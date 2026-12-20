"""Il segno del Lanternaio, dalla bacheca della Gilda alla luna di Bakunawa.

Tutte le forme sono in metri. La staffa della lanterna tocca la parete a X
meno 50 cm dalla sua origine. La placca e il manico hanno l'origine a terra
sotto Elia. Il centro della luna coincide con il centro della sua orbita.
"""
import argparse
from hashlib import sha256
import json
import struct
from math import cos, sin, tau, sqrt
from pathlib import Path
import random

from custodia_cenere import arco, anello, blocco, trave, girato, ingloba
from varn_pietra import Stone, PALETTE, add, sub, mul, unit, dot, cross
from varn_pietra import grain, _png, X, Y, Z

PALETTE.update({
    "FerroCotto": ((.052,.049,.048),.75,.614,None),
    "Cannella": ((.35,.122,.037),.054,.71,None),
    "Giada": ((.025,.082,.084),.36,.312,None),
    "Specchio": ((.153,.248,.232),.61,.307,None),
    "Smeriglio": ((.074,.146,.151),.58,.313,None),
    "Avorio": ((.88,.694,.416),.27,.39,None),
    "PietraLunare": ((.97,.974,.989),.041,.831,None),
})


def cordone(m,base,direzione,r,passo,n,rotte=False):
    """Una fune di tre capi a elica stretta, interrotta sul ferro rotto."""
    u=unit(direzione)
    v=unit(cross(u,Z))
    w=cross(u,v)
    for k in range(3):
        path=[]
        estremo=n*12+(k*2 if rotte else 0)
        for i in range(estremo+1):
            t=tau*(i/12+k/3)
            a=r*(1.+max(0,i-n*12)*.053)
            path.append(add(add(base,mul(u,i*passo/12)),add(mul(v,a*cos(t)),mul(w,a*sin(t)))))
        m.tube("Trama" if k!=1 else "Cannella",path,.00257,5,rough=.037,axis=u,tile=.18)


def impugnatura(rotta=False):
    """Stessi due archi, fermagli e cordino sul reperto e sulla lanterna."""
    m=Stone("Manico")
    for s in (-1,1):
        m.tube("FerroCotto",[(s*.125,0,-.071),(s*.121,0,.027),(s*.099,0,.057),
                              (s*.079,0,.061)], [.009,.009,.011,.008],7)
        anello(m,"Bronzo",(s*.125,0,-.078),Y,.017,.007,14)
        m.tube("BronzoScuro",[(s*.102,0,.059),(s*.084,0,.059),(s*.071,0,.059)],
               [.013,.021,.017],9)
        for a in (.071,.092):
            anello(m,"Ottone",(s*a,0,.059),X,.0178,.0032,13,5)
        if rotta:
            m.tube("BronzoScuro",[(s*.125,0,-.062),(s*.125,0,-.102),
                                   (s*.117,.019,-.119)],[.009,.008,.003],6,rough=.14,faceted=True)
    m.tube("QuerciaFumo",[(-.091,0,.059),(.091,0,.059)],.013,10)
    cordone(m,(-.072,0,.059),X,.01445,.0142,5,rotta)
    m.tube("Ottone",[(-.014,0,.059),(.004,0,.059)],[.018,.017],10)
    # Sul lato destro la seconda metà del manico è sempre liscia e brunita.
    m.tube("Cannella",[(.004,0,.059),(.066,0,.059)],[.016,.013],10)
    return m


def lanterna():
    m=Stone("EliaLanterna")
    # Il vetro color petrolio non ha emissione. È la lanterna spenta della Gilda.
    m.form("BronzoScuro",[(0,0,z,r,r) for z,r in (
        (-.421,.032),(-.406,.049),(-.37,.054),(-.322,.153),(-.309,.192),
        (-.281,.197),(-.267,.161),(-.243,.161))],n=8,phase=tau/16,rough=.006,tile=.531)
    m.form("Giada",[(0,0,z,r,r) for z,r in (
        (-.243,.161),(-.094,.181),(.091,.165),(.118,.15))],8,phase=tau/16,rough=.001)
    m.form("BronzoScuro",[(0,0,z,r,r) for z,r in
        ((.104,.174),(.125,.211),(.147,.21),(.166,.174),(.219,.136),
         (.239,.13),(.257,.108),(.283,.091),(.303,.043))],8,phase=tau/16,rough=.008,tile=.396)
    for z,r in ((-.398,.051),(-.302,.189),(-.249,.169),(.112,.17),(.142,.201),(.248,.119),(.292,.065)):
        anello(m,"Ottone",(0,0,z),Z,r,.0065,24)
    for i in range(8):
        a=tau*(i+.5)/8
        u,v=cos(a),sin(a)
        m.tube("Bronzo",[(r*u,r*v,z) for z,r in ((-.304,.19),(-.251,.163),(-.098,.183),(.105,.169),(.156,.207))],
               [.014,.013,.009,.012,.014],6,rough=.018)
        m.tube("FerroCotto",[(r*u,r*v,z) for z,r in ((.133,.199),(.163,.19),(.217,.147),(.243,.134))],.0066,6)
        for z,r in ((-.297,.194),(.137,.209)):
            m.bulb("Ottone",(r*u,r*v,z),(.011,.011,.011),6,4)
        # Riflessi bruniti nei vetri. Ogni filo di ottone segue le nervature.
        pannello=Stone("Vetro")
        for s in (-1,1):
            pannello.tube("Smeriglio",[(s*.042,-.152,-.227),(s*.052,-.169,-.086),
                                      (s*.04,-.156,.062),(s*.022,-.153,.093)],
                          [(.006,.002),(.007,.002),(.003,.002),(.001,.001)],5,axis=X,rough=.03)
            pannello.tube("BronzoScuro",[(s*.061,-.153,-.239),(s*.049,-.158,-.201),
                                         (0,-.169,-.119),(s*.051,-.162,.045),(s*.061,-.161,.11)],
                          [.005,.006,.003,.004,.006],5)
        m0=i*tau/8
        ingloba(m,girato(pannello,(0,0,0),m0))
    # Il marchio è una mezzaluna fissata da tre rivetti, ripresa sulla placca.
    arco(m,"Ottone",(0,-.186,-.046),(0,-1,0),.039,.111*tau,.889*tau,.0051,20,6)
    for a in (0.,tau/3,2*tau/3):
        m.bulb("Avorio",(.021*cos(a),-.182,-.046+.021*sin(a)),(.005,.007,.005),6,4)
    for s in (-1,1):
        m.tube("BronzoScuro",[(s*.093,0,.242),(s*.125,0,.241),(s*.125,0,.271)],.013,8)
        m.tube("Ottone",[(s*.125,-.019,.255),(s*.125,.019,.255)],.009,8)
    ingloba(m,girato(impugnatura(),(0,0,.334),0.))
    # Braccio a squadra di ferro forgiato, tasselli e gancio sul muro ovest.
    blocco(m,"FerroCotto",(0.,.481,.277),(.124,.044,.271))
    trave(m,"FerroCotto",(0.,.491,.427),(0.,-.039,.427),.043,.039)
    trave(m,"FerroCotto",(0.,.471,.193),(0.,.137,.411),.028,.034)
    for z in (.182,.354):
        m.tube("Ottone",[(0.,.465,z),(0.,.449,z)],.016,8)
    anello(m,"FerroCotto",(0.,0.,.401),X,.039,.0064,16)
    return girato(m,(0.,0.,0.),tau*.25)


# Alfabeto corsivo inciso su due righe e grado al centro, visto dall'alto.
TRATTI={
    "A":"00 48 80 / 23 63",
    "C":"87 68 28 06 02 20 60 81",
    "D":"00 08 58 86 82 50 00",
    "E":"88 08 00 80 / 04 64",
    "I":"18 78 / 48 40 / 10 70",
    "L":"08 00 80",
    "M":"00 08 44 88 80",
    "O":"20 02 06 28 68 86 82 60 20",
    "R":"00 08 68 87 85 64 04 / 44 80",
    "S":"87 68 28 07 05 24 64 83 81 60 20 01",
    "Z":"08 88 00 80",
}


def sigla(m,testo,centro,passo,h,tratto,mat):
    for i,c in enumerate(testo):
        x0=centro[0]+(i-(len(testo)-1)/2)*passo
        for line in TRATTI[c].split(" / "):
            path=[(x0+(int(x)/8-.5)*passo*.728,centro[1]+(int(y)/8-.5)*h,centro[2])
                  for x,y in line.split()]
            m.tube(mat,path,tratto,5,rough=.019,axis=Z)


def rovescia(modello,angolo):
    # Inclinazione del reperto attorno all'asse della sua impugnatura.
    c,s=cos(angolo),sin(angolo)
    def posa(p):
        return p[0],p[1]*c-p[2]*s,p[1]*s+p[2]*c
    for vs,ns,_,_ in modello.parts.values():
        vs[:]=[posa(a) for a in vs]
        ns[:]=[posa(a) for a in ns]
    return modello


def resti():
    m=Stone("EliaResti")
    placca=Stone("Placca")
    blocco(placca,"BronzoScuro",(0.,0.,-.003),(.16,.104,.012),.008)
    blocco(placca,"Ottone",(0.,0.,.003),(.154,.098,.005),.007)
    blocco(placca,"FerroCotto",(0.,0.,.0055),(.145,.09,.003),.0035)
    sigla(placca,"ELIA",(0,.032,.0074),.012,.013,.00092,"Avorio")
    sigla(placca,"MEZZACORDA",(0,-.029,.0074),.0126,.014,.00094,"Avorio")
    sigla(placca,"S",(0.,.002,.0076),.044,.034,.0022,"Ottone")
    for s in (-1,1):
        verso=0. if s<0 else .5
        arco(placca,"Ottone",(s*.043,.002,.0075),Z,.013,(verso+.111)*tau,(verso+.889)*tau,.00148,14,6)
        for k in range(3):
            a=tau*(verso+k/3)
            placca.bulb("Avorio",(s*.043+.0061*cos(a),.002+.0061*sin(a),.0077),
                         (.00143,.00143,.00121),6,4)
        for y in (-.039,.039):
            placca.bulb("Ottone",(s*.066,y,.007),(.003,.003,.0024),6,3)
    # La placca è appoggiata al bordo della scarsella. La lettera S si legge
    # prima del nome e spiega il rango anche da lontano.
    m.form("QuerciaFumo",[(.157,-.237,z,w,h) for z,w,h in
           ((0.,.106,.094),(.04,.11,.092),(.076,.097,.083),(.115,.055,.041))],8,sharp=.557)
    m.tube("Ceralacca",[(.08,-.312,.024),(.146,-.317,.034),(.248,-.295,.025)],
           [(.021,.009)]*3,7,axis=Z)
    ingloba(m,girato(rovescia(placca,.886),(.16,-.35,.07),.094))
    # Cinturino fra retro della placca e scarsella.
    trave(m,"QuerciaFumo",(.16,-.324,.069),(.16,-.242,.086),.073,.022)
    trave(m,"QuerciaFumo",(.16,-.376,.015),(.16,-.258,.032),.099,.028)
    # Il manico poggia sul bordo di due scaglie di basalto. Le cerniere
    # spezzate sono ancora riconoscibili, il vetro è scomparso.
    m.form("Serena",[(.42,-.299,z,x,y) for z,x,y in
           ((0.,.164,.151),(.045,.157,.142),(.078,.149,.128),(.094,.119,.09))],9,rough=.164)
    # Due schegge sostengono l'anello e il tratto di impugnatura.
    m.bulb("Serena",(.395,-.239,.091),(.064,.037,.031),8,4,rough=.096)
    m.bulb("Serena",(.551,-.352,.058),(.046,.048,.03),8,4,rough=.098)
    m.bulb("Serena",(.325,-.403,.055),(.048,.061,.045),8,4,rough=.094)
    ingloba(m,girato(rovescia(impugnatura(True),-1.355),(.42,-.30,.12),.31))
    for k in range(7):
        a=.63*k+1.05
        x,y=.347+.196*cos(a),-.288+.131*sin(a)
        m.bulb("Serena",(x,y,.011),(.021,.025,.014),6,3,rough=.27)
    return m



def sfera(livello):
    # La stessa posizione compare nelle due facce di ogni bordo della
    # geosfera. Anche il taglio dei crateri attraversa le cuciture dei venti lati.
    g=(1.+sqrt(5.))*.5
    punti=[unit(p) for p in ((-1,g,0),(1,g,0),(-1,-g,0),(1,-g,0),
           (0,-1,g),(0,1,g),(0,-1,-g),(0,1,-g),(g,0,-1),(g,0,1),(-g,0,-1),(-g,0,1))]
    triangoli=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),
               (1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
               (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),
               (4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(livello):
        cache={}
        nuovi=[]
        def centro(a,b):
            lato=(min(a,b),max(a,b))
            if lato not in cache:
                cache[lato]=len(punti)
                punti.append(unit(add(punti[a],punti[b])))
            return cache[lato]
        for a,b,c in triangoli:
            p,q,r=centro(a,b),centro(b,c),centro(c,a)
            nuovi.extend(((a,p,r),(b,q,p),(c,r,q),(p,q,r)))
        triangoli=nuovi
    return punti,triangoli


def colore_luna(t):
    # La variazione cromatica segue la topografia, senza strisce tra le facce.
    livelli=((0.,(96,122,156)),(.34,(129,155,185)),(.58,(172,197,215)),
             (.812,(213,225,230)),(1.,(248,246,236)))
    for (x,a),(y,b) in zip(livelli,livelli[1:]):
        if t<=y:
            u=max(0.,(t-x)/(y-x))
            return tuple(int(q+(r-q)*u+.5) for q,r in zip(a,b))
    return livelli[-1][1]


class LunaScavata(Stone):
    def export(self,textures):
        # La prima coordinata della trama è il grado d'erosione. Il gradiente
        # continuo sostituisce le fasce di materiale sui fianchi dei crateri.
        pigmenti=bytearray()
        for i in range(256):
            for j in range(256):
                t=j/255+.036*sin(.147*i+.736*j)*cos(.319*i+.091*j)
                pigmenti.extend(colore_luna(t))
        glb=super().export((_png(256,pigmenti),textures[1]))
        lunghezza=struct.unpack_from("<I",glb,12)[0]
        doc=json.loads(glb[20:20+lunghezza])
        blocco=glb[20+lunghezza:]
        # L'emissione usa gli stessi colori del sale. Le ombre restano leggibili
        # quando la luna si alza e illumina i resti del Lanternaio.
        mat=doc["materials"][0]
        mat["emissiveTexture"]={"index":0}
        mat["emissiveFactor"]=[.262,.341,.487]
        mat["normalTexture"]["scale"]=.625
        dati=json.dumps(doc,separators=(",",":"),allow_nan=False).encode("utf-8")
        dati+=b" "*(-len(dati)%4)
        return struct.pack("<4sIII4s",b"glTF",2,20+len(dati)+len(blocco),len(dati),b"JSON")+dati+blocco


def luna():
    m=LunaScavata("EliaLuna")
    rng=random.Random(700706)
    # I tre impatti sul viso della luna sono riconoscibili sia dal fondo
    # dell'arena sia sulla verticale dopo la liberazione.
    crateri=[(unit((-1.,-2.,.61)),.218),(unit((.74,-1.,-.316)),.14),
             (unit((.13,-1.,-.722)),.167),(unit((.316,-.32,-1.)),.24)]
    for k in range(109):
        centro=unit(tuple(rng.uniform(-1.,1.) for _ in range(3)))
        r=.032+.129*rng.random()**3
        if all(dot(centro,altro)<1.-.39*(r+d)**2 for altro,d in crateri):
            crateri.append((centro,r))
    v,f=sfera(5)
    vs=[]
    tinte=[]
    for p in v:
        x,y,z=p
        faglia=sin(7*x+1.6*sin(9*z)+2.4*sin(y*5))
        bruma=.67*sin(5*x+3*y+.71*cos(13*y))+.47*sin(8*z+3.*x*y)+.29*faglia
        cresta=sin(x*21+z*13+1.2*bruma)*cos(y*17+2.01*sin(z*11))
        albedo=.53+.27*bruma+.085*cresta+rng.uniform(-.041,.041)
        delta=.006*bruma+.0062*cresta+.0023*faglia
        for centro,r in crateri:
            d2=2.*(1.-dot(centro,p))/(r*r)
            if d2>=2.29:
                continue
            t=sqrt(max(d2,0.))
            bordo=max(0.,1.-abs(t-.989)/.334)
            conca=max(0.,1.-t**2)
            delta+=r*(.122*bordo-.219*conca+.063*max(0.,1.-t/.264))
            albedo+=.281*bordo-.34*conca
        vs.append(mul(p,1.888+delta))
        tinte.append(albedo)
    # Mantiene il diametro richiesto in tutti gli assi, senza spostare il perno.
    limiti=[(min(q),max(q)) for q in zip(*vs)]
    vs=[tuple(3.8*(a-lo)/(hi-lo)-1.9 for a,(lo,hi) in zip(vr,limiti)) for vr in vs]
    ns=[(0.,0.,0.)]*len(vs)
    for a,b,c in f:
        n=cross(sub(vs[b],vs[a]),sub(vs[c],vs[a]))
        for i in (a,b,c):
            ns[i]=add(ns[i],n)
    ns=[unit(n) for n in ns]
    punti,normali,tex,facce=m.parts["PietraLunare"]
    for i,(x,y,z) in enumerate(v):
        punti.append(vs[i])
        normali.append(ns[i])
        tex.append((.023+.954*max(0.,min(1.,tinte[i])),
                    .5+.199*sin(x*9.+y*4.)+.186*cos(z*7.+x)))
    for a,b,c in f:
        facce.extend((a,b,c))
    return m


FABBRICA=(lanterna,resti,luna)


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
