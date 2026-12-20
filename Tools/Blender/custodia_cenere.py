"""Sala della Custodia. Metri, Z in alto, visitatore proveniente da sud.

Un modello per stazione, uno per arcata. Le piastre con il numero fanno
parte dell'abito di pietra. La fiamma e le ultime dita si muovono in UE.
Gli stampi, il leggio e gli altri mobili condividono il legno annerito.
"""
import argparse
from hashlib import sha256
from math import cos, sin, tau
from pathlib import Path
import random

from varn_pietra import Stone, PALETTE, add, sub, mul, unit, dot, cross, length
from varn_pietra import grain, spot, X, Y, Z

PALETTE.update({
    "Serena": ((.248, .264, .289), .02, .87, None),
    "Sabbia": ((.513, .433, .354), .02, .82, None),
    "QuerciaFumo": ((.151, .076, .048), .023, .786, None),
    "Trama": ((.54, .416, .281), .01, .94, None),
    "Ceralacca": ((.356, .012, .012), .053, .514, None),
    "BronzoScuro": ((.173, .074, .032), .715, .535, None),
    "Ottone": ((.777, .484, .179), .665, .406, None),
    "Tizzone": ((.458, .024, .002), .05, .86, (.987, .111, .012)),
    "Miele": ((1., .512, .066), .01, .63, (1., .552, .075)),
    "Cera": ((.886, .814, .667), .017, .635, None),
    "Tufo": ((.463, .47, .474), .024, .91, None),
    "Grigio": ((.271, .298, .323), .017, .932, None),
    "Peltro": ((.115, .121, .154), .61, .512, None),
})


def girato(m, p, yaw, scala=(1., 1., 1.)):
    """Porta un sottomodello nel riferimento del mobile senza perdere le UV."""
    c, s = cos(yaw), sin(yaw)
    def ruota(a):
        return c*a[0]-s*a[1], s*a[0]+c*a[1], a[2]
    for vs, ns, _, _ in m.parts.values():
        vs[:] = [add(p, ruota(tuple(q*k for q, k in zip(v, scala)))) for v in vs]
        ns[:] = [unit(ruota(tuple(q/k for q, k in zip(n, scala)))) for n in ns]
    return m


def ingloba(m, pezzo):
    for mat, (vs, ns, ts, indices) in pezzo.parts.items():
        p, n, uv, faces = m.parts[mat]
        off = len(p)
        faces.extend(off+i for i in indices)
        p.extend(vs)
        n.extend(ns)
        uv.extend(ts)


def trave(m, mat, p, q, larg, spess, up=Z, smusso=.009, rastrema=1.):
    asse = unit(sub(q,p))
    u = unit(cross(asse, up))
    v = cross(asse, u)
    a, b = larg/2, spess/2
    k = min(a*.46, b*.46, smusso)
    profilo = ((a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k),(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k))
    rings = [[add(base,add(mul(u,r*x),mul(v,r*y))) for x,y in profilo]
             for base,r in ((p,1.),(q,rastrema))]
    m._surface(mat, rings, [0.,length(sub(q,p))], 1.25, faceted=True)


def blocco(m, mat, centro, misura, smusso=.009):
    x, y, z = centro
    a, b, h = misura
    trave(m, mat, (x,y,z-h/2), (x,y,z+h/2), a, b, Y, smusso)


def arco(m, mat, p, asse, r, a, b, sez, n=20, lati=7, liscio=True):
    centro = unit(asse)
    u = X if abs(dot(centro,X)) < .1 else Y
    v = cross(centro,u)
    path = [add(p,add(mul(u,r*cos(t)),mul(v,r*sin(t)))) for t in (a+(b-a)*i/n for i in range(n+1))]
    m.tube(mat, path, [sez]*len(path), lati, axis=centro, rough=.004,
           phase=tau/lati/2, faceted=not liscio, sharp=1. if liscio else .22, tile=1.2)


def anello(m, mat, p, asse, r, sez, n=24, lati=6):
    # Cucitura sopra, le due sezioni terminali sono sepolte nell'ornamento.
    arco(m,mat,p,asse,r,0.,tau+.025,sez,n,lati)


def sole(m, p, r):
    # Il sigillo della Veglia ha sette raggi, il più alto punta allo zenit.
    x,y,z = p
    anello(m,"Ottone",p,(0,-1,0),r*.57,.046*r)
    m.tube("BronzoScuro",[p,(x,y-.125*r,z)],.39*r,20,rough=.008)
    m.bulb("Sale",(x,y-.135*r,z),(.23*r,.083*r,.23*r),12,4)
    for k in range(7):
        a = tau*(.25+k/7)
        u = (cos(a),0,sin(a))
        m.tube("Sale",[add(p,mul(u,r*d)) for d in (.5,.74,1. if k else 1.26)],
               [r*.056,r*.096,r*.009],5,rough=0.,axis=Y,faceted=True)


