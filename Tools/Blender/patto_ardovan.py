"""Il baratto del primo re. Metri, Z verticale, facciata rivolta a -Y.

La mano rotta è parte della scultura, non uno scheletro umano. Il profilo
della corona ricompare sia sul bronzo del re sia nella memoria dei nani.
"""
import argparse
from hashlib import sha256
from math import cos, sin, tau, pi
from pathlib import Path

from varn_pietra import Stone, add, sub, mul, unit, cross
from varn_pietra import grain, spot, X, Y, Z
from custodia_cenere import arco, anello, blocco, girato, ingloba
from lanterna_mezzacorda import rovescia


def losanga(m,mat,p,larg,alt,fondo):
    x,y,z=p
    m.form(mat,[(x,y,z-alt,.012*larg,.2*fondo),(x,y,z,larg,fondo),
                (x,y,z+alt,.012*larg,.2*fondo)],4,rough=0.,tile=.42)


def crepa(m,path,d=.006):
    m.tube("Carbone",path,[d*(1.-.84*k/(len(path)-1)) for k in range(len(path))],
           4,rough=.052,axis=Y,tile=.53)


def cerchio_reale(m):
    # La corona recuperata nella pietra resta aperta anche se osservata dall'alto.
    # Per ogni costa del metallo si chiude la cucitura UV senza riempire il centro.
    sezioni=[(.199,.219,0.),(.205,.226,.016),(.213,.237,.087),(.207,.227,.098),
             (.182,.207,.098),(.175,.198,.012),(.177,.199,0.)]
    p,n,uv,indices=m.parts["Bronzo"]
    for k,(a,b,z) in enumerate(sezioni):
        c,d,h=sezioni[(k+1)%len(sezioni)]
        start=len(p)
        for i in range(37):
            t=tau*i/36
            x,y=cos(t),sin(t)
            q=(a*x,b*y,z)
            r=(c*x,d*y,h)
            normal=unit(cross((-(a+c)*y,(b+d)*x,0),sub(r,q)))
            p.extend((q,r))
            n.extend((normal,normal))
            uv.extend(((i/18.,z/.65+.49*k/7),(i/18.,h/.65+.49*(k+1)/7)))
            if i:
                j=start+2*i
                indices.extend((j-2,j,j-1,j,j+1,j-1))


def corona():
    """Tre guglie in fronte, due laterali e quattro sul retro.

    Al centro un occhio cavo e una lacrima di verderame. La seconda punta
    a sinistra è spezzata. Il bordo basso è alla quota zero.
    """
    m=Stone("ArdovanCorona")
    cerchio_reale(m)
    for z,a,b in ((.013,.207,.229),(.09,.214,.237)):
        path=[(a*cos(tau*i/36),b*sin(tau*i/36),z) for i in range(37)]
        m.tube("Ottone",path,.009,6,rough=.011,axis=Z,tile=.47)
    for k in range(9):
        a=k*tau/9
        chiave=k==0
        rotta=k==7
        r=(sin(a),-cos(a),0)
        t=(cos(a),sin(a),0)
        h=.271 if chiave else (.137 if rotta else .185+.055*cos(a)**6)
        p=(r[0]*.209,r[1]*.234,0)
        def q(u,v,z):
            return add(add(p,mul(t,u)),add(mul(r,v),(0,0,z)))
        m.tube("Bronzo",[q(0,-.013,.047),q(0,.002,.111),q(.006,.011,h-.015),
                         q(-.016 if rotta else 0.,.019,h)],
               [(.069,.024),(.061,.017),(.036 if rotta else .013,.013),
                (.027 if rotta else .004,.006)],8,axis=t,sharp=.52,faceted=True,rough=.03,tile=.35)
        if not rotta:
            m.tube("Ottone",[q(0,.015,.096),q(.004,.023,.134),q(0,.024,h-.007)],
                   [.0065,.0085,.0024],5,axis=t)
        else:
            m.tube("Verderame",[q(.032,.026,.13),q(.011,.024,.115),
                                q(.019,.019,.102),q(-.004,.016,.073)],
                   [.006,.009,.006,.003],5,axis=t)
        if chiave:
            anello(m,"Ottone",q(0,.021,.105),Y,.05,.011,24)
            m.bulb("Carbone",q(0,.021,.105),(.041,.015,.041),12,4)
            losanga(m,"Verderame",q(0,.034,.095),.027,.049,.015)
        else:
            m.bulb("Verderame",q(0,.013,.052),(.016,.016,.019),8,4)
    return m


