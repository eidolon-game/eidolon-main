"""Il Fondo. Il sale, la campana e le tracce lasciate intorno alla culla.

Coordinate metriche relative al centro del piano 101, Z verticale.
Le sagome di collisione e i personaggi sono esclusivamente del gioco.
"""
import argparse
from hashlib import sha256
from math import cos, sin, tau, pi, sqrt, tan
from pathlib import Path
import random

from varn_pietra import Stone, PALETTE, X, Y, Z, dot, add, sub, mul, cross, unit, length, grain
from custodia_cenere import arco, anello, trave, blocco, girato, ingloba


PALETTE.update({
    "Cristallo": ((.728,.769,.802),.06,.511,None),
    "Madre": ((.631,.659,.661),.051,.657,None),
    "Salamoia": ((.208,.314,.341),.09,.698,None),
    "Piombo": ((.085,.106,.125),.43,.507,None),
    "Luna": ((.38,.647,.78),.073,.364,(.263,.52,.716)),
    "Foglia": ((.578,.304,.094),.532,.406,None),
    "Tiepido": ((.934,.634,.245),.07,.371,(.789,.388,.092)),
    "Rubino": ((.178,.009,.012),.046,.461,None),
})


def raggio(r,a,z):
    return r*cos(a),r*sin(a),z


def faccia(m,mat,punti,lato,passo=3.0):
    """Faccia convessa orientata verso l'interno, UV nello spazio della pietra."""
    a,b,c=punti[:3]
    n=unit(cross(sub(b,a),sub(c,a)))
    if dot(n,lato)<0.:
        n=mul(n,-1.)
        punti=punti[:1]+punti[:0:-1]
    u=X if abs(n[2])>.998 else unit(cross(Z,n))
    v=cross(n,u)
    vs,ns,uv,ind=m.parts[mat]
    i=len(vs)
    for p in punti:
        vs.append(p)
        ns.append(n)
        uv.append((dot(p,u)/passo,dot(p,v)/passo))
    for j in range(1,len(punti)-1):
        ind.extend([i,i+j,i+j+1])


def anello_piatto(m,mat,origine,interno,esterno,z,n=112,da=0.,ampiezza=tau):
    for k in range(n):
        a,b=da+ampiezza*k/n,da+ampiezza*(k+1)/n
        quad=[add(origine,raggio(r,t,z)) for r,t in
              ((esterno,a),(esterno,b),(interno,b),(interno,a))]
        faccia(m,mat,quad if interno else quad[:3],Z)


