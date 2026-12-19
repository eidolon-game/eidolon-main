"""BalestraCenere. Uso: python -B balestra_cenere.py CARTELLA_GLB

Oggetto scenico statico per La Gola. Modellazione in mm, esportazione in metri.
+X apertura, +Y punta, +Z dorso. La presa principale e' centrata in (0,0,0).
"""
import argparse
import hashlib
import json
from math import cos, sin, tau, hypot, dist, exp
from pathlib import Path
from random import Random
import struct
import zlib

NAME = "BalestraCenere"
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
WOOD, IRON, EDGE, HIDE, GOLD, CORD, VANE = range(7)
# Nome, base sRGB, rugosita', metallico, dimensioni fisiche della ripetizione.
MATS = [
    ("Frassino_scuro", (111,70,43), .64, 0, 402,162),
    ("Ferro_brunito", (68,72,78), .49, .85, 180,90),
    ("Filo_vivo", (178,178,164), .32, .94, 126,63),
    ("Cuoio_bruno", (95,48,30), .71, 0, 126,76),
    ("Ottone_ossidato", (172,124,61), .49, .76, 110,64),
    ("Canapa_cerata", (195,168,124), .82, 0, 32,16),
    ("Impennaggio_granata", (119,38,28), .68, 0, 76,38),
]


def add(a,b):
    return tuple(i+j for i,j in zip(a,b))


def sub(a,b):
    return tuple(i-j for i,j in zip(a,b))


def mul(a,k):
    return tuple(i*k for i in a)


def cross(a,b):
    x,y,z = a
    u,v,w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def unit(a):
    return mul(a,1/hypot(*a))


def png(w,h,data):
    def chunk(tag, b):
        return struct.pack(">I",len(b))+tag+b+struct.pack(">I",zlib.crc32(tag+b))
    scan = b"".join(b"\0"+data[k:k+3*w] for k in range(0,len(data),3*w))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))
            + chunk(b"IDAT",zlib.compress(scan,6)) + chunk(b"IEND",b""))


def maps(m):
    """Trame ripetibili. La patina modifica anche la risposta alla luce."""
    _,rgb,rough,metal,_,_ = MATS[m]
    rng = Random(7493+m)
    w,h = (384,160) if m == WOOD else (160,80)
    albedo, mr = bytearray(), bytearray()
    for j in range(h):
        y = tau*j/h
        for i in range(w):
            x = tau*i/w
            grain = rng.gauss(0,1)
            cloud = .5*sin(3*x+2*y+sin(5*y)) + .3*sin(7*y-5*x) + .2*sin(13*x+11*y)
            ox = 0
            if m == WOOD:
                a = y+.043*sin(x+2*y)+.018*cos(3*x-y)
                r = 9*(x-3.1)**2+5*(y-2.8)**2
                a += (y-2.8)*1.3*exp(-r)
                f = 13*a + .73*sin(5*a-x) + .46*cos(9*a+x)
                shade = (13*sin(f)-27*max(0,cos(f))**10 + 7*cos(4*f)
                         + 7*grain + 12*cloud - 36*exp(-2*r))
            elif m == HIDE:
                shade = 14*cloud+10*grain-24*max(0,cos(14*x+4*sin(7*y)+sin(9*x)))**24
            elif m in (CORD,VANE):
                shade = 18*cos((8 if m == CORD else 22)*x-5*y)+6*grain
            else:
                scratch = max(0,cos(26*y+.16*sin(2*x)))**18
                shade = 11*cloud+6*grain+23*scratch*max(0,cos(x*4+y))
                if m == GOLD:
                    ox = min(1,max(0,cloud+.11*grain-.27)*1.5)
            for base,k,patina in zip(rgb,(1,.86,.72),(50,99,86)):
                albedo.append(max(5,min(250,round((base+shade*k)*(1-ox)+patina*ox))))
            mr.extend((255,max(30,min(252,round(rough*255-.68*shade+ox*69))),
                       round(metal*255*(1-.82*ox))))
    return png(w,h,albedo),png(w,h,mr)