def arcata():
    """Una campata cieca in pietra, il lato a vista guarda la Y negativa."""
    m = Stone("CustodiaArcata")
    for segno in (-1,1):
        x = 1.963*segno
        m.form("Serena",[(x,-.18,z,a,b) for z,a,b in (
            (0.,.179,.205),(.234,.179,.205),(.36,.138,.169),(.51,.103,.119),
            (2.40,.103,.119),(2.49,.157,.18),(2.59,.186,.19))],
            n=8, sharp=.34, phase=tau/16, rough=.006, tile=1.1)
        for z in (.298,2.426):
            blocco(m,"BronzoScuro",(x,-.195,z),(.311,.364,.053))
        blocco(m,"Sabbia",(x,-.206,2.635),(.361,.415,.105))
        blocco(m,"Serena",(x,-.135,4.087),(.256,.24,2.825))
    for j in range(15):
        # Conci a cuneo, con chiave di volta collegata al tirante del soffitto.
        a = tau*j/30 + .006
        b = tau*(j+1)/30 - .006
        cle = j == 7
        r = 1.914
        arco(m,"Sabbia" if j%4 else "Serena",(0,-.171,2.68),(0,-1,0),
             r,a,b,(.247 if cle else .158,.243 if cle else .154),2,8,False)
    arco(m,"BronzoScuro",(0,-.313,2.68),(0,-1,0),1.762,0.,tau/2,.037,28,5)
    blocco(m,"Serena",(0,-.138,5.27),(4.30,.262,.44))
    blocco(m,"Sabbia",(0,-.174,5.036),(4.31,.327,.113))
    blocco(m,"Serena",(0,-.116,.156),(4.282,.219,.311))
    blocco(m,"Sabbia",(0,-.151,.327),(4.283,.271,.077))
    # Il drappo bordeaux termina a punta, diviso nei tre lembi della cenere.
    for i in range(-4,5):
        h = 2.45-.84*abs(i/5)
        x = i*.171
        y = -.141-.037*cos(i*tau/3)
        trave(m,"Veste",(x,y,4.025),(x,y-.03,4.025-h),.19,.079,Y,.011)
        trave(m,"Ottone",(x-.086,y-.076,4.025-h+.027),(x+.086,y-.076,4.025-h+.027),.018,.034)
    trave(m,"BronzoScuro",(-.98,-.153,4.05),(.98,-.153,4.05),.136,.096)
    for s in (-1,1):
        m.tube("BronzoScuro",[(s*.903,-.22,4.053),(s*.903,.012,4.053)],.062,8)
    m.tube("BronzoScuro",[(0.,-.172,3.126),(0.,-.258,3.126)],.106,9)
    sole(m,(0,-.258,3.126),.458)
    return m