def lastricato():
    m=Stone("FondoSale")
    caso=random.Random(101701)
    # Sotto le sottili fughe c'è altro sale. L'originale porta il peso.
    anello_piatto(m,"Salamoia",(0,0,0),0,28.82,.006)
    r=0.
    for i,(r2,n) in enumerate(((2.,7),(4.5,14),(7.5,21),(10.2,28),(13.,35),
                                (15.,42),(18.1,49),(21.,56),(24.,63),(26.3,70),(28.8,77))):
        inizio=pi/7*(i%2)+.041*sin(i*1.41)
        for k in range(n):
            off=.005/max(1.,r)
            a,b=inizio+tau*k/n+off,inizio+tau*(k+1)/n-off
            mat=caso.choice(("Sale","Cristallo","Sale","Madre","Cristallo"))
            if i==5: mat="Madre"
            h=.014+caso.uniform(0.,.002)
            anello_piatto(m,mat,(0,0,0),r+.005 if r else 0.,r2-.005,h,4,a,b-a)
        r=r2
    # Cento segni, uno per piano. Dieci tessere più larghe in corrispondenza dei padroni.
    for r1,r2,mat in [(12.85,13.07,"Piombo"),(12.88,12.919,"Foglia"),(13.008,13.046,"Foglia"),
                      (14.84,14.89,"Salamoia"),(20.71,20.78,"Foglia"),(26.0,26.24,"Salamoia")]:
        anello_piatto(m,mat,(0,0,0),r1,r2,.019 if mat!="Foglia" else .023,224)
    for i in range(100):
        a=tau*i/100
        segno=i%10==0
        lar=.139 if segno else .044
        u=raggio(1.,a,0.)
        v=(-u[1],u[0],0.)
        c=raggio(13.88,a,.022)
        p=[add(c,mul(w,s)) for w,s in [(u,-.74 if segno else -.224),(v,lar),(u,.74 if segno else .23),(v,-lar)]]
        faccia(m,"Foglia" if segno else "Salamoia",p,Z)
        if segno:
            faccia(m,"Madre",[add((0.,0.,.005),add(c,mul(w,s))) for w,s in
                               [(u,-.39),(v,.063),(u,.39),(v,-.063)]],Z)
    # La venatura di sale porta l'occhio dall'ingresso obliquo al letto vuoto.
    for dx in (-.35,.35):
        linea=[]
        for i in range(46):
            t=i/45.
            x=-11.4*(1.-t)+1.03*sin(t*pi*1.6)+dx*(1.9-t)
            y=-12.2+16.38*t
            linea.append((x,y,.019))
        m.tube("Salamoia",linea,[(.041+.015*sin(k*.76),.008) for k in range(46)],5,
               axis=(1.,-.6,0.),rough=.02,tile=.68)
    o=(0.,6.,0.)
    for r1,r2,z,mat in [(0.,1.61,.023,"Piombo"),(.69,.731,.025,"Foglia"),
                         (1.42,1.52,.025,"Foglia"),(1.579,1.612,.025,"Madre")]:
        anello_piatto(m,mat,o,r1,r2,z,84)
    for k in range(7):
        a=tau*k/7.
        forme=[(.78,a),(1.2,a-.128),(1.34,a),(1.2,a+.128)]
        faccia(m,"Salamoia",[add(o,raggio(r,t,.0242)) for r,t in forme],Z)
        faccia(m,"Foglia",[add(o,raggio(r,t,.0254)) for r,t in
                          [(1.02,a),(1.21,a-.031),(1.273,a),(1.21,a+.031)]],Z)
    return m