def viso(m):
    # Naso, orbite e zigomi nella stessa pietra del viso. Gli occhi guardano in basso.
    m.form("Tufo",[(0,-.115,2.911,.071,.093),(0,-.106,2.958,.113,.132),
                   (0,-.074,3.019,.15,.167),(0,-.07,3.104,.166,.182),
                   (0,-.058,3.163,.169,.181),(0,-.042,3.222,.168,.193),
                   (0,-.035,3.322,.157,.187),(0,-.021,3.385,.114,.131),
                   (0,-.024,3.403,.044,.061)],26,sharp=.86,rough=.014,tile=.81)
    m.form("Tufo",[(0,-.265,3.049,.011,.014),(0,-.255,3.064,.037,.049),
                   (0,-.254,3.082,.031,.053),(0,-.241,3.158,.02,.026),
                   (0,-.213,3.201,.018,.02)],10,rough=.013,tile=.54)
    for s in (-1,1):
        m.bulb("Tufo",(s*.169,-.069,3.094),(.038,.046,.071),10,5,rough=.015)
        m.bulb("Serena",(s*.186,-.094,3.096),(.016,.026,.045),9,4)
        m.bulb("Carbone",(s*.023,-.287,3.06),(.009,.005,.006),7,3)
        m.tube("Tufo",[(s*.033,-.229,3.089),(s*.096,-.205,3.095),
                        (s*.137,-.163,3.108)],
               [(.012,.012),(.016,.017),(.012,.012)],8,axis=Z,rough=.023)
        eye=[(s*.027,-.241,3.123),(s*.062,-.229,3.129),(s*.091,-.214,3.133),
             (s*.122,-.203,3.139)]
        m.tube("Carbone",eye,[.0035,.012,.013,.004],8,axis=Z,rough=.009)
        m.tube("Tufo",[add(p,(0,.001,.012)) for p in eye],[.004,.014,.014,.005],8,axis=Z)
        m.tube("Tufo",[(s*.015,-.237,3.159),(s*.063,-.225,3.171),
                       (s*.099,-.209,3.176),(s*.148,-.157,3.155)],
               [(.021,.026),(.026,.035),(.028,.03),(.009,.018)],8,axis=Z,faceted=True)
        for k in range(4):
            u=k/3
            hair=[(s*(.101+.04*u),-.13+.098*u,3.299),(s*(.164+.02*u),-.15+.133*u,3.2),
                  (s*(.164+.039*u),-.135+.171*u,3.102),
                  (s*(.201+.019*u),-.106+.194*u,2.989),(s*(.19+.078*u),-.108+.182*u,2.875-.064*u),
                  (s*(.214+.035*u),-.135+.232*u,2.821-.126*u)]
            m.tube("Serena",hair,[.04,.046,.024,.046,.033,.005],7,axis=Y,faceted=True,tile=.82)
        m.tube("Serena",[(-s*.004,-.249,3.03),(s*.041,-.26,3.023),
                        (s*.105,-.235,2.99),(s*.113,-.229,2.94)],
               [.009,.022,.021,.005],8,tile=.41)
    m.tube("Carbone",[(-.068,-.233,2.992),(0,-.26,2.99),(.066,-.233,2.991)],
           [.003,.009,.003],7,axis=Z)
    m.tube("Tufo",[(-.045,-.241,2.979),(0,-.253,2.977),(.039,-.24,2.978)],
           [.004,.011,.004],7,axis=Z)
    # Le ciocche della nuca si incastrano nel bordo del mantello.
    m.form("Serena",[(0,.04,2.755,.142,.112),(0,.037,2.919,.183,.156),
                     (0,.021,3.102,.184,.158),(0,.017,3.296,.171,.169),
                     (0,-.009,3.395,.118,.137),(0,-.018,3.419,.055,.053)],21,tile=.86)
    for k in range(-4,5):
        a=k*pi/9
        path=[(.151*sin(a),.018+.158*cos(a),3.29),(.166*sin(a),.053+.162*cos(a),3.134),
              (.174*sin(a),.06+.151*cos(a),2.998),
              (.195*sin(a),.069+.142*cos(a),2.887+.025*sin(3*a)),
              (.166*sin(a),.091+.121*cos(a),2.712+.021*k)]
        m.tube("Serena",path,[.041,.039,.037,.045,.009],7,axis=X,faceted=True,tile=.79)
    m.form("Serena",[(0,-.209,2.661,.021,.035),(0,-.206,2.803,.115,.071),
                    (0,-.163,2.919,.146,.094),(0,-.158,2.966,.144,.082)],18,tile=.77)
    for k in range(-5,6):
        u=k/5
        a=abs(u)
        path=[(.139*u,-.226+.09*a*a,2.96+.122*a*a),
              (.136*u,-.254+.076*a*a,2.907+.075*a*a),
              (.118*u,-.267+.037*a*a,2.838+.037*a*a),
              (.089*u,-.282,2.754+.085*a),(.048*u+.018*sin(k*7),-.271,2.624+.17*a)]
        m.tube("Serena",path,[.017,.027,.029,.022,.006],7,rough=.048,
               axis=X,sharp=.72,faceted=True,tile=.64)
    crepa(m,[(.032,-.237,3.228),(.051,-.231,3.199),(.046,-.234,3.185),
             (.065,-.256,3.17),(.093,-.237,3.144)],.006)