def fornace():
    m = Stone("CustodiaFornace")
    # I conci in aggetto lasciano una nicchia profonda oltre il cancello.
    blocco(m,"Serena",(0,.756,.17),(5.14,3.251,.34),.043)
    blocco(m,"Sabbia",(0,.78,.39),(4.87,3.12,.17),.034)
    blocco(m,"Serena",(0,1.925,2.88),(4.73,.887,5.19))
    blocco(m,"Carbone",(0,1.427,1.92),(3.36,.213,3.34))
    for s in (-1,1):
        x = s*1.954
        for i in range(6):
            blocco(m,"Serena" if i%2 else "Sabbia",(x,.651,.646+.391*i),
                   (.92+(i%2)*.07,2.573,.378),.024)
        for i in range(6):
            z = 2.814+.479*i
            blocco(m,"Serena",(s*2.186,.773,z),(.373,2.56,.459),.016)
        m.form("BronzoScuro",[(x,-.663,z,r,r) for z,r in
                 ((.45,.249),(.66,.213),(.75,.146),(2.35,.146),(2.47,.219),(2.615,.23))],
                 n=10,rough=.009, tile=.92)
        for z in (.745,1.59,2.333):
            anello(m,"Ottone",(x,-.663,z),Z,.161,.027,14)
    for j in range(13):
        a = tau*j/26+.006
        b = tau*(j+1)/26-.006
        arco(m,("Serena","Sabbia","Sabbia")[j%3],(0,.558,2.566),(0,-1,0),
             1.802,a,b,(1.177,.288 if j!=6 else .353),2,8,False)
    arco(m,"BronzoScuro",(0,-.643,2.566),(0,-1,0),1.498,0.,tau/2,.067,38,7)
    arco(m,"Ottone",(0,-.66,2.566),(0,-1,0),1.718,0.,tau/2,.032,38,7)
    for i in range(3):
        blocco(m,"Serena",(0,.716,4.733+i*.283),(4.755,2.553,.27))
    for x in (-1.14,1.14):
        blocco(m,"Sabbia",(x,.704,4.194),(2.21,2.452,.75))
    # Grata di ferro. La luce di 14 cm fra le sbarre lascia intravedere il gesto.
    for j in range(-7,8):
        x = j*.203
        top = 2.566+(1.54**2-x*x)**.5
        m.tube("Carbone",[(x,-.536,.398),(x,-.536,top)],.032,7,rough=.013)
        for z in (1.019,2.337):
            m.tube("BronzoScuro",[(x,-.566,z),(x,-.616,z)],.034,6,rough=0.)
    for z in (.635,1.019,2.337):
        trave(m,"BronzoScuro",(-1.628,-.542,z),(1.628,-.542,z),.086,.096)
    m.tube("BronzoScuro",[(0,-.566,2.994),(0,-.689,2.994)],.592,28,rough=.016)
    sole(m,(0,-.709,2.994),.47)
    # Il taglio, le due scanalature e il contrappeso della serranda.
    trave(m,"Carbone",(-2.446,-.613,5.092),(2.446,-.613,5.092),.185,.186)
    for x in (-1.793,1.793):
        m.tube("BronzoScuro",[(x,-.61,4.89),(x,-.61,5.316)],.18,10)
        anello(m,"Ottone",(x,-.636,5.105),Y,.202,.028,16)
    # Un solo grigio, incappucciato e vestito. Il polso resta legato
    # alla sagoma anche quando il giocatore spegne la fornace.
    m.form("Carbone",[(.341,y,z,w,d) for z,y,w,d in (
        (.41,.332,.451,.325),(.502,.264,.478,.281),(.664,.269,.36,.241),
        (.88,.203,.32,.196),(1.205,.122,.358,.212),(1.308,.115,.311,.176),
        (1.378,.131,.148,.096))],12,rough=.048,tile=.61)
    m.form("Carbone",[(.31,y,z,w,d) for z,y,w,d in (
        (1.279,.104,.127,.106),(1.355,.045,.201,.172),(1.608,-.016,.171,.189),
        (1.699,-.043,.125,.164),(1.727,-.067,.049,.067))],12,tile=.53)
    # La piega del cappuccio rimane chiusa, nessuna ferita visibile.
    m.form("Basalto",[(.309,-.159,z,w,d) for z,w,d in
           ((1.342,.078,.061),(1.507,.149,.112),(1.6,.096,.073))],11)
    m.tube("Carbone",[(.597,.101,1.237),(.661,.02,1.163),(.698,-.037,.947),
                       (.591,-.216,1.081),(.53,-.282,1.223)],
           [.133,.124,.108,.089,.073],10)
    m.tube("Basalto",[(.538,-.267,1.211),(.519,-.297,1.283),(.509,-.337,1.35)],
           [(.068,.073),(.041,.045),(.041,.045)],9)
    m.bulb("Basalto",(.509,-.354,1.402),(.067,.04,.083),11,6)
    m.tube("Basalto",[(.549,-.355,1.37),(.592,-.377,1.398),(.617,-.407,1.438)],
           [.026,.02,.014],8)
    return m


def braci():
    m = Stone("CustodiaBraci")
    rng = random.Random(33171)
    blocco(m,"Tizzone",(0,1.198,1.55),(3.026,.061,2.254))
    m.tube("Tizzone",[(0,1.19,2.458),(0,1.235,2.458)],1.46,30,rough=.004)
    for i in range(53):
        x,y = rng.uniform(-1.351,1.351),rng.uniform(-.255,1.067)
        r,h = rng.uniform(.099,.222),rng.uniform(.09,.225)
        m.bulb("Miele" if i%4==0 else "Tizzone",(x,y,.508),(r,r*.83,h),6,3,rough=.16)
    for j in range(-6,7):
        x = .217*j
        y = rng.uniform(.43,.727)
        h = rng.uniform(1.05,2.40)
        dx = rng.uniform(-.155,.155)
        m.tube("Miele",[(x,y,.47),(x+dx,y,h*.36+.44),(x-dx,y,h*.68+.489),(x+dx,y,h+.46)],
               [.216,.163,.077,.009],6,rough=.17)
    return m


