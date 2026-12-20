"""Refettorio dei monaci. Un corredo in pietra di sale e un focolare spento.

Metri, Z verticale. Asse lungo delle tavole X. Il fuoco è una nicchia
scura su una parete piana. Il fronte è rivolto a -Y, il retro è a +Y.
"""
import argparse
from hashlib import sha256
from math import cos, sin, tau, pi
from pathlib import Path
import random

from varn_pietra import Stone, add, grain, X, Y, Z
from custodia_cenere import arco, anello, trave, blocco


def lastra(m,materiale,x,y,z,l,p,h,angolo=.046,taglio=.0):
    """Una lastra smussata con una sbrecciatura nell'angolo vicino."""
    a,b=l*.5,p*.5
    k=min(angolo,a*.5,b*.5)
    e=min(h*.21,k*.57)
    rings=[]
    for i,(quota,stacco) in enumerate(((z,e),(z+e,0.),(z+h-e,0.),(z+h,e))):
        u,v=a-stacco,b-stacco
        t=taglio*(.84 if i<2 else 1.)
        punti=[(-u+k,-v),(u-k-t*.6,-v),(u-t*.33,-v+k+t*.27),(u,-v+2*k+t),
               (u,v-k),(u-k,v),(-u+k,v),(-u,v-k),(-u,-v+k)]
        rings.append([(x+a0,y+b0,quota) for a0,b0 in punti])
    m._surface(materiale,rings,[0,e,h-e,h],.79,faceted=True)


def gira(m,materiale,p,profilo,n=12):
    """Profilo esterno ed interno continuo di una ciotola, in ordine di tornitura."""
    rings=[]
    for r,z in profilo:
        rings.append([add(p,(r*cos(tau*j/n),r*sin(tau*j/n),z)) for j in range(n)])
    m._surface(materiale,rings,[i*.044 for i in range(len(rings))],.46)


def ciotola(m,x,y,girata=False):
    profilo=[(.071,-.001),(.076,.011),(.146,.060),(.147,.078),(.134,.078),
             (.131,.065),(.066,.019)]
    if girata:
        profilo=[(r,.077-z) for r,z in reversed(profilo)]
    gira(m,"Verderame",(x,y,.85),profilo)
    if not girata:
        m.bulb("Sale",(x+.012,y,.871),(.070,.074,.022),8,3,rough=.15,tile=.22)