def bevel(w,h,d):
    a,b=w/2,h/2
    assert 0<d<min(a,b)
    return [(-a+d,-b),(a-d,-b),(a,-b+d),(a,b-d),
            (a-d,b),(-a+d,b),(-a,b-d),(-a,-b+d)]


def oval(a,b,n,phase=0):
    return [(a*cos(tau*j/n+phase), b*sin(tau*j/n+phase)) for j in range(n)]


class Model:
    def __init__(self):
        self.batches = [([],[],[],[]) for _ in MATS]
        self.rng = Random(715)

    def loft(self,m,sections,u,v,trim=None):
        """Sezioni convesse, perpendicolari a u x v. UV longitudinali e bordi netti."""
        rings = [[add(p,add(mul(u,x),mul(v,y))) for x,y in profile] for p,profile in sections]
        n=len(rings[0])
        off=(self.rng.random(),self.rng.random())
        cache={}
        def face(mat,points,st):
            pos,norm,uv,idx=self.batches[mat]
            a,b,c=points[:3]
            normal=unit(cross(sub(b,a),sub(c,a)))
            indices=[]
            for p,(s,t) in zip(points,st):
                key=mat,p,normal,s,t
                if key not in cache:
                    cache[key]=len(pos)
                    pos.append(mul(p,.001))
                    norm.append(normal)
                    uv.append((off[0]+s/MATS[mat][4],off[1]+t/MATS[mat][5]))
                indices.append(cache[key])
            idx.extend(indices[:3])
            if len(points)==4:
                idx.extend((indices[0],indices[2],indices[3]))
        # Perimetro della sezione maggiore per evitare stiramenti sulle rastremature.
        arcs=[0.]
        for j in range(n):
            arcs.append(arcs[-1]+max(dist(r[j],r[(j+1)%n]) for r in rings))
        s=0.
        for i,(r,q) in enumerate(zip(rings,rings[1:])):
            end=s+dist(sections[i][0],sections[i+1][0])
            for j in range(n):
                k=(j+1)%n
                face((trim or {}).get(j,m), (r[j],r[k],q[k],q[j]),
                     ((s,arcs[j]),(s,arcs[j+1]),(end,arcs[j+1]),(end,arcs[j])))
            s=end
        for i in (0,-1):
            for j in range(1,n-1):
                order=(0,j+1,j) if i==0 else (0,j,j+1)
                face(m,[rings[i][k] for k in order],[sections[i][1][k] for k in order])

    def along(self,m,rows,trim=None):
        # y, centro z, larghezza X, altezza Z, smusso, eventuale centro x.
        self.loft(m,[((x[0] if x else 0,y,z),bevel(h,w,b))
                     for y,z,w,h,b,*x in rows],Z,X,trim)

    def rod(self,m,p,q,r,n=8,tip=None):
        axis=unit(sub(q,p))
        u=unit(cross(Y if abs(axis[1])<.9 else Z,axis))
        v=cross(axis,u)
        t=r if tip is None else tip
        self.loft(m,[(p,oval(r,r,n)),(q,oval(t,t,n))],u,v)

    def band(self,m,y,z,w,h,length):
        self.loft(m,[((0,y+d,z),oval(h/2,w/2,12)) for d in (-length/2,length/2)],Z,X)

    def stock(self):
        # Calcio a coda di rondine e collo incavato sotto l'impugnatura.
        self.along(WOOD,[(-272,-35,49,94,9),(-243,-30,48,91,9),(-195,-17,46,76,8),
                         (-133,-6,42,55,7),(-89,-6,36,36,6),(-58,0,32,33,6),
                         (52,0,32,33,6),(82,5,50,59,7),(143,5,54,64,8),
                         (207,7,48,59,7),(302,11,45,51,6),(410,15,48,43,5),
                         (454,16,40,36,5)])
        self.along(IRON,[(-280,-35,48,92,8),(-275,-35,54,100,10),(-263,-34,53,98,9)],
                   {1:EDGE,3:EDGE,5:EDGE,7:EDGE})
        self.along(GOLD,[(-263,-34,52,97,9),(-258,-33,52,96,9)])
        self.along(HIDE,[(-221,-23,50,88,9),(-216,-22,50,87,9),(-143,-8,45,62,7)])
        for y,z,w,h in [(-222,-23,52,90),(-144,-8,47,65)]:
            self.along(IRON,[(y-4,z,w,h,7),(y+4,z+1,w,h-1,7)])
        for s in (-1,1):
            # Losanga del casato con chiodo centrale.
            self.loft(GOLD,[((s*x,y,z),oval(r,r*.24,4)) for y,z,x,r in
                            [(-213,-22,24,1),(-182,-15,23,21),(-151,-8,22,1)]],Z,X)
            self.rod(IRON,(s*23,-182,-15),(s*30,-182,-15),7,8,4)
        # Pelle avvolta su anima sottile. Centro della zona utile esattamente all'origine.
        self.band(HIDE,0,0,37,41,112)
        for k in range(-4,5):
            self.band(HIDE,k*12,0,39,43,10.9)
        for s in (-1,1):
            self.band(IRON,s*58,0,43,47,10)
            self.band(GOLD,s*54,0,44,48,3)
        # Guide e due guance dell'astina.
        for s in (-1,1):
            self.along(IRON,[(116,38.5,10,11,2,s*8.5),(411,38.5,10,11,2,s*8.5),
                             (458,38.5,10,11,2,s*8.5)],{2:EDGE})
            self.along(HIDE,[(179,1,8,27,3,s*24),(198,1,10,40,4,s*23),
                             (296,6,9,34,4,s*21),(322,9,7,22,3,s*21)])
            self.along(GOLD,[(191,3,3,3,1,s*27),(235,4,3,10,1,s*26.6),
                             (310,8,3,3,1,s*24)])
            for y,z,x in [(202,1,27),(293,6,25)]:
                self.rod(IRON,(s*(x-3),y,z),(s*(x+3),y,z),4,7,3)
        for y,z,w,h in [(169,6,55,64),(329,12,50,54)]:
            self.along(IRON,[(y-6,z,w,h,6),(y+6,z,w,h,6)])

    def limbs(self):
        # Arco a doppia curva. Ogni sezione segue la mezzeria con un bordo lucidato.
        path=[(0,401,13,39,47),(59,403,13,37,44),(97,404,13,30,40),
              (138,399,13,26,37),(181,386,14,23,34),(222,365,16,20,30),
              (261,340,19,18,26),(297,317,23,16,24),(324,303,28,15,22),
              (344,299,32,14,20),(359,304,36,13,18),(375,324,41,9,13)]
        for s in (-1,1):
            def span(m,rows,trim=None):
                self.loft(m,[((s*x,y,z),bevel(w,h,min(w,h)*.21))
                             for x,y,z,w,h in rows[::s]],Y,Z,trim)
            span(IRON,path,{3:EDGE,5:EDGE})
            span(GOLD,[(x,y,z+h*.5,3.8,1.8) for x,y,z,w,h in path[1:9]])
            span(HIDE,[(x,403,13,42-(x-41)*.19,51-(x-41)*.21) for x in (41,85)])
            for x in (44,80):
                span(GOLD,[(k,403,13,45-(k-41)*.19,54-(k-41)*.21) for k in (x-2,x+2)])
            span(IRON,[(333,301,30,18,26),(346,299,33,19,28),
                       (361,305,37,17,28),(377,324,42,12,17),(381,333,45,5,7)],{1:GOLD,3:EDGE})
            span(GOLD,[(332,301,30,20,28),(338,300,31,20,28)])
            self.rod(GOLD,(s*347,299,41),(s*347,299,54),6,8,4)
            # Legature alle due estremita e corda sopra i flettenti.
            p,q=(s*347,299,49),(0,106,49)
            self.rod(CORD,p,q,2.4,8)
            for a,b in [(0,.072),(.89,1)]:
                self.rod(HIDE,add(p,mul(sub(q,p),a)),add(p,mul(sub(q,p),b)),3.45,8)
            for x,y,z in [(112,403,32),(143,398,30),(174,388,30)]:
                self.rod(GOLD,(s*x,y,z-4),(s*x,y,z+3.5),4,6,2.4)
        self.along(IRON,[(365,12,51,53,6),(382,12,84,56,7),(420,12,84,56,7),
                         (436,15,50,48,5)],{1:EDGE,7:EDGE})
        for s in (-1,1):
            for y in (385,416):
                self.rod(GOLD,(s*30,y,35),(s*30,y,44),5.6,8,4.2)
            # Staffa sagomata aperta al centro sotto il quadrello.
            self.along(IRON,[(417,-1,15,18,3,s*28),(459,-7,14,16,3,s*37),
                             (505,-13,13,15,3,s*54),(526,-13,13,15,3,s*51),
                             (541,-13,15,15,3,s*39)],{1:EDGE})
        self.loft(IRON,[((x,537,-13),bevel(13,15,3)) for x in (-42,42)],Y,Z)
        self.loft(HIDE,[((x,537,-13),bevel(17,19,4)) for x in (-28,28)],Y,Z)

    def lock(self):
        # Piastre brunite, rosette concentriche e dente a vista. Solo dettagli di scena.
        for s in (-1,1):
            self.along(IRON,[(65,10,9,23,3,s*18),(88,13,12,61,4,s*22),
                             (106,14,12,65,4,s*23),(141,11,10,54,4,s*24),
                             (160,8,7,23,3,s*24)],{1:GOLD,7:GOLD})
            def boss(mat,y,z,x,l,r,n=10):
                self.rod(mat,(s*x,y,z),(s*(x+l),y,z),r,n,r*.87)
            boss(GOLD,106,17,26,5,24,14)
            boss(IRON,106,17,30,5,19,14)
            boss(EDGE,106,17,34,4,10,10)
            boss(GOLD,106,17,37,3,6,6)
            for k in range(6):
                a=tau*k/6
                boss(GOLD,106+13*cos(a),17+13*sin(a),33,3,2.4,5)
            boss(GOLD,145,12,26,5,5)
            self.along(IRON,[(78,34,8,12,2,s*11),(92,44,9,28,2,s*11),
                             (100,49,8,26,2,s*11),(103,43,7,14,2,s*11)],{2:EDGE})
        # Ponticello e linguetta ricurvi.
        self.along(IRON,[(65,-14,12,10,2),(75,-31,12,12,2),(89,-56,12,11,2),
                         (105,-63,12,8,2),(142,-63,12,8,2),(158,-51,12,11,2),
                         (166,-22,13,14,2)],{6:EDGE})
        self.along(GOLD,[(94,-19,8,15,2),(99,-32,8,13,2),(107,-45,8,10,2),
                         (121,-48,8,6,1),(125,-46,7,4,1)])

    def bolt(self):
        self.rod(WOOD,(0,107,49),(0,504,49),7.8,10)
        for start,end,m,r in [(107,123,GOLD,8.5),(190,198,HIDE,8.5),
                              (198,202,GOLD,8.4),(459,482,HIDE,8.8),(481,506,IRON,10),
                              (486,490,GOLD,11),(500,504,EDGE,11)]:
            self.rod(m,(0,start,49),(0,end,49),r,10)
        for s in (-1,1):
            # Le due penne divergono dalla stessa asta, con radice interna al fusto.
            u=unit((s*.58,0,1))
            v=cross(Y,u)
            self.loft(VANE,[(add((0,y,49),mul(u,(r+5)/2)),bevel(r-5,2.6,.7))
                            for y,r in [(121,11),(126,30),(150,28),(190,10)]],u,v)
        # Punta a costola centrale. Apice troncato per conservare le UV.
        self.loft(IRON,[((0,y,49),[(h,0),(h*.17,w*.78),(0,w),(-h*.17,w*.78),
                                   (-h,0),(-h*.17,-w*.78),(0,-w),(h*.17,-w*.78)])
                        for y,w,h in [(502,9,9),(516,21,11),(544,13,9),(580,.75,2.3)]],
                  Z,X,{1:EDGE,2:EDGE,5:EDGE,6:EDGE})

    def build(self):
        self.stock()
        self.limbs()
        self.lock()
        self.bolt()
        return self.batches