def dita():
    # Il perno coincide con la base delle quattro dita. Pollice e palmo
    # sono solidali alla sagoma, così rimangono in sede anche a fuoco spento.
    m = Stone("CustodiaDita")
    for i in range(4):
        x = (1.44-i)*.032
        h = (.091,.125,.11,.08)[i]
        m.tube("Basalto",[(x,0.,0.),(x*1.23,-.007,h*.48),(x*1.31,-.051,h-.016),
                           (x*1.271,-.068,h-.035)],[.016,.015,.013,.008],7)
    return m


def numero(m, num, centro):
    # Le cifre sono piccole lamine d'ottone ribattute sulla piastra. Si leggono
    # lungo la fila anche con il limite di risoluzione della prova leggera.
    x,y,z = centro
    blocco(m,"BronzoScuro",(x,y,z),(.197,.026,.128),.009)
    blocco(m,"Carbone",(x,y-.014,z),(.181,.008,.113))
    # Tratto irregolare a bulino al posto di segmenti da indicatore moderno.
    alfabeti = {
        "0": [(.5,.02),(.18,.083),(.07,.31),(.06,.704),(.198,.889),(.54,.984),
              (.847,.886),(.956,.612),(.91,.269),(.773,.094),(.462,.02)],
        "1": [(.061,.747),(.59,.976),(.477,.074),(.073,.057),(.926,.061)],
        "2": [(.05,.722),(.154,.88),(.411,.97),(.782,.917),(.921,.799),
              (.821,.627),(.071,.058),(.832,.082),(.978,.209)],
        "3": [(.035,.81),(.251,.971),(.951,.932),(.326,.599),(.714,.549),
              (.943,.417),(.814,.177),(.5,.041),(.18,.026),(.008,.111)],
        "6": [(.901,.98),(.406,.821),(.111,.576),(.064,.285),(.186,.106),
              (.514,.031),(.822,.101),(.941,.246),(.866,.462),(.617,.559),(.209,.521),(.077,.38)],
        "7": [(.024,.787),(.113,.956),(.951,.946),(.286,.048)],
        "8": [(.858,.096),(.559,.027),(.279,.065),(.132,.162),(.069,.283),
              (.836,.724),(.816,.878),(.536,.978),(.174,.909),(.053,.791),(.112,.664),
              (.885,.324),(.932,.202),(.839,.092)],
        "9": [(.102,.039),(.562,.208),(.849,.411),(.956,.672),(.792,.901),
              (.494,.976),(.19,.872),(.068,.717),(.169,.555),(.442,.486),(.807,.526),(.941,.687)],
    }
    for i,c in enumerate(str(num)):
        tratto = [(x+(i-1)*.056+(dx-.5)*.043,y-.019,z+(dz-.5)*.084) for dx,dz in alfabeti[c]]
        m.tube("Ottone",tratto,.0044,5,rough=.053,axis=Y)
    for k in (-1,1):
        m.tube("Ottone",[(x+.074*k,y,z+.055),(x+.074*k,y-.023,z+.055)],.0078,6)