def volta():
    m=Stone("FondoVolta")
    rng=random.Random(10128)
    # La corona aderisce ai ventotto tratti del muro fisico. Non adoperare
    # un cilindro regolare che taglierebbe gli spigoli delle pareti.
    lato=28.439*tan(pi/28)
    col=("Piombo","Salamoia","Serena","Salamoia")
    for j in range(28):
        ala=Stone("settore")
        a=tau*j/28
        for z1,z2,mat,y in [(-.042,.28,"Piombo",28.384),(.28,1.3,"Salamoia",28.419),
                            (1.3,1.41,"Madre",28.402),(1.41,7.88,col[j%4],28.439),
                            (7.88,8.35,"Piombo",28.37),(8.35,8.57,"Foglia",28.342),
                            (8.57,9.3,"Serena",28.41),(9.3,10.36,"Salamoia",28.412)]:
            # Una leggera rastremazione impedisce fessure anche a vista radente.
            p=lato+.06
            faccia(ala,mat,[(-p,y,z1),(p,y,z1),(p,y,z2),(-p,y,z2)],(0.,-1.,0.))
        for z,h in ((.28,.074),(1.355,.058),(7.899,.163),(8.49,.129),(9.35,.22)):
            blocco(ala,"Madre" if z!=1.355 else "Foglia",(0.,28.356,z),(2*lato+.015,.208,h))
        # Un arco a sesto acuto scavato nel sale. Le schegge verticali
        # prendono luce dal basso come canne di uno strumento.
        for segno in (1.,-1.):
            curva=[(segno*2.568,28.343,1.38),(segno*2.568,28.343,4.35),
                   (segno*2.51,28.343,4.92),(segno*2.245,28.343,5.51),
                   (segno*1.72,28.343,6.14),(segno*.978,28.343,6.8),
                   (segno*.468,28.343,7.22),(0.,28.343,7.75)]
            ala.tube("Madre",curva,[(.19,.25),(.143,.159),(.137,.165),(.132,.157),
                       (.129,.15),(.122,.144),(.112,.133),(.106,.133)],7,rough=.008,axis=Y,faceted=True)
            ala.tube("Foglia",[(x*.934,y-.033,z*.96+.06) for x,y,z in curva],.049,5,axis=Y,rough=.007)
        for k in range(-4,5):
            x=k*.469
            z=6.9-.94*abs(x)-rng.uniform(.24,1.18)
            if j%4==0 and k==0: z=6.91
            materiale="Luna" if j%4==0 and abs(k)<=1 else rng.choice(("Serena","Salamoia","Madre"))
            l=.038 if materiale=="Luna" else .13+rng.random()*.05
            ala.tube(materiale,[(x,28.37,1.419),(x,28.345,1.9),(x,28.348,z-.46),
                                (x+rng.uniform(-.041,.041),28.344,z)],
                     [(.018,.012),(l,.066),(l,.071),(.009,.031)],5,axis=X,rough=.04,
                     phase=pi*.17,faceted=True)
        for p in (-1.,1.):
            x=2.783*p
            ala.tube("Serena",[(x,28.364,-.012),(x,28.364,.58),(x,28.364,1.24),
                               (x,28.364,6.72),(x,28.28,7.64),(x,28.13,7.92)],
                     [(.277,.16),(.241,.14),(.155,.103),(.131,.14),(.215,.22),(.27,.29)],
                     8,rough=.012,axis=X,phase=pi/8,faceted=True)
        # Gli spuntoni restano diversi metri sopra l'area del duello.
        for q in range(4):
            x=rng.uniform(-2.87,2.88)
            y=rng.uniform(27.865,28.264)
            bajo=rng.uniform(6.18,7.61)
            ala.spur("Cristallo" if q%2 else "Madre",(x,y,8.68),(x+.07,y-.162,bajo),
                     rng.uniform(.097,.284),n=5)
        blocco(ala,"Serena",(0.,27.991,8.91),(lato*2+.042,1.176,.72),.106)
        if j%4==0:
            # Sette lucernari più alti, uno per il verso di ogni candela.
            for k in range(-3,4):
                z=10.37-.209*abs(k)
                x=.39*k
                ala.tube("Luna",[(x,27.56,9.15),(x,27.526,z-.13),(x,27.512,z)],
                         [(.135,.08),(.127,.081),(.008,.025)],5,axis=X,rough=.0,faceted=True)
        # Efflorescenze alla base degli stipiti. Restano dentro lo
        # spessore di 32 cm lungo il bordo e fuori dalla fascia percorribile.
        venatura=random.Random(4081+j)
        for segno in (-1,1):
            for q in range(4):
                x=(2.493+.145*q)*segno
                y=28.303+venatura.uniform(-.026,.018)
                zz=venatura.uniform(.44,1.34)*(1.26 if q==1 else 1.)
                punta=(x+segno*venatura.uniform(-.112,.105),y-.062,zz)
                ala.spur(("Madre","Cristallo","Sale","Salamoia")[(j+q)%4],
                         (x,y,-.021),punta,venatura.uniform(.067,.098),n=5)
        ingloba(m,girato(ala,(0.,0.,0.),a-pi/2))

    # Intradosso scuro con costoloni verso l'oculo. La parte superiore del pozzo
    # rimane chiusa in alto anche senza una texture del cielo.
    curva=[(28.16,9.16),(27.92,10.45),(26.87,12.68),(24.12,15.46),
           (19.69,18.015),(14.62,20.05),(8.64,21.82),(3.25,22.94)]
    for j in range(84):
        a,b=tau*(j-1.5)/84,tau*(j-.5)/84
        for i,((r,h),(rr,hh)) in enumerate(zip(curva,curva[1:])):
            q=[raggio(r,a,h),raggio(r,b,h),raggio(rr,b,hh),raggio(rr,a,hh)]
            mat="Salamoia" if i<4 else "Piombo"
            faccia(m,mat,q,(0.,0.,-1.),3.42)
        if j%3==0:
            linea=[raggio(r-.281,a,h-.37) for r,h in curva]
            m.tube("Salamoia" if j%12 else "Madre",linea,
                   [.447,.335,.319,.286,.238,.195,.162,.13],8,rough=.024,faceted=True)
            if j%12==0:
                m.tube("Foglia",[raggio(r-.51,a,h-.69) for r,h in curva],
                       [.083,.066,.059,.055,.05,.046,.039,.036],6,rough=0.)
    for r,h,mat,l in ((27.89,10.54,"Serena",.32),(14.48,19.84,"Salamoia",.32),
                      (3.32,22.83,"Foglia",.26),(3.19,22.61,"Luna",.083)):
        anello(m,mat,(0.,0.,h),Z,r,l,84,6)
    for j in range(56):
        a,b=tau*j/56,tau*(j+1)/56
        faccia(m,"Piombo",[raggio(3.43,a,22.91),raggio(3.43,b,22.91),
                            raggio(2.45,b,27.),raggio(2.45,a,27.)],(0.,0.,-1.))
        faccia(m,"Luna",[(0.,0.,27.),raggio(2.49,a,27.),raggio(2.49,b,27.)],(0.,0.,-1.))
    return m

