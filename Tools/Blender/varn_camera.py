"""Camera del cuore di Varn. Saltare alla fine del file per la produzione.

Stesse unità, stessa pietra e stesso asse verticale del colosso all'esterno.
La terza vena è vicina all'arrivo. La curva si scosta dalla visuale sopra
il fianco del personaggio. Le linee al suolo vanno dalla vena al cuore.
"""
import argparse
from hashlib import sha256
from math import cos, sin, tau, hypot
from pathlib import Path

from varn_pietra import Stone, X, Y, Z, add, sub, mul, spot, grain, unit, cross

PI = tau*.5
HALF = tau*.25
PULSE = (0., 9., 2.)
ANGLES = tuple(.5+tau*k/3 for k in range(3))


def polar(angle, r, z):
    return cos(angle)*r, sin(angle)*r, z


def local(origin, angle, xyz):
    x, y, z = xyz
    return add(origin, (cos(angle)*x-sin(angle)*y, sin(angle)*x+cos(angle)*y, z))


def arc(m, material, center, radius, width, height, start, end, samples, sections=6):
    path = [add(center, polar(start+(end-start)*i/samples, radius, height)) for i in range(samples+1)]
    m.tube(material, path, width, sections, axis=Z, rough=.012, tile=1.6)


def polish(m, material, z, radius):
    # Il disco di basalto riveste il pavimento portante. Le UV seguono i metri.
    pts, normals, uv, ids = m.parts[material]
    base = len(pts)
    pts.append((0., 0., z))
    count = 96
    pts.extend(polar(tau*j/count, radius, z) for j in range(count))
    normals.extend([Z]*(count+1))
    uv.extend((x/3.6, y/3.6) for x, y, _ in pts[base:])
    for j in range(count):
        ids.extend((base, base+1+j, base+1+(j+1)%count))


def vault(m):
    # Si vede la faccia interna della montagna. Il coperchio inferiore è
    # completamente sotto il pavimento di collisione.
    m.form("Carbone", [(0., 0., z, r, r) for z, r in (
        (-1.6, 19.8), (.23, 19.7), (2., 19.6), (4.7, 19.85), (6.6, 19.43),
        (9.5, 18.7), (11.4, 17.7), (13.7, 16.4), (15.3, 14.3),
        (16.9, 11.6), (18.7, 7.3), (19.9, 3.5), (20.2, 1.15))],
        96, rough=.018, tile=3.1)
    _, normals, _, ids = m.parts["Carbone"]
    normals[:] = [mul(n, -1) for n in normals]
    ids[1::3], ids[2::3] = ids[2::3], ids[1::3]
    polish(m, "Basalto", .012, 20.25)

    for i in range(16):
        a = i*tau/16+.071
        # Le costole affiorano da sedici vertebre e accompagnano l'occhio
        # verso l'anello di sale alla sommità.
        bend = sin(i*11.8)*.031
        path = [polar(a+turn+bend, r, z) for r, z, turn in (
            (19.05,-.65,0), (18.95,.7,0), (18.8,1.3,.005), (18.63,2.1,.009),
            (18.88,4.2,.015), (18.37,7.1,.02), (17.63,9.1,.031), (16.65,11.3,.05),
            (15.1,13.,.056), (12.7,14.95,.08), (9.7,16.45,.099),
            (6.4,17.74,.116), (3.45,18.3,.131), (1.7,18.6,.15))]
        widths = [(r, r*.82) for r in (1.12,1.16,1.23,.76,.62,.58,.67,.91,.85,.77,.71,.55,.42,.24)]
        m.tube("Osso", path, widths, 10, axis=polar(a,1,0), rough=.054, sharp=.85, tile=2.)
        m.tube("Torre", [add(p, polar(a, -.72*r[0], -.51*r[1])) for p,r in zip(path,widths)],
               [r[0]*.37 for r in widths], 7, axis=polar(a,1,0), rough=.07)
        m.tube("Basalto", [polar(a+bend, r, z) for r,z in ((19.16,-.84),(19.08,.38),
                (19.08,1.51),(18.93,2.25),(18.91,2.5))],
               [(1.26,1.93),(1.3,1.92),(1.1,1.54),(.88,.96),(.8,.71)], 9,
               axis=polar(a,1,0), sharp=.67, rough=.052, faceted=True)
        for side in (-1, 1):
            # La corteccia minerale si è spaccata al piede di ogni costola.
            b = a+bend+side*.084
            extent = (3.24+2.25*sin(i*7.7+side*.96))
            m.spur("Sale" if (i+side)%3==0 else "Torre", polar(b, 18.73, -.32),
                   polar(b+side*.038,18.53,extent), .65, lean=polar(b,-.12,.1))
            j = 7+(i+side)%3
            p = path[j]
            m.spur("Osso", add(p, polar(a, .04, .36)),
                   add(p, polar(a+side*.84, -1.73, -2.74-.37*sin(i*3.1))), .51)
        # Fessure dorate delle vene antiche, tenute in alto per distinguerle
        # dai tre vasi che il giocatore può effettivamente aprire.
        ray = [polar(a+.198+.045*sin(i+.94*j), r, z) for j,(r,z) in enumerate((
            (19.25,2.1),(19.3,4.),(19.45,6.1),(18.5,9.),(17.37,11.),(15.27,13.7),
            (12.81,15.7),(9.05,17.53),(6.,18.5),(3.,18.8)))]
        m.tube("Bronzo", ray, [.06,.21,.23,.17,.23,.27,.25,.22,.21,.07], 6)
        if i%2:
            m.tube("Vena", [add(p, polar(a, -.19,-.09)) for p in ray[3:]],
                   [.033,.11,.058,.081,.052,.09,.04], 5)
    arc(m,"Sale",(0,0,0),2.52,.46,18.45,0.,tau,48,9)
    arc(m,"Bronzo",(0,0,0),2.62,.178,18.08,0.,tau,48)
    m.bulb("Occhio",(0.,0.,18.94),(2.33,2.33,.68),20,6)
    for i in range(16):
        a = i*tau/16
        m.spur("Sale",polar(a,2.43,18.53),polar(a,1.83,17.22-.68*cos(i*4.77)),.25)