def mensa():
    m=Stone("RefettorioMensa")
    # Due cavalletti a libro con suola svasata, rinforzi e crociera.
    for x in (-1.63,1.63):
        lastra(m,"Basalto",x,0,-.076,.55,1.38,.214,.057)
        lastra(m,"Serena",x,0,.113,.458,1.196,.092)
        for side in (-1,1):
            y=side*.284
            trave(m,"Basalto",(x,y,.17),(x,y*.68,.55),.244,.31,X,.024,.79)
            trave(m,"Serena",(x,y*.68,.51),(x,y*1.35,.69),.23,.29,X,.04,1.24)
        lastra(m,"Basalto",x,0,.634,.50,1.036,.084)
        # Panche tenute da due mensole di quercia.
        for side in (-1,1):
            trave(m,"QuerciaFumo",(x,side*.228,.188),(x,side*.604,.405),
                  .173,.193,X,.018,.90)
            m.tube("Ottone",[(x,side*.52,.405),(x,side*.707,.405)],.045,9,axis=Z,rough=0.)
    trave(m,"QuerciaFumo",(-1.72,0,.355),(1.72,0,.355),.191,.206,Z,.016)
    lastra(m,"Basalto",0,0,.686,4.46,.884,.091,.07)
    lastra(m,"Serena",0,0,.738,4.78,.99,.112,.061,.14)
    for side in (-1,1):
        lastra(m,"QuerciaFumo",0,side*.613,.404,4.09,.272,.08,.037,.057)
        for x in (-1.63,1.63):
            m.tube("Ottone",[(x,side*.611,.472),(x,side*.611,.487)],.021,8,rough=0.)
    # Un panno consumato scende dalla testata corta, con due fili d'ottone.
    trave(m,"Verderame",(-2.405,0,.851),(-.901,0,.851),.419,.015,Z,.006)
    trave(m,"Verderame",(-2.399,0,.853),(-2.399,0,.407),.417,.014,X,.006,.93)
    for y in (-.173,.173):
        trave(m,"Ottone",(-2.409,y,.86),(-.907,y,.86),.013,.003,Z,.001)
        trave(m,"Ottone",(-2.406,y,.856),(-2.406,y*.93,.448),.014,.003,X,.001)
    for j in range(9):
        y=(j-4)*.042
        trave(m,"Verderame",(-2.399,y,.419),(-2.41,y+.004,.33-(j%3)*.016),.021,.009,X,.002,.62)
    # Rosetta cucita sulla testata, con il settimo raggio verso l'alto.
    anello(m,"Ottone",(-2.406,0,.645),(-1,0,0),.098,.0042,21,4)
    for k in range(7):
        a=tau*(.25+k/7)
        trave(m,"Ottone",(-2.406,.024*cos(a),.645+.024*sin(a)),
              (-2.406,.082*cos(a),.645+.082*sin(a)),.023,.005,X,.001,.21)
    m.bulb("Sale",(-2.411,0,.645),(.009,.028,.028),9,3)
    for k,x in enumerate((-1.82,-.63,.65,1.68)):
        for side in (-1,1):
            if k==1 and side==1: continue
            ciotola(m,x+side*.073,side*.316,k==3 and side==-1)
    # Una sola posata rimasta, con il manico di osso screziato.
    m.bulb("Ottone",(-.467,-.142,.86),(.053,.038,.012),9,3,rough=.016)
    trave(m,"Ottone",(-.431,-.148,.861),(-.236,-.199,.862),.017,.014,Z,.005,1.3)
    trave(m,"Sabbia",(-.324,-.177,.862),(-.168,-.217,.863),.029,.022,Z,.006,1.23)
    # La brocca si appoggia sull'angolo di stoffa. Il manico torna al collo.
    p=(-1.281,.008,.858)
    gira(m,"Verderame",p,[(.098,0),(.106,.022),(.143,.075),(.148,.185),
         (.072,.293),(.066,.373),(.078,.39),(.072,.406),(.056,.402),(.048,.36),(.056,.308)],14)
    anello(m,"Ottone",add(p,(0,0,.281)),Z,.077,.010,14,5)
    m.tube("Verderame",[add(p,q) for q in [(-.128,0,.14),(-.217,0,.178),
           (-.231,0,.283),(-.176,0,.329),(-.056,0,.321)]],.018,7,axis=Y,rough=.04)
    # Le sette focacce di pane salato sono secche. Nessun bottino fittizio.
    gira(m,"QuerciaFumo",(.181,.01,.85),[(.197,.0),(.265,.041),(.245,.061),(.19,.02)],12)
    for j in range(7):
        a=j*tau/6
        r=.148 if j<6 else 0.
        m.bulb("Sabbia",(.181+cos(a)*r,.01+sin(a)*r,.915),
               (.077,.075,.05),8,3,rough=.129,tile=.18)
    rng=random.Random(508)
    for j in range(9):
        m.bulb("Sale",(.88+rng.random()*.31,rng.random()*.175-.08,.851),
               (.013,.014,.006+rng.random()*.011),5,2,rough=.18,tile=.13)
    # Venatura di salgemma parallela al bordo, interrotta dove è scheggiato.
    for side in (-1,1):
        m.tube("Sale",[(-2.25+i*.27,side*.494,.794+rng.random()*.008) for i in range(17)],
               .006,4,axis=Z,rough=.081)
    # Un vecchio rattoppo a coda di rondine sul piano scheggiato.
    for i in range(2):
        x=2.11-.173*i
        y=-.259+.12*i
        trave(m,"Ottone",(x-.046,y-.032,.851),(x,y,.851),.043,.005,Z,.001,.39)
        trave(m,"Ottone",(x+.046,y+.032,.851),(x,y,.851),.043,.005,Z,.001,.39)
    m.tube("Basalto",[(2.275,-.469,.85),(2.21,-.345,.85),
           (2.119,-.274,.85),(2.06,-.164,.85),(1.975,-.177,.85),
           (1.882,-.077,.85),(1.729,.028,.85)],[.009,.008,.007,.006,.005,.004,.001],5,axis=Z)
    return m