def campana():
    m=Stone("FondoCampana")
    # La terza campana di Vorrmund non ha batacchio. Il bronzo compare
    # soltanto nella ferramenta. Anche vista dal basso la bocca è cava.
    PALETTE["Ossidiana"]=((.024,.018,.036),.422,.235,None)
    centro=(10.65,14.2,6.14)
    nota=[(.08,3.54),(.43,3.45),(.74,3.26),(.901,3.051),(1.044,2.035),
          (1.147,1.53),(1.292,1.012),(1.515,.704),(1.89,.32),(1.99,.23),
          (2.12,.166),(2.106,.013),(2.261,.017),(2.268,.189),(2.174,.279),
          (2.034,.316),(1.903,.557),(1.691,.771),(1.397,1.29),(1.259,1.96),
          (1.14,3.09),(1.022,3.426),(.615,3.699),(.564,3.79),(.414,3.84)]
    # Profilo meridiano dall'interno al labbro, poi fino alla corona.
    n=48
    anelli=[[add(centro,raggio(r,tau*k/n,h)) for k in range(n)] for r,h in nota]
    dist=[0.]
    for p,q in zip(anelli,anelli[1:]):
        dist.append(dist[-1]+length(sub(p[0],q[0])))
    m._surface("Ossidiana",anelli,dist,3.17)
    for r,h,l,met in [(2.194,.247,.043,"Bronzo"),(1.934,.542,.056,"Foglia"),(1.87,.609,.026,"Foglia"),
                      (1.32,1.757,.032,"BronzoScuro"),(1.232,2.342,.045,"Foglia"),
                      (1.18,3.02,.087,"Bronzo"),(1.09,3.33,.038,"Foglia")]:
        anello(m,met,add(centro,(0,0,h)),Z,r,l,48,6)
    for k in range(7):
        a=tau*k/7+.184
        punto=lambda r,z,da=0.:add(centro,raggio(r,a+da,z))
        m.tube("Bronzo",[punto(1.83,.679),punto(1.425,1.279),punto(1.287,1.869),
                          punto(1.194,2.771),punto(1.132,3.327)],
               [.029,.061,.039,.036,.101],6,rough=0.,axis=Z)
        for segno in (-1,1):
            m.tube("Foglia",[punto(1.306,1.79),punto(1.306,1.79,segno*.24),
                              punto(1.31,1.732,segno*.312),punto(1.458,1.219,segno*.438)],
                   [.033,.031,.023,.013],5,rough=0.,axis=Z)
        p=punto(1.335,1.719)
        m.bulb("Tiepido",p,(.091,.091,.143),8,4,rough=.008)
    # Corona, ceppo, ganci e tre tiranti alla calotta.
    for i in (-1,0,1):
        anello(m,"BronzoScuro",add(centro,(i*.304,0.,4.061)),Y,.342,.088,18,6)
    trave(m,"QuerciaFumo",add(centro,(-1.75,0.,4.32)),add(centro,(1.75,0.,4.32)),.42,.352,smusso=.046)
    for i in (-1.,1.):
        blocco(m,"Bronzo",add(centro,(1.47*i,0.,4.32)),(.25,.462,.421),.025)
    for i in (-1,0,1):
        base=add(centro,(i*1.467,.0,4.369))
        alto=add(centro,(i*2.841,1.72 if i else -2.72,13.647 if i<1 else 12.654))
        asse=unit(sub(alto,base))
        for j in range(21):
            a=add(base,mul(asse,j*.39))
            b=add(a,mul(asse,.313))
            u=unit(cross(asse,Y if j%2 else X))
            lista=[]
            for q in range(14):
                t=tau*q/14
                lista.append(add(add(b if cos(t)>=0 else a,mul(u,sin(t)*.106)),mul(asse,cos(t)*.105)))
            lista.append(lista[0])
            m.tube("Piombo",lista,.032,5,rough=.014,axis=cross(u,asse))
        m.tube("Piombo",[add(base,mul(asse,8.0)),alto],.062,6,rough=0.)
    return m