def floor_marks(m):
    # Tre cerchi spezzati. Il bordo è molto sottile per non coprire i piedi.
    for i in range(24):
        a = tau*i/24
        for radius,material,width,z in ((16.77,"Torre",.067,.022),(16.53,"Bronzo",.033,.027),
                                        (12.83,"Carbone",.046,.026)):
            arc(m,material,(0,0,0),radius,width,z,a+.009,a+tau/24-.009,4,5)
    for i in range(7):
        a = tau*i/7-.205
        arc(m,"Bronzo",(0,0,0),3.29,.061,.041,a-.39,a+.39,8,6)
        arc(m,"Carbone",(0,0,0),3.04,.074,.025,a-.38,a+.38,8,5)
        m.tube("Sale",[polar(a-.048,3.53,.023), polar(a,3.18,.032), polar(a+.048,3.53,.023)],
               [.022,.062,.025], 5, axis=Z)
        m.tube("Carbone",[polar(a,3.71,.022),polar(a+.07,5.68,.016),
                          polar(a-.044,7.7,.015),polar(a,9.52,.016)], [.061,.046,.078,.018], 5,axis=Z)
    for a in ANGLES:
        p = polar(a,13.,0.)
        # Il basamento e la vena calcificata restano anche dopo il taglio.
        for r, z, mat in ((.73,.11,"Carbone"),(.84,.043,"Bronzo")):
            arc(m,mat,p,r,z,.034,0.,tau,18)
        for i in range(4):
            q = a+i*HALF
            m.spur("Basalto",add(p,polar(q,.36,-.043)),add(p,polar(q,.54,.42+.14*sin(i*5.87))), .152)
        h = PULSE[:2]+(0.,)
        length = hypot(p[0]-h[0],p[1]-h[1])
        vec = unit(sub(h,p))
        side = cross(Z,vec)
        for sign in (-1,1):
            path = []
            for j in range(29):
                t = j/28
                w = .291*sign+.26*sin(t*16)*sin(PI*t)
                path.append(add(add(p,mul(vec,length*t)),add(mul(side,w),(.0,.0,.028))))
            m.tube("Carbone", path, (.053 if sign>0 else .077), 5, axis=Z, rough=.064)