def manto(m):
    # Panneggio posteriore mosso sul fianco. Le pieghe proseguono sull'orlo.
    anelli=[]
    livelli=[(.046,.767,.312,.57),(.135,.759,.313,.562),(.334,.697,.303,.544),
             (.951,.594,.258,.49),(1.72,.488,.244,.391),(2.416,.503,.171,.302),
             (2.665,.603,.137,.274),(2.828,.541,.102,.231),(2.882,.277,.072,.155)]
    for z,a,b,y in livelli:
        anello_cappa=[]
        for i in range(44):
            ang=tau*i/44
            u,v=cos(ang),sin(ang)
            f=(.034*sin(9*ang+z*1.1)+.022*cos(13*ang+z*.5))*min(1.,a*1.85)
            anello_cappa.append((u*(a+f)+.069*(2.88-z),y+v*(b+f),
                           z+.018*cos(ang*3)*max(0.,1.-z)))
        anelli.append(anello_cappa)
    m._surface("Serena",anelli,[row[0] for row in livelli],1.3)
    for i in range(2):
        m.tube("Bronzo",[r[0 if i==0 else 22] for r in anelli],.016,6,tile=.55)
    for s in (-1,1):
        for k in range(3):
            m.tube("Serena",[(s*.201,-.033,2.85-.027*k),(s*.31,-.207,2.805-.037*k),
                              (s*.395,-(.221 if s<0 else .156),2.733-.046*k),(s*.544,-.122,2.685-.045*k),
                              (s*.622,.112,2.521-.059*k),(s*.52,.297,2.32-.109*k)],
                   [.077,.06,.062,.047,.044,.023],9,rough=.026,tile=.89)


def palmo(m,s):
    """Mano aperta, pollice verso l'esterno e punte delle dita più in alto del palmo."""
    x=.491*s
    m.tube("Tufo",[(x,-.558,2.111),(x,-.657,2.142),(x,-.769,2.152),
                   (x,-.838,2.165)],[(.077,.065),(.108,.065),(.114,.052),(.094,.042)],12,axis=X)
    for k in range(4):
        dx=(k-1.5)*.05
        l=(.144,.169,.164,.129)[k]
        x0=x+s*dx
        path=[(x0,-.787,2.159),(x0+s*.006,-.846,2.17),
              (x0+s*dx*.22,-.846-l*.48,2.187),
              (x0+s*dx*.31,-.846-l*.86,2.219),(x0+s*dx*.36,-.846-l,2.248)]
        m.tube("Tufo",path,[.028,.027,.023,.02,.014],8,axis=X,rough=.023,tile=.42)
        m.bulb("Tufo",path[1],(.027,.032,.029),8,4,rough=.017,tile=.35)
        m.bulb("Tufo",path[-1],(.015,.014,.017),8,4,rough=.017,tile=.35)
    m.tube("Tufo",[(x+s*.065,-.692,2.14),(x+s*.118,-.708,2.177),
                    (x+s*.155,-.747,2.229),(x+s*.163,-.794,2.251)],
           [.046,.036,.027,.017],9,axis=Y,tile=.49)
    m.bulb("Tufo",(x+s*.163,-.794,2.251),(.018,.021,.018),8,4,rough=.016,tile=.35)