def memorie():
    m=Stone("FondoMemorie")
    rng=random.Random(9050)
    # Il registro strappato ha una sola pagina. Nove lune e l'abrasione
    # sul nome rimandano alla pagina descritta nel covo della setta.
    libro=Stone("registro")
    blocco(libro,"QuerciaFumo",(.0,.0,.013),(.661,.436,.022),.013)
    blocco(libro,"Rubino",(-.016,.0,.02),(.062,.449,.037),.013)
    for i in range(7):
        a,b=.181-.057*i,.202-.057*i
        blocco(libro,"BronzoScuro",(-.016,(a+b)*.5,.034),(.07,.013,.019))
        blocco(libro,"Trama",(.028,(a+b)*.5,.027),(.035,.013,.007))
    blocco(libro,"Cera",(.173,0.,.028),(.281,.396,.007),.004)
    for j in range(9):
        x=.067+j*.0265
        a=.173
        arco(libro,"Foglia",(x,a,.032),Z,.0074,.67,5.51,.0013,8,4)
    for j in range(11):
        y=.136-.027*j
        x=.048
        for k in range(4):
            w=rng.uniform(.018,.056)
            if x+w>.301:break
            trave(libro,"Piombo",(x,y,.0318),(x+w,y+rng.uniform(-.003,.003),.0318),.0025,.0012)
            x+=w+.006
    for j in range(11):
        x=.048+.011*j
        trave(libro,"Carbone",(x,.145,.0334),(x+.032,.076+rng.uniform(-.012,.013),.0334),
              .0021,.0013)
    # Impronta abrasa della campana, il numero del piano esposto sul cuoio.
    anello(libro,"BronzoScuro",(-.178,.032,.025),Z,.106,.004,26,4)
    for x,segni in [(-.212,[(.024,.053),(-.019,.053),(-.022,.003),(.014,.003),(.022,-.012),
                             (.023,-.031),(.013,-.047),(-.009,-.052),(-.022,-.047)]),
                    (-.144,[(0.,.052),(-.017,.043),(-.025,.018),(-.025,-.03),
                            (-.012,-.051),(.011,-.051),(.024,-.032),(.024,.022),(.013,.047),(0.,.052)])]:
        libro.tube("Foglia",[(-.356-x-dx,.033+y,.028) for dx,y in segni],.0035,6,rough=0.,axis=Z)
    for j in (-1,1):
        for k in (-1,1):
            blocco(libro,"BronzoScuro",(j*.312,k*.198,.017),(.036,.039,.028))
    mastro=(-.977,5.707,.0259)
    ingloba(m,girato(libro,mastro,-.45))

    def schizzo(x,y,ang,dim,quota):
        disegno=Stone("disegno")
        blocco(disegno,"Cera",(.0,.0,.003),(.253,.342,.005),.006)
        for segno in (-1,1):
            u=.082*segno
            trave(disegno,"Piombo",(u,-.037,.006),(u,.081,.006),.005,.002)
            trave(disegno,"Piombo",(u,-.037,.006),(0.,-.037,.006),.004,.002)
            trave(disegno,"Piombo",(u,.052,.006),(0.,.052,.006),.004,.002)
            for i in range(1,4):
                t=.02*i*segno
                trave(disegno,"Piombo",(t,-.036,.006),(t,.05,.006),.0024,.002)
        arco(disegno,"Piombo",(0.,.048,.006),Z,.131,-2.36,-.781,.0027,11,5)
        for j in range(3):
            y0=-.115-.012*j
            trave(disegno,"Piombo",(-.084,y0,.006),(rng.uniform(.021,.088),y0,.006),
                  .0024,.002)
        ingloba(m,girato(disegno,(x,y,quota),ang,(dim,dim,1.)))
    for x,y,a,s in [(.738,5.592,.43,1.),(.945,6.17,-.41,.84),(-.693,6.344,1.28,1.09),
                    (.204,6.831,-.098,1.01),(-.431,5.188,.66,.97),(1.033,5.788,-.881,.82),
                    (.486,5.042,.32,1.)]:
        schizzo(x,y,a,s,.0259)
    return m


