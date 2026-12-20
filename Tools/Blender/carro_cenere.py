"""Carro del sale di Soglia e sale minerale per il mercato.

Un unico cassone, un solo tipo di assale montato due volte. In metri.
Asse longitudinale locale Y, timone verso Y negativa. La geometria si
appoggia al punto mediano fra i contatti delle ruote con il selciato.
"""
import argparse
from hashlib import sha256
from math import cos, sin, tau
import random
from pathlib import Path

from varn_pietra import Stone, PALETTE, add, sub, mul, unit, dot, cross, length
from varn_pietra import _png, _octave, X, Y, Z

PALETTE.update({
    "Quercia": ((.275,.137,.065),.012,.81,None),
    "Tavola": ((.389,.232,.124),.017,.76,None),
    "Catrame": ((.079,.044,.035),.044,.89,None),
    "Ferro": ((.097,.103,.106),.76,.46,None),
    "Ruggine": ((.251,.095,.047),.57,.64,None),
    "Corda": ((.54,.399,.223),.015,.87,None),
    "Guado": ((.047,.098,.105),.01,.964,None),
})


def timber(n=256):
    # La venatura è periodica sui due assi. Nelle tavole U descrive la
    # sezione del legno mentre V segue le fibre dal mozzo fino al cerchio.
    rng = random.Random(70541)
    noise = [0.]*(n*n)
    for freq,w in ((2,.65),(5,.33),(13,.18),(32,.09),(93,.062)):
        _octave(rng,n,freq,noise,w)
    heights,colour,normals = [],bytearray(),bytearray()
    for i,f in enumerate(noise):
        x,y = (i%n)/n,(i//n)/n
        center = 13*x+.31*sin(tau*y)+.29*sin(2*tau*y)+.67*f
        band = abs(sin(tau*center))**.35
        grain = abs(sin(3*tau*center+f*.42))**.39
        crack = max(0.,1.-17.*abs(sin(tau*(3*x+.12*f))))**1.5
        h = f*.42 + .18*band + .21*grain - .22*crack + rng.uniform(-.041,.041)
        heights.append(h)
        v = max(48,min(249,int(131+h*118)))
        colour.extend((v+3,v,max(0,v-5)))
    for i,h in enumerate(heights):
        x,y = i%n,i//n
        dx = heights[y*n+(x-1)%n]-heights[y*n+(x+1)%n]
        dy = heights[((y-1)%n)*n+x]-heights[((y+1)%n)*n+x]
        normals.extend(round(127.5*(1+v)) for v in unit((dx*.854,dy*.854,1.)))
    return _png(n,colour),_png(n,normals)


def board(m, mat, p, q, wide, thick, up=Z, chamfer=.005, end=.97):
    """Trave tagliata a mano, con spigoli smussati ed estremità rastremate."""
    axis = unit(sub(q,p))
    u = unit(cross(axis,up))
    v = cross(axis,u)
    a,b = wide*.5,thick*.5
    k = min(a*.46,b*.46,chamfer)
    section = ((a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k),(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k))
    rings = [[add(base,add(mul(u,r*x),mul(v,r*y))) for x,y in section] for base,r in ((p,1.),(q,end))]
    m._surface(mat,rings,[0.,length(sub(q,p))],1.6,faceted=True)


def hoop(m, mat, center, axis, radius, wide, thickness, count=32):
    """Fascia richiusa su se stessa senza tappi in coincidenza."""
    normal = unit(axis)
    u = Z if abs(dot(normal,Z))<.01 else X
    v = cross(normal,u)
    ps,ns,uv,ids = m.parts[mat]
    hw,th = wide*.5,thickness*.5
    sides = ((-hw,th),(hw,th),(hw,-th),(-hw,-th))
    for k,(x,z) in enumerate(sides):
        nx,nz = sides[(k+1)%4]
        start = len(ps)
        for j in range(count+1):
            a = tau*j/count
            rad = add(mul(u,cos(a)),mul(v,sin(a)))
            edge_normal = unit(add(mul(rad,nx-x),mul(normal,z-nz)))
            for t,(dx,dz) in enumerate(((x,z),(nx,nz))):
                ps.append(add(center,add(mul(rad,radius+dz),mul(normal,dx))))
                ns.append(edge_normal)
                uv.append((t*.21,2*j/count))
        for j in range(count):
            a = start+2*j
            ids.extend((a,a+2,a+1,a+1,a+2,a+3))


def axle():
    m = Stone("AsseDelSale")
    m.tube("Catrame",[(-.904,0.,0.),(.904,0.,0.)],.066,10,axis=Y,rough=.004,tile=.8)
    for d in (-1,1):
        p = (.82*d,0.,0.)
        # Raggio esterno di 60 centimetri compreso il cerchione di ferro.
        hoop(m,"Quercia",p,X,.535,.102,.102,40)
        hoop(m,"Ferro",p,X,.586,.116,.028,40)
        hoop(m,"Ruggine",(.871*d,0.,0.),X,.549,.012,.027,40)
        m.tube("Quercia",[(d*x,0.,0.) for x in (.69,.723,.81,.9,.935)],
               [.115,.131,.148,.135,.098],14,axis=Y,rough=.014)
        m.tube("Ferro",[(d*.898,0.,0.),(d*.924,0.,0.)],.137,16,axis=Y)
        m.tube("Bronzo",[(d*.9,0.,0.),(d*.962,0.,0.)],.063,8,axis=Y,sharp=.67)
        for i in range(10):
            a = (i+.31)*tau/10
            r = (0.,cos(a),sin(a))
            board(m,"Quercia" if i%3 else "Tavola",add(p,mul(r,.084)),add(p,mul(r,.521)),
                  .068,.064,up=X,end=.69)
            k = add(p,mul(r,.534))
            m.tube("Ferro",[add(k,(.044*d,0,0)),add(k,(.071*d,0,0))],.019,6,axis=Y,rough=.012)
        for dx in (.415,.476):
            m.tube("Ferro",[(d*(dx-.016),0.,0.),(d*(dx+.016),0.,0.)],.081,9,axis=Z)
    return m


def keg(m, p):
    def at(x,y,h):
        return add(p,(x,y,h))
    profile = ((0.,.243),(.072,.253),(.302,.281),(.431,.286),(.641,.272),(.778,.244),(.816,.239))
    m.form("Quercia",[(p[0],p[1],p[2]+z,r,r) for z,r in profile],16,rough=.007,tile=.98)
    m.tube("Tavola",[at(0.,0.,.801),at(0.,0.,.822)],.222,16,rough=.01)
    for k in range(16):
        a = tau*k/16
        m.tube("Catrame",[at(r*cos(a),r*sin(a),h) for h,r in profile],.0045,4,axis=Y,rough=.011)
    for r,h in ((.253,.072),(.283,.34),(.279,.552),(.255,.744)):
        hoop(m,"Ferro",at(0.,0.,h),Z,r+.003,.038,.014,24)
    m.tube("Catrame",[at(.103,-.063,.814),at(.103,-.063,.842)],.021,8)


def bag(m,x,y,h):
    m.form("Corda",[(x,y,.896+h*z,rx*.797,ry) for z,rx,ry in
           ((0.,.191,.206),(.102,.234,.238),(.63,.243,.231),(.88,.183,.156),(.953,.073,.065),
            (1.,.049,.047),(1.095,.139,.11))],12,sharp=.73,rough=.062,tile=.75)
    hoop(m,"Catrame",(x,y,.896+h),Z,.054,.047,.018,12)
    m.tube("Corda",[(x,y-.054,.896+h),(x+.063,y-.21,.864+h),(x+.166,y-.235,.754+h)],
           [.016,.013,.008],5)


def cloth(m):
    # Il telo si incurva sotto i due legacci. La parte inferiore rimane
    # aperta e all'interno del cassone, lontano dai cerchi delle ruote.
    levels = ((-.574,1.203),(-.538,1.419),(-.44,1.612),(-.26,1.687),(0.,1.726),
              (.26,1.661),(.456,1.548),(.516,1.442),(.547,1.156))
    pts,ns,uv,ids = m.parts["Guado"]
    yrows = 17
    for j in range(yrows):
        y = -.516+.813*j/(yrows-1)
        w = (.064 if j in (3,12) else .027 if j in (2,4,11,13) else 0.)
        for k,(x,z) in enumerate(levels):
            pts.append((x+.015*sin(k+j),y,z-w+.024*sin(1.71*k+j*1.14)-.035*cos(1.3*j)))
            ns.append((0.,0.,0.))
            uv.append((k/8.,j/16.))
    for j in range(yrows-1):
        for k in range(len(levels)-1):
            a = j*len(levels)+k
            b = a+len(levels)
            for ii in ((a,a+1,b),(a+1,b+1,b)):
                normal = cross(sub(pts[ii[1]],pts[ii[0]]),sub(pts[ii[2]],pts[ii[0]]))
                ids.extend(ii)
                for q in ii:
                    ns[q] = add(ns[q],normal)
    ns[:] = [unit(n) for n in ns]
    for j in (0,3,12,yrows-1):
        path = [add(v,mul(q,.023)) for v,q in zip(pts[j*9:j*9+9],ns[j*9:j*9+9])]
        if j in (3,12):
            m.tube("Corda",[(-.619,path[0][1],.917),*path,(.619,path[-1][1],.917)],
                   .017,6,axis=Y,rough=.067)
        else:
            m.tube("Catrame",path,.012,5,axis=Y)


def body():
    m = Stone("CarroDelSale")
    # Traverse e selle sopra i due assali. Larga meno della distanza fra i mozzi.
    for d in (-1,1):
        for side in (-1,1):
            x,y = .436*d,.8*side
            board(m,"Catrame",(x,y-.107,.663),(x,y+.107,.663),.143,.161)
            board(m,"Ferro",(x,y-.083,.682),(x,y+.083,.682),.156,.123)
        board(m,"Quercia",(d*.44,-1.34,.754),(d*.44,1.36,.754),.154,.154)
        board(m,"Catrame",(-.682,d*.8,.797),(.682,d*.8,.797),.124,.122)
        board(m,"Quercia",(d*.314,-.81,.796),(d*.15,-2.974,.621),.092,.107,end=.77)
        board(m,"Ferro",(d*.163,-2.839,.634),(d*.148,-2.979,.621),.094,.101)
    board(m,"Ferro",(-.237,-2.9,.627),(.237,-2.9,.627),.063,.068)
    hoop(m,"Ferro",(0.,-2.988,.628),Z,.072,.036,.027,16)
    for j in range(8):
        x = -.574+j*.164
        board(m,"Quercia" if j%3 else "Tavola",(x,-1.309,.861),(x,1.305,.861),
              .158,.075,end=1.)
    for d in (-1,1):
        for y in (-1.19,-.377,.388,1.19):
            board(m,"Catrame",(d*.622,y,.826),(d*.682,y,1.524),.079,.077,up=Y)
            for z in (.916,1.293,1.452):
                m.tube("Ferro",[(d*.666,y,z),(d*.737,y,z)],.021,7,axis=Z)
        for k in range(4):
            h = .95+k*.145
            x = d*(.645+.014*k)
            board(m,"Quercia" if k%2 else "Tavola",(x,-1.287,h),(x,1.287,h+.012*sin(2*k)),
                  .13,.046,up=X,end=1.)
            board(m,"Tavola" if k==1 else "Quercia",(-.616,d*1.23,h),(.616,d*1.23,h),
                  .13,.042,up=Y,end=.99)
        board(m,"Catrame",(d*.685,-1.315,1.499),(d*.685,1.315,1.499),.09,.068)
        for y in (-1.18,1.18):
            board(m,"Ferro",(d*.702,y,.884),(d*.719,y,1.497),.087,.029,up=X)
    for x in (-.299,.299):
        keg(m,(x,.812,.899))
    for x,y,h in ((-.398,-.881,.66),(0.,-.899,.55),(.39,-.867,.64),
                  (-.193,.021,.517),(.207,.026,.532),(-.24,-.342,.516)):
        bag(m,x,y,h)
    cloth(m)
    return m


def build(root):
    folder = Path(root)/"OggettiDungeon"/"Cenere"
    folder.mkdir(exist_ok=True,parents=True)
    material = timber()
    for mesh in (body(),axle()):
        dest = folder/(mesh.name+".glb")
        blob = mesh.export(material)
        if dest.exists():
            if dest.read_bytes()!=blob:
                raise FileExistsError(dest)
        else:
            with dest.open("xb") as file:
                file.write(blob)
        coords = [ps[i] for ps,_,_,ids in mesh.parts.values() for i in ids]
        low,high = [tuple(round(fn(axis),4) for axis in zip(*coords)) for fn in (min,max)]
        print(mesh.name,len(coords)//3,"triangoli",low,high,sha256(blob).hexdigest()[:20])


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cartella", type=Path)
    build(parser.parse_args().cartella)