def mano_morrigan():
    """Un anello verde sul terzo dito. Il taglio dello scalpello chiude il polso."""
    m=Stone("Morrigan")
    m.tube("Sale",[(.672,.146,2.947),(.613,.093,2.934),(.537,.008,2.918),
                   (.499,-.09,2.907),(.48,-.157,2.886)],
           [(.079,.067),(.072,.059),(.097,.058),(.108,.053),(.093,.041)],
           14,axis=X,sharp=.82,rough=.019,tile=.47)
    for k in range(4):
        x=.43+k*.049
        l=(.105,.142,.135,.091)[k]
        path=[(x,-.112,2.896),(x-.036,-.197,2.853),(x-.043,-.232,2.823),
              (x-.046,-.258,2.816-l*.6),(x-.055,-.246,2.805-l)]
        m.tube("Sale",path,[.025,.028,.022,.021,.015],8,axis=X,rough=.021,tile=.49)
        m.bulb("Sale",path[-1],(.015,.016,.018),8,4,rough=.016)
        m.bulb("Sale",path[0],(.032,.049,.043),9,4,rough=.016)
        if k==2:
            anello(m,"Ottone",spot(path[2],path[3],.38),Z,.024,.0065,13,6)
            m.bulb("Verderame",(x-.045,-.271,2.786),(.015,.012,.022),9,4)
    m.tube("Sale",[(.49,.014,2.932),(.407,-.014,2.924),
                    (.35,-.054,2.915),(.333,-.139,2.869)],
           [.038,.033,.026,.014],8,axis=Y,tile=.43)
    m.bulb("Sale",(.333,-.139,2.869),(.014,.019,.016),8,4)
    m.bulb("Sale",(.492,-.063,2.876),(.115,.101,.064),12,5,tile=.45)
    # Bracciale della regina, interrotto dallo scalpello.
    m.tube("Ottone",[(.601,.072,2.929),(.626,.099,2.939)],
           [(.077,.067),(.076,.063)],12,axis=X,rough=.014)
    m.bulb("Verderame",(.615,.076,2.995),(.023,.018,.02),9,4)
    # Fratture a sbalzo con nucleo fresco, non una mano sospesa nel vuoto.
    for i in range(8):
        a=tau*i/8
        y=.139+.052*cos(a)
        z=2.947+.048*sin(a)
        m.tube("Tufo",[(.636,y-.026,z),(.668,y,z),
                       (.686+.016*cos(3*a),y+.009,z+.011*sin(2*a))],
               [.024,.027,.014],5,rough=.145,faceted=True,tile=.38)
    return m


def stivale(m,s):
    x=.281*s
    y=.068*s
    def scarpa(mat,rows):
        m.form(mat,[(x,y+yy,z,w,d) for z,yy,w,d in rows],16,rough=.018,sharp=.66,tile=.8)
    scarpa("Basalto",[(0,-.116,.122,.247),(.051,-.118,.128,.26),(.062,-.115,.12,.246)])
    scarpa("Tufo",[(.046,-.122,.121,.254),(.126,-.137,.128,.233),(.197,-.064,.108,.174),
                   (.259,-.004,.095,.127),(.375,0,.097,.118),(.594,.012,.13,.142),
                   (.773,.024,.146,.148),(.888,.012,.119,.114)])
    scarpa("Serena",[(.158,-.258,.112,.099),(.175,-.213,.115,.117),(.194,-.204,.083,.061)])
    for h in (.264,.674,.733):
        a=.119 if h<.3 else .157
        scarpa("Bronzo",[(h,0,a,a+.01),(h+.027,.005,a+.01,a+.02)])
    m.bulb("Serena",(x,y-.128,.828),(.143,.094,.155),12,6,sharp=.64,tile=.64)
    losanga(m,"Tufo",(x,y-.21,.825),.089,.135,.041)
    m.tube("Serena",[(x,y,.836),(s*.253,.012,1.14),
                      (s*.19,.054,1.56),(s*.151,.034,1.801)],
           [(.126,.143),(.173,.21),(.192,.223),(.194,.201)],12,tile=.75)
    for i in range(3):
        m.tube("Serena",[(x-.082,y-.134,.312+.109*i),
                          (x,y-.147,.276+.102*i),(x+.081,y-.124,.311+.108*i)],
               [.017,.023,.016],6,axis=Z,tile=.53)