def nest(m):
    # Il cuore resta nella sua gabbia minerale. Bruciata o svuotata la parte
    # centrale, la differenza tra le scelte si legge dallo stesso punto.
    p = PULSE
    for i in range(9):
        a = i*tau/9+.04
        path = [add(p,polar(a+rot,r,z)) for r,z,rot in (
            (.42,-2.14,-.17),(.97,-1.89,-.12),(1.48,-1.71,-.04),(1.81,-1.35,0),
            (2.,-.8,.052),(2.13,-.27,.086),(2.11,.16,.124))]
        m.tube("Torre",path,[.38,.33,.32,.28,.19,.115,.041],8,rough=.052,faceted=True)
        if sin(a)>.03:
            m.tube("Osso",[path[4],path[5],path[6], add(p,polar(a+.12,2.24,1.4)),
                           add(p,polar(a+.24,1.87,2.64)),add(p,polar(a+.31,1.09,3.55))],
                   [.26,.31,.26,.23,.17,.072],7,rough=.04)
    for r, z, size, material in ((1.38,-1.75,.15,"Carbone"),(1.69,-1.64,.073,"Bronzo"),
                                  (1.95,-1.91,.083,"Osso"),(2.27,-1.965,.053,"Bronzo")):
        arc(m,material,p,r,size,z,0.,tau,32,8)
    m.form("Carbone",[(0.,9.,z,r,r) for z,r in ((-.17,1.87),(.21,1.7),(.43,1.33),(.71,.64))],
           16,sharp=.85,rough=.05)
    # Il grande arco posteriore è libero al centro. La figura di Abel può
    # comparire al suo posto consueto, cinque metri e mezzo davanti all'altare.
    for d in (-1,1):
        m.tube("Basalto",[(d*x,y,z) for x,y,z in ((3.83,15.,-.2),(3.75,15.38,1.7),(4.1,15.25,4.3),
            (4.,14.,7.34),(3.6,12.5,9.3),(2.1,11.2,10.6),(.07,10.78,11.73))],
            [1.32,1.13,.77,.68,.55,.44,.28],10,axis=Y,faceted=True)
        for i in range(5):
            m.spur("Sale",(d*4.,14.13+i*.24,7.65-i*1.1),
                   (d*(2.08-.1*i),13.3+i*.32,7.9-i*1.2),.36,lean=(0.,-.25,-.28))
        m.tube("Vena",[(d*x,y,z) for x,y,z in ((.84,10.1,3.34),(1.09,10.66,4.58),
                 (2.1,10.45,5.84),(2.49,10.86,8.34),(1.92,10.65,10.44),(.07,10.6,11.6))],
               [.092,.134,.116,.14,.112,.073],7)
    for i in range(12):
        a = tau*i/12
        m.spur("Basalto",add(p,polar(a,1.46,-1.92)),add(p,polar(a,1.25,-1.08+.31*sin(i*2.7))),.24)


def chamber():
    m = Stone("VarnCatino")
    vault(m)
    floor_marks(m)
    nest(m)
    return m