def grigio(indice, biglietto):
    m = Stone("Grigio")
    # Sei persone si sono fermate durante gesti quotidiani. Calzature, mantelli
    # e volto hanno la stessa grana di salgemma. Solo le tavolette sono di metallo.
    pesante = indice in (0,3,5)
    curva = (.012,.066,.094,.023,.052,.041)[indice]
    spalle = .251 if pesante else .217
    for s in (-1,1):
        x = .117*s
        y = .042*sin(indice*2)*s
        m.form("Grigio",[(x,y+cy,h,.083,d) for cy,h,d in
                          ((-.056,0.,.159),(-.056,.058,.162),(.004,.139,.097),(.0,.413,.104))],n=8,sharp=.67)
    m.form("Grigio",[(0.,cy,z,a,b) for z,cy,a,b in (
        (.128,0.,.259,.202),(.253,.021,.262,.186),(.731,.009,.202,.149),
        (.904,.008,.179,.137),(1.078,0.,.169,.138),(1.324,-curva*.6,spalle,.163),
        (1.439,-curva,spalle*.98,.136),(1.498,-curva,.102,.107))],12,rough=.048,tile=.89)
    for k in range(-3,4):
        t = k*.347
        x,y = sin(t),-cos(t)
        m.tube("Grigio",[(x*.242,y*.186,.146),(x*.227-.022,y*.169,.45),
                         (x*.187,y*.143,.803),(x*.168,y*.129,1.043)],
               [(.036,.039),(.04,.045),(.032,.024),(.014,.019)],5,axis=X)
    m.form("Tufo",[(0.,0.,z,a,b) for z,a,b in ((1.012,.194,.156),(1.073,.203,.151))],12)
    # Braccia piegate, con i pollici appoggiati alla stoffa della cintura.
    for s in (-1,1):
        m.bulb('Grigio',(s*(spalle-.045),-curva,1.361),(.12,.115,.121),9,5)
        codo = ((spalle+.024)*s,-curva-.026,1.101+.028*s)
        mano = (.075*s,-.203-curva,1.00+.038*s+.042*cos(indice))
        m.tube("Grigio",[(s*(spalle-.053),-curva,1.376),((spalle+.016)*s,-curva,1.276),codo,
                         spot(codo,mano,.61),mano],[.089,.099,.085,.081,.065],8)
        m.tube("Tufo",[mano,add(mano,(-.05*s,-.025,-.024)),add(mano,(-.102*s,-.036,-.006))],
               [(.044,.045),(.054,.027),(.035,.015)],8,axis=Z)
        m.tube("Tufo",[add(mano,(0,0,.033)),add(mano,(-.04*s,-.048,.041)),
                       add(mano,(-.058*s,-.055,.019))],[.017,.013,.008],5)
    # Pieghe del bavero, cordone visibile fino alla nuca e due maniche
    # con orlo ripiegato. La sagoma rimane leggibile anche a lume di candela.
    for s in (-1,1):
        m.tube("Grigio",[(s*(spalle-.033),-curva+.014,1.425),(s*.14,-curva-.091,1.446),
                          (s*.051,-curva-.173,1.37),(0,-curva-.171,1.362)],
               [.064,.049,.034,.026],8)
    m.tube("Grigio",[(0,-curva,1.392),(0,-curva-.011,1.623)],.086,10)
    testa = Stone("Volto")
    testa.form("Tufo",[(0.,dy,z,a,b) for z,dy,a,b in (
                   (0.,-.056,.035,.043),(.022,-.042,.065,.074),(.076,-.023,.086,.099),
                   (.124,-.01,.094,.106),(.185,-.003,.094,.099),(.228,0.,.079,.088),
                   (.251,0.,.044,.053))],12,sharp=.88,rough=.014,tile=.65)
    # Arcate sopraccigliari, palpebre e setto nasale appena sbozzati.
    for s in (-1,1):
        testa.bulb("Tufo",(s*.093,-.012,.113),(.017,.024,.038),6,4)
        testa.tube("Grigio",[(.012*s,-.118,.128),(.038*s,-.113,.129),(.069*s,-.089,.119)],
                    [.004,.006,.003],5,rough=0.)
        testa.tube("Tufo",[(.011*s,-.111,.143),(.039*s,-.106,.151),(.076*s,-.069,.138)],
                    [.014,.014,.009],6)
    testa.form("Tufo",[(0.,-.123,.069,.009,.008),(0.,-.128,.084,.021,.019),
                        (0.,-.112,.143,.009,.01)],7)
    testa.tube("Grigio",[(-.024,-.114,.049),(0.,-.121,.051),(.024,-.114,.049)],
               [.003,.004,.003],5)
    if indice != 3:
        # Il bordo di ogni cappuccio segue l'ovale senza coprire lo sguardo.
        testa.form("Grigio",[(0.,dy,z,a,b) for z,dy,a,b in (
            (.004,.067,.102,.048),(.146,.051,.108,.096),(.197,.015,.11,.119),
            (.246,.004,.096,.11),(.277,.036,.043,.063))],10,rough=.024)
        for s in (-1,1):
            testa.tube("Grigio",[(s*.067,-.062,.232),(s*.093,-.061,.132),
                                 (s*.101,-.04,.054),(s*.114,.0,-.054)],
                       [.033,.021,.031,.048],6)
    if indice in (0,5):
        testa.tube("Grigio",[(0.,-.052,.061),(0.,-.077,.008),(0.,-.096,-.071)],
                   [(.076,.056),(.056,.05),(.027,.018)],8,axis=X)
    inclinazione = (.157,.314,.273,.115,.187,.041)[indice]
    def piega(q):
        return q[0], q[1]*cos(inclinazione)-q[2]*sin(inclinazione), q[1]*sin(inclinazione)+q[2]*cos(inclinazione)
    for vs,ns,_,_ in testa.parts.values():
        vs[:] = [piega(v) for v in vs]
        ns[:] = [piega(n) for n in ns]
    ingloba(m,girato(testa,(0.,-curva-.026,1.515),(.16,-.054,.05,-.27,.14,-.121)[indice]))
    for s in (-1,1):
        m.tube("BronzoScuro",[(s*.092,.011-curva,1.514),(s*.137,-.078-curva,1.501),
                              (s*.129,-.143-curva,1.452),(s*.103,-.187-curva,1.386),
                              (s*.068,-.204-curva,1.303)],.0064,6)
    numero(m,biglietto,(0.,-.201-curva,1.255))
    return m