def braccio(m,s):
    # La piega del gomito appoggia sull'orlo della corazza.
    m.tube("Tufo",[(.394*s,.043,2.67),(.495*s,.019,2.573),
                   (.552*s,-.043,2.386),(.621*s,-.077,2.124),(.603*s,-.14,2.083)],
           [(.178,.176),(.179,.169),(.148,.152),(.129,.133),(.118,.126)],13,
           tile=.85,sharp=.947)
    for k in range(3):
        x=(.454+.016*k)*s
        z=2.745-.099*k
        m.form("Serena",[(x,-.039,z-.063,.193,.19),(x,-.021,z,.197,.202),
                         (x,-.009,z+.087,.161,.163),(x,-.012,z+.116,.105,.115)],13,
               sharp=.79,rough=.023,tile=.77)
        m.form("Bronzo",[(x,-.047,z-.067,.194,.193),
                         (x,-.038,z-.045,.203,.201)],13,rough=.009,sharp=.79,tile=.68)
    arto=Stone("Palmo")
    avambraccio(arto,s)
    gomito=(.603*s,-.098,2.108)
    girato(arto,mul(gomito,-1.),0.)
    rovescia(arto,.194 if s>0 else .015)
    ingloba(m,girato(arto,gomito,.216 if s>0 else .096))


def avambraccio(m,s):
    m.tube("Tufo",[(.603*s,-.098,2.108),(.583*s,-.219,2.095),(.526*s,-.451,2.114),
                   (.497*s,-.579,2.117),(.49*s,-.65,2.139)],
           [(.125,.109),(.129,.121),(.101,.107),(.083,.088),(.069,.063)],12,tile=1.05)
    m.tube("Serena",[(.562*s,-.263,2.101),(.537*s,-.332,2.112),(.506*s,-.518,2.117),
                      (.496*s,-.58,2.128)],[(.146,.146),(.137,.135),(.114,.112),(.099,.106)],
           12,axis=X,tile=.49,rough=.021,sharp=.78)
    for x,y,z,r in ((.558,-.261,2.103,.146),(.507,-.521,2.121,.119),
                                    (.499,-.563,2.125,.112)):
        m.tube("Bronzo",[(x*s,y,z),((x-.006)*s,y-.025,z+.002)],[r,r+.004],
               12,axis=X,sharp=.76,rough=.01,tile=.55)
    palmo(m,s)