def artery():
    m = Stone("VarnArteria")
    # Nel riferimento locale X si allontana dal centro. Y negativa libera
    # la visuale dal lato della schiena al primo passo del personaggio.
    path = [(0.,0.,-1.28),(.03,.01,-1.03),(.0,-.074,-.57),(.02,-.158,-.26),
            (.15,-.421,.095),(.38,-.88,.55),(.78,-1.27,.99),(1.44,-1.54,1.56),
            (2.12,-1.57,2.1),(2.73,-1.43,2.96),(3.96,-1.2,3.98),(5.09,-.87,5.25),(6.66,-.41,6.1)]
    radii = [.395,.365,.282,.31,.361,.39,.45,.43,.365,.32,.31,.49,.59]
    m.tube("Vena",path,radii,13,axis=Y,rough=.052,sharp=.85,twist=.26)
    for i in range(6):
        points = []
        for j,(p,r) in enumerate(zip(path,radii)):
            t = unit(sub(path[min(len(path)-1,j+1)],path[max(0,j-1)]))
            a = tau*i/6+sin(j*.51)*.48+j*.31
            u = unit(cross(t,Y))
            v = cross(t,u)
            points.append(add(p,add(mul(u,r*.96*cos(a)),mul(v,r*.96*sin(a)))))
        if i%2:
            m.tube("Carbone",points,[r*.26 for r in radii],6,rough=.08)
        else:
            m.tube("Occhio",points,[r*.093 for r in radii],5,rough=.044)
    for s in (-1,1):
        m.tube("Vena",[path[7],(2.3,-1.7+s*.51,2.32),(2.91,s*1.63-.9,3.06),
                    (3.74,s*1.94-.43,3.3),(4.36,s*2.83,3.85),(6.17,s*3.13,5.79)],
               [.24,.25,.185,.13,.12,.086],7,axis=Y)
    m.spur("Fiamma",(-.265,-.16,-.33),(-.401,-.37,.162),.063)
    return m


def feed():
    m = Stone("VarnAfflusso")
    # Dieci metri locali, da scalare solo lungo X. La rete si ritira insieme
    # alla vena quando il suo attore viene nascosto.
    for i in (-1,0,1):
        path = []
        radii = []
        for j in range(41):
            t = j/40
            y = .26*sin(t*16)*sin(PI*t)+i*(.145+.043*sin(t*25))
            path.append((10.*t,y,.047+.009*cos(t*tau*9)))
            radii.append((.034 if i else .073)*(.75+.25*sin(PI*t*7)**2))
        m.tube("Vena" if i else "Occhio",path,radii,6,axis=Z,rough=.04)
    for j in range(4):
        x = 1.65+j*1.92
        y = .26*sin(x*1.6)*sin(PI*x*.1)
        m.tube("Bronzo",[(x-.26,y-.27,.044),(x,y,.089),(x-.26,y+.27,.044)],
               [.023,.054,.023],5,axis=Z)
    return m


def heart():
    m = Stone("VarnCuore")
    # Due ventricoli uniti, orientati rispetto all'apice. La superficie
    # conserva inserti di sale bianco tra le lastre di ossidiana rossa.
    for side in (-1,1):
        rows = [(.25,.08,-1.59,.111,.16),(.18,.03,-1.3,.33,.41),(.02,0.,-.89,.59,.63),
                (-.05,0.,-.52,.67,.85),(-.09,-.06,-.071,.81,.97),(-.12,-.13,.37,.83,.97),
                (-.15,-.04,.81,.77,.91),(-.13,.02,1.18,.63,.66),(-.18,.072,1.44,.36,.33),
                (-.21,.085,1.49,.21,.17)]
        m.form("Veste",[(x+s*side*.82,y,z+side*.11*s,s,t) for x,y,z,s,t in rows],
               16,rough=.051,sharp=.895)
        p = [(x*side,y,z) for x,y,z in ((.22,.05,.29),(.55,.29,.88),(.85,.35,1.27),
                                       (.95,.44,1.57),(.98,.56,1.78),(1.42,.83,1.93))]
        m.tube("Carbone",p,[.49,.454,.34,.29,.34,.305],10)
        m.tube("Occhio",[(x,y-.295,z+.055) for x,y,z in p[2:]], [.095,.08,.102,.056],7)
        for k in range(4):
            path = []
            for j,(x,y,z,rx,ry) in enumerate(rows):
                theta = .04+.49*k+.093*sin(j*1.7+k*41)+.29*sin(z*1.4)
                path.append((x+side*rx*(.82+sin(theta)),y-ry*cos(theta),z+side*.11*rx))
            m.tube("Vena",path,[.05,.076,.094,.12,.11,.14,.132,.068,.084,.06],8,axis=X,rough=.095)
            if k!=2:
                m.tube("Occhio",[(x,y-.105,z) for x,y,z in path[1:-1]], [.026,.047,.046,.062,.047,.031,.053,.019],
                       5,rough=.081)
        for k in range(6):
            a = k/5.
            p = (side*(1.17-.38*a), .13+.17*sin(a*8), -.38+a*1.37)
            m.spur("Basalto",p,add(p,(side*(.4+.12*sin(2*k)),.1,.7+.14*k)),.18,lean=(side*.05,-.13,.02))
    # L'arco superiore ritorna indietro dietro le due metà, come un'ansa.
    m.tube("Vena",[(.03,-.05,.42),(.18,-.34,1.21),(.25,-.2,1.67),
            (.18,-.07,1.96),(-.13,.05,2.09),(-.44,.25,1.95),(-.43,.59,1.69),(-.34,.83,.52)],
           [.44,.38,.31,.31,.33,.31,.27,.25],12,axis=X,rough=.035)
    m.tube("Occhio",[(.33,-.74,.94),(.31,-.67,1.32),(.366,-.44,1.68),(.18,-.36,2.04),
                      (-.15,-.154,2.31),(-.44,.15,2.23),(-.61,.39,1.66)],
           [.077,.056,.065,.09,.052,.044,.022],7)
    m.tube("Carbone",[(.258,-.18,-1.46),(.09,-.65,-.95),(-.04,-.91,-.44),(-.16,-1.017,.12),
            (-.13,-1.11,.47),(-.34,-.9,.97),(-.18,-.37,1.47)], [.042,.11,.102,.14,.16,.13,.075],7)
    for k in range(5):
        a = k*tau/5
        m.spur("Sale",add((-.19,-1.14,.28),polar(a,.061,0.)),
               (-.19+.44*cos(a),-1.23,.28+.44*sin(a)),.067)
    m.bulb("Occhio",(-.19,-1.125,.28),(.24,.23,.26),12,7)
    m.bulb("Fiamma",(-.19,-1.331,.28),(.12,.06,.12),10,5)
    return m