def cuneo(m,mat,a,b,r0,r1,fronte):
    # Il portale è formato da conci distinti. La chiave emerge verso la sala.
    def punto(t,r,y):
        return r*cos(t),y,1.151+r*sin(t)
    segni=[(a,r0),(a,r1),(b,r1),(b,r0)]
    rings=[[punto(t,r,y) for t,r in segni] for y in (.145,fronte)]
    m._surface(mat,rings,[0,.145-fronte],.55,faceted=True)


def camino():
    m=Stone("RefettorioCamino")
    lastra(m,"Basalto",0,0,-.074,3.54,.764,.217,.045,.089)
    lastra(m,"Serena",0,0,.118,3.36,.727,.099)
    # Un fondo scuro chiude davvero l'arco. Niente braci o luce.
    blocco(m,"Basalto",(0,.233,1.305),(2.914,.207,2.38),.052)
    blocco(m,"Carbone",(0,.119,.697),(1.83,.086,1.094),.058)
    for k in range(9):
        x=(k-4)*.20
        h=max(0.,.94**2-x*x)**.5+.114
        blocco(m,"Carbone",(x,.112,1.145+h*.5),(.218,.091,h),.025)
    rng=random.Random(479)
    for sign in (-1,1):
        for i in range(4):
            w=.581+.035*rng.random()
            lastra(m,"Serena" if (i+sign)%3 else "Tufo",
                   sign*1.196,-.052,.215+.233*i,w,.545,.233,.025)
        for z in (.237,1.098):
            lastra(m,"Basalto",sign*1.186,-.037,z-.033,.697,.616,.112)
        blocco(m,"BronzoScuro",(sign*1.195,-.329,.674),(.125,.042,.797),.012)
        for z in (.37,.784,.97):
            m.tube("Ottone",[(sign*1.195,-.343,z),(sign*1.195,-.369,z)],.036,8,axis=X,rough=0.)
    for j in range(13):
        e=pi/13
        key=j==6
        cuneo(m,"Tufo" if key or j%3==0 else "Serena",j*e+.002,(j+1)*e-.002,
              .846 if key else .897,1.41 if key else 1.324,-.319 if key else -.283-rng.random()*.025)
    # I piccoli gradini stringono la cappa di pietra.
    for sign in (-1,1):
        for j in range(4):
            w=(.23,.32,.49,.827)[j]
            lastra(m,"Basalto",sign*(1.434-w*.5),.035,1.18+j*.284,w,.477,.282,.022)
    lastra(m,"Basalto",0,.032,2.321,2.861,.435,.194,.035)
    lastra(m,"Tufo",0,.017,2.49,3.21,.677,.139,.04,.064)
    lastra(m,"Serena",0,.04,2.6,2.964,.585,.121,.045)
    trave(m,"Basalto",(0,.09,2.68),(0,.09,3.258),2.72,.485,Y,.034,.567)
    lastra(m,"Serena",0,.085,3.204,1.764,.477,.127)
    # Cornice annerita e incrostazioni che scendono lungo la cappa.
    for x in (-1.09,-.827,.827,1.09):
        blocco(m,"Basalto",(x,-.317,2.565),(.109,.041,.108),.019)
        blocco(m,"Peltro",(x,-.345,2.568),(.054,.025,.054),.013)
    for k in range(5):
        x=-.451+k*.091
        soot=[(x,-.146,2.709)]
        for dz in (.081,.124,.181,.227+.073*sin(k*2)):
            soot.append((x+.087*dz+.023*sin(k*3.+dz*19.),-.14+.182*dz,2.709+dz))
        m.tube("Carbone",soot,[.026,.018,.014,.011,.003],5,axis=Y,rough=.14)
    # La rosetta in ottone riprende i sette raggi della Fiamma Vigile.
    center=(0,-.334,2.276)
    m.tube("BronzoScuro",[(0,-.272,2.276),(0,-.341,2.276)],.168,21,axis=X,rough=.008)
    anello(m,"Ottone",center,(0,-1,0),.159,.013,21,5)
    for k in range(7):
        a=tau*(.25+k/7)
        trave(m,"Ottone",(.025*cos(a),-.349,2.276+.025*sin(a)),
              (.139*cos(a),-.349,2.276+.139*sin(a)),.038,.017,Y,.004,.3)
    m.bulb("Sale",(0,-.359,2.276),(.051,.021,.051),9,3)
    # Il ferro del treppiede entra nei piedritti ai lati.
    m.tube("Peltro",[(-1.01,-.1,1.081),(-.60,-.1,1.135),(.59,-.1,1.123),(1.02,-.1,1.081)],
           .042,8,rough=.013)
    # La catena passa intorno alla sbarra, il manico si chiude sui due perni.
    for j in range(3):
        asse=Y if j%2==0 else X
        anello(m,"Peltro",(.147,-.093,1.124-j*.103),asse,.063,.012,10,5)
    arco(m,"Peltro",(.147,-.093,.611),(0,-1,0),.296,0.,pi,.014,17,6)
    p=(.147,-.093,.39)
    gira(m,"BronzoScuro",p,[(.119,.0),(.235,.069),(.27,.181),(.25,.235),(.277,.249),
         (.267,.268),(.235,.265),(.231,.231),(.253,.173),(.22,.077),(.112,.021)],16)
    anello(m,"Peltro",add(p,(0,0,.24)),Z,.260,.016,17,5)
    m.bulb("Carbone",add(p,(0,0,.054)),(.176,.144,.038),10,3,tile=.24)
    for sign in (-1,1):
        m.tube("Peltro",[add(p,(sign*.231,0,.216)),add(p,(sign*.307,0,.217))],.027,7,axis=Y)
    for j in range(7):
        x=-.695+j*.208
        trave(m,"Peltro",(x,-.334,.30),(x,.213,.308),.032,.04)
    trave(m,"Peltro",(-.778,-.279,.28),(.709,-.279,.28),.046,.043)
    for x in (-.68,.608):
        blocco(m,"Peltro",(x,-.279,.249),(.071,.061,.092))
    for j in range(18):
        x=rng.random()*1.558-.807
        y=rng.random()*.316-.278
        m.bulb("Carbone" if j%4 else "Tufo",(x,y,.247),(.051+.106*rng.random(),.073,.063),7,3,rough=.21)
    # Tronchi consumati e archetto di sale sul lato freddo.
    for p,q in [((-.823,-.21,.395),(-.222,-.023,.35)),
                ((-.847,-.128,.391),(-.491,-.25,.515)),
                ((.467,-.112,.349),(.772,-.201,.421))]:
        m.tube("Carbone",[p,q],[.081,.061],8,axis=Z,rough=.21,faceted=True)
    for j in range(6):
        x=.672+.099*j
        m.tube("Sale",[(x,-.252,2.62),(x-.012,-.266,2.511),(x+.011,-.273,2.423-.221*rng.random())],
               [.034,.026,.004],6,axis=Y,rough=.11,faceted=True)
    return m


FABBRICA=(mensa,camino)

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