def arco_di_mira():
    m=Stone("FondoArco")
    # Arco da cacciatrice, corda allentata, nessuna freccia.
    xy=[(-.866,-.151),(-.803,-.117),(-.746,-.064),(-.705,.04),(-.623,.107),
        (-.433,.174),(-.272,.219),(-.127,.211),(-.087,.186),(.087,.186),
        (.127,.211),(.272,.219),(.433,.174),(.623,.107),(.705,.04),(.746,-.064),
        (.803,-.117),(.866,-.151)]
    punti=[(x,y,.044) for x,y in xy]
    m.tube("QuerciaFumo",punti,[(.011+.012*(1-abs(x)),.014+.018*(1-abs(x))) for x,_ in xy],
           8,axis=Z,rough=.007,faceted=True)
    for segno in (1.,-1.):
        x1,x2=segno*.079,segno*.142
        m.tube("Foglia",[(x1,.186,.044),(x2,.214,.044)],[.035,.033],9,rough=.008)
        m.tube("Cristallo",[(segno*x,y,.058) for x,y in xy[-6:]],.006,5,rough=.0,axis=Z)
        m.tube("Foglia",[(segno*.834,-.135,.045),(segno*.877,-.155,.045)],[.017,.009],7,rough=0.)
    m.tube("Rubino",[(-.091,.186,.044),(.091,.186,.044)],.034,10,phase=.21,rough=.013)
    for k in range(6):
        x=-.066+k*.026
        anello(m,"Trama",(x,.186,.044),X,.034,.0028,10,5)
    corda=[(-.852,-.142,.044),(-.649,-.157,.022),(-.33,-.176,.02),
           (.2,-.188,.019),(.577,-.172,.02),(.791,-.146,.036),(.852,-.142,.044)]
    m.tube("Trama",corda,.0037,5,axis=Z,rough=.003)
    return m


FABBRICA=(lastricato,volta,campana,memorie,arco_di_mira)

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