def fila():
    m = Stone("CustodiaFila")
    for j in range(6):
        persona = grigio(j,226+j)
        h = (1.06,.964,.923,1.,.945,1.035)[j]
        angolo = (.084,.063,-.133,.067,-.058,-.126)[j]
        ingloba(m,girato(persona,((j-2.5)*1.038,.052*cos(2*j),0.),angolo,(h,h,h)))
    return m


def banco(m, larg, prof, h):
    # Grembiali fra i cavalletti. Perni di bronzo ribattuti a vista.
    for s in (-1,1):
        x = s*(larg/2-.157)
        for d in (-1,1):
            trave(m,"QuerciaFumo",(x,d*(prof/2-.087),0.),(x,d*(prof/2-.21),h-.059),
                  .102,.134,X,.016)
        trave(m,"QuerciaFumo",(x,-prof*.444,.191),(x,prof*.444,.191),.106,.088)
        trave(m,"QuerciaFumo",(x,-prof*.453,h-.151),(x,prof*.453,h-.151),.139,.125)
    trave(m,"QuerciaFumo",(-larg*.488,0.,.213),(larg*.488,0.,.213),.139,.138)
    for i in range(5):
        y = (i-2)*prof/5
        trave(m,"QuerciaFumo",(-larg/2,y,h-.05),(larg/2,y,h-.05),prof/5-.004,.10)
    for d in (-1,1):
        trave(m,"BronzoScuro",(-larg/2,d*(prof*.5-.014),h-.059),
              (larg/2,d*(prof*.5-.014),h-.059),.044,.062)
        for s in (-1,1):
            m.tube("Ottone",[(s*(larg/2-.153),d*(prof*.5-.022),h-.059),
                              (s*(larg/2-.153),d*(prof*.5+.023),h-.059)],.022,7)


def registro():
    m = Stone("CustodiaRegistro")
    banco(m,2.38,1.19,.991)
    # Due pagine aperte a un leggero angolo, con costa centrale e due nastri
    # che interrompono l'elenco in corrispondenza delle righe decisive.
    rng = random.Random(226)
    for s in (-1,1):
        for k,mat in enumerate(("Ceralacca","Trama","Cera")):
            z = 1.021+.042*k
            trave(m,mat,(.005*s,-.052,z),((.61-.021*k)*s,-.052,z+.074),
                  .85-.031*k,(.046,.058,.032)[k],smusso=.009)
        for j in range(14):
            y = .277-j*.046
            for x1,x2 in ((.09,.151),(.194,.273+rng.random()*.103),(.406,.504+rng.random()*.012)):
                trave(m,"Carbone" if j!=(7 if s>0 else 4) else "Ceralacca",
                      (s*x1,y,1.123+x1*.131),(s*x2,y-.001,1.123+x2*.131),.009,.004)
        # Due bindelle, uno degli angoli del segnalibro ricade verso il giocatore.
        x = s*.163
        trave(m,"Ceralacca",(x,.364,1.146),(x,-.593,1.146),.025,.007)
        trave(m,"Ceralacca",(x,-.593,1.146),(x,-.672,.937),.025,.007)
        m.tube("Ottone",[(x,-.681,.938),(x,-.693,.938)],.033,9)
        for y in (-.358,.238):
            m.tube("Ottone",[(s*.579,y,1.075),(s*.579,y,1.151)],.032,8)
    m.tube("BronzoScuro",[(0.,-.476,1.056),(0.,.383,1.056)],.056,10)
    # Calamaio, penna, candeliere basso e sigillo dell'ufficio.
    m.form("Peltro",[(.852,.177,z,r,r) for z,r in
           ((.99,.1),(1.08,.104),(1.152,.065),(1.171,.051),(1.19,.077))],12)
    m.tube("Carbone",[(.852,.177,1.193),(.852,.177,1.196)],.058,10)
    p,q = (.852,.177,1.167),(1.107,.369,1.639)
    m.tube("Trama",[p,q],[.007,.003],5)
    m.tube("Grigio",[spot(p,q,k) for k in (.24,.48,.816,1.)],
           [(.025,.002),(.062,.005),(.047,.003),(.004,.001)],6)
    m.tube("Ceralacca",[(.868,-.224,.989),(.868,-.224,1.021)],.101,12,rough=.047)
    m.tube("Ottone",[(.868,-.224,1.023),(.868,-.224,1.093),(.868,-.224,1.173)],
           [.077,.016,.047],9)
    candela(m,(-.88,.261,.994),.378)
    candela(m,(-.717,.094,.994),.228)
    return m