def busto(m):
    m.form("Tufo",[(0,.02,1.551,.275,.233),(0,.03,1.736,.338,.25),
                   (0,.032,1.939,.305,.217),(0,.003,2.165,.343,.233),
                   (0,-.027,2.405,.392,.261),(0,-.007,2.543,.443,.261),
                   (0,.013,2.692,.47,.216),(0,.038,2.778,.319,.195),
                   (0,.004,2.84,.184,.146),(0,-.046,3.073,.121,.146)],22,tile=1.12)
    # Lembi del saio di pietra, sopra le ginocchia.
    m.form("Serena",[(0,0,1.071,.473,.315),(0,0,1.128,.49,.331),
                     (0,.023,1.459,.407,.267),(0,.054,1.718,.363,.245),
                     (0,.027,1.888,.312,.238)],24,rough=.018,sharp=.763,tile=.88)
    for k in range(-4,5):
        a=k*tau/20; co=cos(a); si=sin(a)
        m.tube("Tufo",[(si*.301,.043-.213*co,1.859),(si*.371,.015-.263*co,1.599),
                       (si*.439,-.289*co,1.322),(si*.496,-.332*co,1.072-.064*cos(3*a))],
               [(.063,.043),(.073,.055),(.084,.048),(.099,.041)],8,
               axis=(co,si,0),sharp=.53,faceted=True,rough=.032,tile=.81)
    # Il motivo del pettorale prosegue da una lamella alla seguente.
    for i in range(4):
        z=2.349-.121*i
        w=.419-.019*i
        m.form("Serena",[(0,-.005,z-.065,w,.296-.013*i),(0,-.01,z+.04,w-.025,.261-.014*i),
                         (0,-.008,z+.09,w-.031,.254-.009*i)],18,rough=.018,sharp=.85,tile=.87)
        m.tube("Bronzo",[(-w+.087,-.142,z-.039),(-w*.54,-.244+i*.011,z-.077),
                          (0,-.287+i*.011,z-.132),(w*.54,-.244+i*.011,z-.077),
                          (w-.087,-.142,z-.039)],[.017,.014,.026,.014,.017],7,axis=Z,tile=.87)
    for z,mat,h in ((1.799,"Bronzo",.021),(1.818,"Basalto",.124),(1.941,"Bronzo",.022)):
        m.form(mat,[(0,.019,z,.377,.282),(0,.02,z+h,.379,.281)],18,sharp=.789,rough=.01,tile=.77)
    blocco(m,"Bronzo",(0,-.264,1.879),(.232,.044,.183),.022)
    losanga(m,"Verderame",(0,-.288,1.879),.077,.074,.022)
    for s in (-1,1):
        m.tube("Bronzo",[(s*.3,-.228,2.731),(s*.263,-.25,2.625),
                          (s*.145,-.299,2.548),(0,-.33,2.495)],
               [.025,.016,.017,.025],7,axis=Z,tile=.77)
        anello(m,"Ottone",(s*.3,-.259,2.729),Y,.069,.012,17)
        m.bulb("Verderame",(s*.3,-.252,2.729),(.06,.029,.06),9,4)
    m.tube("Bronzo",[(0,-.269,2.464),(0,-.343,2.464)],.114,14,rough=.011,tile=.41)
    anello(m,"Ottone",(0,-.345,2.464),Y,.095,.009,20)
    losanga(m,"Sale",(0,-.35,2.464),.039,.078,.024)
    for s in (-1,1):
        braccio(m,s)
        stivale(m,s)


def statua():
    m=Stone("ArdovanRe")
    manto(m)
    busto(m)
    viso(m)
    ingloba(m,girato(corona(),(0.,-.043,3.264),0.))
    ingloba(m,girato(mano_morrigan(),(.009,-.026,0.),0.))
    return m