def cinders():
    m = Stone("VarnTizzone")
    # Conseguenza della scelta Brucia. Le crepe restano accese fra le braci.
    m.form("Carbone",[(.12,0.,-1.61,.31,.4),(.05,0.,-1.39,.66,.68),(.0,.13,-1.11,1.03,.82),
                       (-.08,.14,-.38,1.16,.83),(-.21,.26,-.04,.98,.67),(-.11,.31,.17,.56,.47)],
           13,rough=.082,sharp=.84)
    for i in range(13):
        a = tau*i/13+.31
        direction = a+.28
        height = .54+.71*cos(i*4.8)
        m.spur("Carbone",polar(a,.68,-1.29),polar(direction,1.35,height),.37,lean=polar(a,.16,.09))
        m.tube("Occhio" if i%3 else "Fiamma",[polar(a,.96,-1.22),polar(a+.05,1.19,-.86),
                polar(a+.15,1.28,-.48+.2*height),polar(direction,1.39,height-.08)],
               [.056,.048,.077,.022],5,rough=.074)
        if i%2:
            m.spur("Vena",polar(a,.44,-.45),polar(a+.35,.99,1.09+.45*sin(i)),.19,lean=polar(a+.7,.43,.0))
    return m


def parts():
    return chamber(), artery(), feed(), heart(), cinders()


def build(destination):
    directory = Path(destination)/"OggettiDungeon"/"Cenere"
    directory.mkdir(exist_ok=True, parents=True)
    grain_maps = grain()
    total = 0
    for model in parts():
        data = model.export(grain_maps)
        path = directory/(model.name+".glb")
        if path.exists() and path.read_bytes() != data:
            raise FileExistsError(path)
        if not path.exists():
            with path.open("xb") as file:
                file.write(data)
        triangles = sum(len(p[3])//3 for p in model.parts.values())
        total += triangles
        coords = [pos[k] for pos,_,_,index in model.parts.values() for k in index]
        low, high = [tuple(round(fn(axis),3) for axis in zip(*coords)) for fn in (min,max)]
        print(f"{model.name} {triangles} triangoli {low} {high} {sha256(data).hexdigest()[:16]}")
    print("Camera di Varn,",total,"triangoli")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destinazione", type=Path, help="Cartella Arte per importa_arte.ps1")
    build(parser.parse_args().destinazione)