def candela(m,p,h):
    m.tube("BronzoScuro",[p,add(p,(0,0,.034))],.098,10)
    q = add(p,(0.,0.,h))
    m.tube("Cera",[add(p,(0,0,.02)),add(q,(0,0,-.02)),q],[.052,.05,.043],9)
    m.tube("Carbone",[q,add(q,(.004,.003,.035))],.005,5)
    m.tube("Miele",[add(q,(.002,.003,.017)),add(q,(0.,0.,.049)),add(q,(.016,0.,.111))],
           [.008,.022,.003],7)



def macine():
    m = Stone("CustodiaMacine")
    m.form("Serena",[(0,0,z,r,r) for z,r in
           ((0.,1.161),(.139,1.161),(.228,1.012),(.574,1.012),(.678,1.095),(.779,1.095))],
           n=26,rough=.008,tile=1.05)
    m.form("Sabbia",[(0,0,z,r,r) for z,r in
           ((.782,.934),(.841,.952),(1.058,.946),(1.111,.896))],n=24,rough=.016,tile=.919)
    anello(m,"Peltro",(0,0,.511),Z,1.023,(.052,.036),28)
    anello(m,"Peltro",(0,0,.916),Z,.959,(.038,.039),28)
    for k in range(13):
        a = tau*k/13
        path = [(r*cos(a+b),r*sin(a+b),1.107) for b,r in ((0.,.236),(.09,.586),(.262,.859))]
        m.tube("Serena",path,.011,4,rough=.001)
    for s in (-1,1):
        blocco(m,"QuerciaFumo",(s*1.351,0.,1.162),(.209,.267,2.324),.017)
        blocco(m,"Peltro",(s*1.351,0.,.316),(.245,.311,.172))
        blocco(m,"Peltro",(s*1.351,0.,2.105),(.242,.311,.096))
        m.tube("BronzoScuro",[(s*1.351,-.232,2.196),(s*1.351,.232,2.196)],.076,9)
    trave(m,"QuerciaFumo",(-1.59,0,2.283),(1.59,0,2.283),.311,.201)
    m.tube("Peltro",[(0.,0.,1.066),(0.,0.,2.502)],.109,12)
    m.form("QuerciaFumo",[(0.,0.,z,r,r) for z,r in
           ((1.205,.162),(1.511,.204),(2.061,.61))],n=8,sharp=.414,phase=tau/16,rough=.009)
    m.form("Carbone",[(0.,0.,z,r,r) for z,r in ((2.046,.561),(2.065,.552))],n=8,sharp=.414,phase=tau/16)
    trave(m,"QuerciaFumo",(.051,.031,1.144),(-.935,-.925,1.172),.12,.107)
    m.tube("Peltro",[(-.921,-.914,1.164),(-.921,-.914,1.568)],.053,9)
    blocco(m,"QuerciaFumo",(0,-1.202,.294),(.43,.69,.132))
    trave(m,"QuerciaFumo",(0.,-1.026,.689),(0.,-1.619,.34),.399,.051)
    for s in (-1,1):
        trave(m,"QuerciaFumo",(s*.18,-1.026,.726),(s*.18,-1.619,.377),.041,.087)
    m.bulb("Sale",(0,-1.568,.128),(.593,.378,.166),14,5,rough=.099)
    for k in range(11):
        m.bulb("Sale",(.127*sin(k*1.9),-1.067-.046*k,.704-.027*k),(.04,.06,.021),6,3)
    return m