def encode(batches):
    blob=bytearray()
    views,acc,prims,images,mats=[],[],[],[],[]
    def pack(data,target=None):
        view=dict(buffer=0,byteOffset=len(blob),byteLength=len(data))
        if target:
            view["target"]=target
        views.append(view)
        blob.extend(data)
        blob.extend(bytes(-len(blob)%4))
        return len(views)-1

    def attribute(rows,kind):
        fmt="<"+("2f" if kind=="VEC2" else "3f")
        data=b"".join(struct.pack(fmt,*row) for row in rows)
        attr=dict(bufferView=pack(data,34962),componentType=5126,count=len(rows),type=kind)
        if kind=="VEC3":
            cols=list(zip(*struct.iter_unpack(fmt,data)))
            attr.update(min=list(map(min,cols)),max=list(map(max,cols)))
        acc.append(attr)
        return len(acc)-1

    for m,(pos,norm,uv,idx) in enumerate(batches):
        attr=dict(POSITION=attribute(pos,"VEC3"), NORMAL=attribute(norm,"VEC3"),
                  TEXCOORD_0=attribute(uv,"VEC2"))
        data=struct.pack("<%dH"%len(idx),*idx)
        acc.append(dict(bufferView=pack(data,34963),componentType=5123,count=len(idx),type="SCALAR"))
        prims.append(dict(attributes=attr,indices=len(acc)-1,mode=4,material=m))
        title=MATS[m][0]
        for suffix,raw in zip(("_colore","_rugosita_metallo"),maps(m)):
            images.append(dict(name=title+suffix,mimeType="image/png",bufferView=pack(raw)))
        pbr=dict(baseColorTexture=dict(index=2*m),metallicRoughnessTexture=dict(index=2*m+1),
                 metallicFactor=1,roughnessFactor=1)
        mats.append(dict(name=title,pbrMetallicRoughness=pbr))
    meta=dict(units="m",up="+Y",lengthAxis="+Y",pivot="main_grip_center",
              grip=[0,0,0],tip=[0,.58,.049],dorsal="+Z")
    doc=dict(asset=dict(version="2.0",generator="La Gola - balestra_cenere.py"),
             scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=NAME)],
             meshes=[dict(name=NAME,primitives=prims,extras=meta)],
             materials=mats,images=images,textures=[dict(source=i) for i in range(len(images))],
             buffers=[dict(byteLength=len(blob))],bufferViews=views,accessors=acc)
    header=json.dumps(doc,separators=(",",":"),allow_nan=False).encode()
    header+=b" "*(-len(header)%4)
    return (struct.pack("<4sIII4s",b"glTF",2,28+len(header)+len(blob),len(header),b"JSON")
            +header+struct.pack("<I4s",len(blob),b"BIN\0")+blob)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destinazione",type=Path)
    out=parser.parse_args().destinazione/(NAME+".glb")
    batches=Model().build()
    data=encode(batches)
    if out.exists() and out.read_bytes()!=data:
        parser.error("File diverso gia presente. Scegli una nuova cartella di uscita.")
    if not out.exists():
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.open("xb") as f:
            f.write(data)
    print(out,len(data),"byte",sum(len(b[3])//3 for b in batches),"triangoli")
    print(hashlib.sha256(data).hexdigest())


if __name__=="__main__":
    main()