def fregio():
    """Bassorilievo nanico in scala. X a destra, Z in alto prima della rotazione."""
    m=Stone("ArdovanRilievo")
    blocco(m,"Basalto",(0.,-.021,0.),(1.3,.042,.82),.019)
    blocco(m,"Serena",(0.,-.035,0.),(1.255,.033,.753),.014)
    blocco(m,"Carbone",(0.,-.049,0.),(1.198,.011,.694),.004)

    def linea(mat,xy,r=.01,d=.063):
        path=[(x,-d,z) for x,z in xy]
        m.tube(mat,path,r,6,axis=Y,faceted=True,tile=.45,rough=.013)

    for s in (-1,1):
        for z,r in ((.351,.014),(.382,.006)):
            linea("Bronzo",[(-.611,s*z),(.611,s*z)],r,.054)
        linea("Bronzo",[(s*.604,-.36),(s*.604,.36)],.011,.052)
        for t in (-1,1):
            losanga(m,"Verderame",(s*.589,-.062,t*.338),.032,.042,.012)
        for k in range(13):
            x=-.54+.09*k
            linea("Tufo",[(x-.025,s*.329),(x,s*.3),(x+.025,s*.329)],.004,.056)
        gradini=[]
        for k in range(6):
            x=s*(.545-.082*k)
            z=-.098-.039*k
            gradini.extend(((x,z),(x-s*.082,z)))
        linea("Bronzo",gradini,.0085,.064)
        # I due orli del pozzo non si toccano.
        linea("Tufo",[(s*.542,-.139),(s*.298,-.253),(s*.179,-.304)],.005,.059)

    def re(x,peso):
        # La stessa corona a tre punte, con l'ultima spezzata. Entrambi guardano a destra.
        linea("Tufo",[(x-.044,.034),(x-.013,.112),(x+.021,.135)],.031,.066)
        m.bulb("Tufo",(x+.026,-.074,.146),(.049,.024,.056),10,5,sharp=.754,tile=.35)
        linea("Tufo",[(x+.054,.166),(x+.081,.139),(x+.055,.134)],.009,.076)
        linea("Bronzo",[(x-.031,.192),(x-.047,.233),(x-.009,.207),
                        (x+.014,.258),(x+.037,.208),(x+.079,.229),
                        (x+.064,.191),(x-.025,.19)],.008,.082)
        losanga(m,"Verderame",(x+.014,-.087,.207),.012,.022,.009)
        m.bulb("Carbone",(x+.054,-.097,.157),(.0045,.004,.005),6,4)
        linea("Serena",[(x-.008,.105),(x-.068,.047),(x-.106,-.063)],
              [.036,.044,.035],.065)
        linea("Tufo",[(x-.026,.078),(x-.018,.015),(x-.029,-.05)],
              [.039,.045,.054],.075)
        linea("Bronzo",[(x-.074,-.021),(x+.018,-.015)],.006,.104)
        if peso:
            linea("Tufo",[(x-.062,-.064),(x-.038,-.121),(x-.016,-.127)],.015,.064)
            linea("Tufo",[(x-.006,-.051),(x+.043,-.092),(x+.07,-.163),(x+.1,-.164)],.016,.063)
            linea("Tufo",[(x-.013,.062),(x+.044,.004),(x+.133,.034)],.017,.086)
            # Rotoli di lino incrociati. Il segreto si intuisce dal peso e dalla postura.
            a,b=(x+.057,-.083,.022),(x+.193,-.082,.139)
            m.tube("Sale",[a,spot(a,b,.203),spot(a,b,.67),spot(a,b,.89),b],
                   [(.012,.009),(.022,.032),(.023,.037),(.021,.028),(.009,.009)],
                   10,axis=Y,tile=.23)
            for i in range(3):
                x0=x+.083+.024*i
                z0=.046+.021*i
                linea("Bronzo",[(x0-.011,z0+.023),(x0+.025,z0-.017)],.005,.106)
            linea("Tufo",[(x-.022,.065),(x+.031,.009),(x+.121,.06)],.012,.104)
        else:
            linea("Tufo",[(x-.066,-.057),(x-.087,-.167),(x-.071,-.201),
                          (x-.028,-.203)],.015,.063)
            linea("Tufo",[(x-.009,-.057),(x+.064,-.074),(x+.1,-.119),(x+.146,-.119)],.016,.065)
            for k in range(2):
                z=.134-.107*k
                q=x+.139+.032*k
                linea("Tufo",[(x-.019,.07),(x+.045,z-.057),(q,z)],.013,.079+.021*k)
                linea("Sale",[(q-.018,z-.012),(q+.009,z),(q+.061,z+.018)],.009,.084)
                linea("Sale",[(q,z),(q+.018,z+.026)],.006,.083)
    re(-.37,True)
    re(.267,False)
    # La terza campana separa i due gesti del sovrano.
    arco(m,"Bronzo",(0,-.055,.052),(0,-1,0),.109,0,pi,.011,19)
    for s in (-1,1):
        linea("Bronzo",[(s*.108,.063),(s*.117,-.114),(s*.139,-.161)],.011,.058)
        linea("Verderame",[(s*.095,.025),(s*.069,-.032),(s*.073,-.123)],.006,.054)
    linea("Bronzo",[(-.139,-.161),(.139,-.161)],.012,.059)
    losanga(m,"Bronzo",(0,-.066,.157),.018,.046,.017)
    losanga(m,"Tufo",(0,-.061,-.187),.024,.033,.016)
    m.tube("Bronzo",[(0,-.056,.088),(0,-.064,-.011)],[.005,.013],7)
    anello(m,"Verderame",(0,-.069,-.039),Y,.034,.007,18)
    return girato(m,(0,0,0),pi*.5)


def corona_ritrovata():
    return girato(corona(),(0.,0.,0.),0.,(.888,)*3)


FABBRICA=(statua,fregio,corona_ritrovata)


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