def sacchi():
    m = Stone("CustodiaSacchi")
    rng = random.Random(3861)
    for j in range(6):
        x = .638*(j%3-1)
        y = .569*(j//3-.5)
        h = (.616,.483,.584,.773,.855,.711)[j]
        dx = rng.uniform(-.119,.119)
        m.form("Trama",[(x+dx*t*t,y,t*h,a,b) for t,a,b in (
            (0.,.248,.19),(.113,.278,.215),(.36,.304,.246),(.634,.289,.241),
            (.819,.206,.198),(.92,.08,.063),(1.,.112,.083))],n=10,rough=.079,tile=.397)
        anello(m,"QuerciaFumo",(x+.84*dx,y,.918*h),Z,.081,.017,10,5)
        m.tube("Trama",[(x+dx,y-.067,h*.926),(x+dx+.02,y-.176,h*.856),
                       (x+dx-.056,y-.238,h*.6)],.009,5)
        m.tube("Ceralacca",[(x,y-.191,h*.571),(x,y-.265,h*.571)],.064,8)
    for i in range(12):
        x,y = (i%6-2.5)*.291,(i//6)*.28-1.11
        dx = rng.uniform(-.049,.049)
        m.form("Cera",[(x,y,0.,.104,.094),(x+.012,y,.102,.127,.109),
                       (x+dx,y,.184,.076,.067),(x+dx,y,.21,.032,.031),
                       (x+dx+.018,y,.273,.06,.052)],n=7,rough=.072,tile=.273)
        anello(m,"Ceralacca",(x+dx,y,.21),Z,.034,.009,9,4)
    return m


def ceri():
    m = Stone("CustodiaCeri")
    banco(m,2.734,1.132,.859)
    for fila in range(2):
        for j in range(7):
            x = (j-3)*.298
            y = -.176+fila*.443
            r = .083 if fila else .056
            h = (.38+.043*((3*j+fila)%4))*(1. if fila else .725)
            z = .861+h
            m.tube("BronzoScuro",[(x,y,.853),(x,y,.917),(x,y,z)],
                   [r*1.569,r*1.22,r*1.23],10)
            anello(m,"Ottone",(x,y,z-.013),Z,r*1.219,.009,11,5)
            top = z+.008+(.242 if j in (0,1,5) and fila else .019)
            m.tube("Cera",[(x,y,z-.019),(x,y,top)],r,10,rough=.018,tile=.512)
            m.tube("Carbone",[(x,y,top),(x+.004,y-.022,top+.036)],.0046,5)
            if (j+fila)%3==0:
                m.tube("Cera",[(x,y-r,z+.012),(x,y-r*1.247,z),
                                (x-.012,y-r*1.283,z-.072),(x-.013,y-r*1.276,z-.117)],
                       [.023,.021,.009,.014],6)
    for j in range(4):
        x = .513*(j-1.5)
        m.tube("Cera",[(x-.191,-.413,.903),(x+.189,-.413,.903)],.044,10)
    for s in (-1,1):
        blocco(m,"QuerciaFumo",(s*1.252,.344,1.463),(.113,.118,1.466))
    trave(m,"QuerciaFumo",(-1.349,.344,2.152),(1.349,.344,2.152),.143,.127)
    for j in range(9):
        x = .218*(j-4)
        h = .217+.039*(j%3)
        m.tube("Trama",[(x,.266,2.18),(x,.219,2.051)],.005,5)
        m.tube("Cera",[(x,.219,2.051),(x+.006,.208,2.031-h)],[.034,.046],8)
    return m


def veglia():
    m = Stone("CustodiaVeglia")
    # Rosone sospeso. Quattro catene sostengono una corona a sette candele.
    for k in range(4):
        ang = tau*k/4
        x,y = cos(ang),sin(ang)
        m.tube("BronzoScuro",[(x*.051,y*.051,0.),(x*.115,y*.115,-.289),(x*.763,y*.763,-1.633)],.018,6)
    for r,sp,z in ((.167,.051,-.071),(.174,.031,-.287),(.771,.047,-1.611),(.779,.034,-1.761)):
        anello(m,"BronzoScuro",(0.,0.,z),Z,r,sp,28,6)
    for k in range(7):
        a = tau*k/7
        x,y = .771*cos(a),.771*sin(a)
        candela(m,(x,y,-1.592),.167+.037*(k%3))
        m.tube("Ottone",[(x,y,-1.557),(x,y,-1.801),(x,y,-1.953)],[.034,.043,.004],6)
    return m


FABBRICA = (fornace, braci, dita, fila, registro, macine, sacchi, ceri, arcata, veglia)


def costruisci(radice):
    radice = Path(radice) / "OggettiDungeon" / "Cenere"
    radice.mkdir(exist_ok=True, parents=True)
    grana = grain(256)
    for crea in FABBRICA:
        m = crea()
        dati = m.export(grana)
        file = radice/(m.name+".glb")
        if file.exists():
            if file.read_bytes()!=dati:
                raise FileExistsError("Cartella non vuota con asset diversi. Scegline una nuova.")
        else:
            with file.open("xb") as flusso:
                flusso.write(dati)
        punti = [(x,y,z) for vs,_,_,_ in m.parts.values() for x,y,z in vs]
        limiti = [[round(op(a)*100,1) for a in zip(*punti)] for op in (min,max)]
        print(m.name, sum(len(f)//3 for _,_,_,f in m.parts.values()), limiti, sha256(dati).hexdigest())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("radice", type=Path)
    costruisci(cli.parse_args().radice)
