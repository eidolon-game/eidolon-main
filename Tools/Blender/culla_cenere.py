"""Culla vuota di Abel, stile Cenere. Python 3 standard, nessun editor richiesto.

python -B Tools/Blender/culla_cenere.py CARTELLA_DI_USCITA
Unità di costruzione mm, X lungo il letto, Z alto. GLB metrico Y alto.
Una mesh statica, superfici chiuse per pezzo, materiali e immagini inclusi.
"""
import argparse
import hashlib
import json
import random
import struct
import zlib
from math import cos, sin, tau, sqrt, hypot, exp, dist, pi
from pathlib import Path


def add(a, b):
    return tuple(i+j for i, j in zip(a, b))


def sub(a, b):
    return tuple(i-j for i, j in zip(a, b))


def mul(a, k):
    return tuple(i*k for i in a)


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def unit(a):
    return mul(a, 1/hypot(*a))


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
AXES = ((Y, Z), (Z, X), (X, Y))
NAMES = ["Rovere_affumicato", "Durame_consunto", "Bronzo_ossidato",
         "Sale_di_Abel", "Ferro_brunito"]


def png(w, h, pixels):
    def chunk(tag, b):
        return struct.pack(">I", len(b))+tag+b+struct.pack(">I", zlib.crc32(tag+b))
    rows = b"".join(b"\0"+pixels[i:i+w*3] for i in range(0, len(pixels), w*3))
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            +chunk(b"IDAT", zlib.compress(rows, 7))+chunk(b"IEND", b""))


def oak():
    """Mappa sRGB e mappa lineare con rugosità nel verde. Periodiche ai bordi."""
    rng = random.Random(101)
    w, h = 768, 256
    rgb, mr = bytearray(), bytearray()
    knots = [(0.235, .29, .044), (.71, .66, .067), (.42, .86, .028)]
    for j in range(h):
        y = j/h
        for i in range(w):
            x = i/w
            v = y + .009*sin(tau*(x+2*y)) + .005*sin(tau*(3*x-4*y))
            stain = 0
            for u, t, radius in knots:
                dx, dy = (x-u)*2.1, y-t
                if abs(dx) < 4*radius and abs(dy) < 4*radius:
                    r = (dx*dx+dy*dy)/radius**2
                    v += dy*1.35*exp(-r*.53)
                    stain += exp(-r*1.5)*(25*sin(34*sqrt(r))-54)
            f = tau*(18*v+.35*sin(tau*(5*v+x))+.13*sin(tau*(x-13*v)))
            grain = 12*sin(f) - 25*max(0, cos(f))**9 + 6*sin(4*f)
            fissure = max(0, cos(tau*(57*v+sin(tau*x)*.28)))**17
            wear = 13*sin(tau*(3*v-x)) + 6*sin(tau*(7*x+12*v))
            shade = stain + grain + wear + rng.gauss(0, 6) - 35*fissure
            rgb.extend(max(14, min(246, round(base+shade*k)))
                       for base, k in [(142, 1), (102, .83), (72, .68)])
            mr.extend((255, min(246, max(98, round(171-.47*shade+24*fissure))), 0))
    return png(w, h, rgb), png(w, h, mr)


def rect(w, h, bevel):
    a, b, d = w/2, h/2, bevel
    if not 0 < d < min(a, b):
        raise ValueError("Smusso fuori misura")
    return [(-a+d,-b), (a-d,-b), (a,-b+d), (a,b-d),
            (a-d,b), (-a+d,b), (-a,b-d), (-a,-b+d)]


class Cradle:
    def __init__(self):
        self.parts = []
        self.rng = random.Random(10119)

    def loft(self, mat, group, sections, axes, smooth=False):
        # Contorni antiorari lungo l'asse. La UV segue la fibra della tavola.
        u, v = axes
        n = len(sections[0][1])
        offset = (self.rng.random(), self.rng.random())
        points, sides, cap, length = [], [], [], 0
        arc = [0.]
        profile = sections[0][1]
        for j in range(n):
            arc.append(arc[-1]+dist(profile[j], profile[(j+1)%n]))
        for i, (p, edge) in enumerate(sections):
            if i:
                length += dist(p, sections[i-1][0])
            for j, (a, b) in enumerate(edge):
                points.append(add(add(p, mul(u, a)), mul(v, b)))
                if i:
                    f = (i-1)*n+j
                    g = (i-1)*n+(j+1)%n
                    sides.append(((f,g,g+n,f+n),
                                  ((old,arc[j]),(old,arc[j+1]),(length,arc[j+1]),(length,arc[j]))))
            old = length
        end = len(points)-n
        for j in range(1, n-1):
            for start, seq, ring in [(0,(0,j+1,j),profile),
                                     (end,(0,j,j+1),sections[-1][1])]:
                cap.append((tuple(start+k for k in seq),tuple(ring[k] for k in seq)))
        self.parts.append((group, mat, points, sides, cap, smooth, offset))

    def bar(self, group, mat, axis, center, length, width, height, bevel, shape=None, steps=1):
        # Larghezza e altezza seguono gli assi ciclici della sezione.
        sections = []
        for i in range(steps+1):
            t = 2*i/steps-1
            base = add(center, mul((X,Y,Z)[axis], t*length/2))
            if shape:
                dz, dh = shape(t)
                base = add(base, (0,0,dz))
            else:
                dh = 0
            a, b = (width+dh, height) if axis == 1 else (width, height+dh)
            sections.append((base, rect(a,b,bevel)))
        self.loft(mat, group, sections, AXES[axis])

    def turn(self, group, mat, start, end, profile, n=12, phase=0):
        d = sub(end,start)
        normal = unit(d)
        u = unit(cross(Y if abs(normal[1]) < .9 else Z, normal))
        v = cross(normal,u)
        ring = [(cos(phase+tau*j/n),sin(phase+tau*j/n)) for j in range(n)]
        sections = [(add(start,mul(d,t)), [(x*r,y*r) for x,y in ring]) for t,r in profile]
        self.loft(mat, group, sections, (u,v), n >= 10)

    def stud(self, p, axis, r=6):
        self.turn("Chiodi",2,sub(p,mul(axis,2)),add(p,mul(axis,4)),
                  [(0,r),(.55,r),(.9,.72*r),(1,.42*r)],10)

    def salt(self, p, size):
        # Cristalli cubici di salgemma annidati per un terzo nel supporto.
        angle = self.rng.random()*tau
        u = (cos(angle),sin(angle),0)
        v = (-sin(angle),cos(angle),0)
        z = size*self.rng.uniform(.65,1.3)
        profile = rect(size,.91*size,size*.085)
        self.loft(3,"Salgemma",[(add(p,(0,0,-.34*z)),profile),
                                  (add(p,(0,0,.66*z)),profile)],(u,v))

    def build(self):
        bar, turn = self.bar, self.turn
        # I due pattini hanno una breve zona di appoggio comune a Z=0.
        def curve(t):
            return 82*(max(0,abs(t)-.05)/.95)**2, 0
        for sign in (-1,1):
            x = sign*351
            bar("Pattini",0,1,(x,0,22),600,44,55,5,curve,40)
            for face in (-1,1):
                bar("Filetti",1,1,(x+face*27,0,15),580,4,3,1,
                    lambda t: curve(t*29/30),32)
                bar("Zoccoli",0,2,(x,face*174,98),78,52,48,5)
                self.stud((x+sign*26,face*174,103),(sign,0,0),7)
                for k in range(9):
                    y = face*self.rng.uniform(207,271)
                    self.salt((x+self.rng.uniform(-15,15),y,44+curve(y/300)[0]),
                              self.rng.uniform(4.5,12))
            bar("Traverse",0,1,(x,0,137),440,36,55,4)
        bar("Spina",0,0,(0,0,117),712,38,34,4)
        for k in range(-3,4):
            bar("Fondo",1 if k%3 else 0,0,(0,k*53,157),794,52.4,17,1.6)
        for s in (-1,1):
            y = s*204
            bar("Sponde",0,0,(0,y,166),835,48,65,4)
            bar("Listelli",1,0,(0,s*228,182),760,4,6,1)
            bar("Listelli",1,0,(0,s*228,148),760,4,5,1)
            bar("Corrimano",0,0,(0,y,341),819,46,37,5,lambda t:(52*t*t,0),32)
            bar("Filetti",1,0,(0,s*227,343),770,4,6,1,
                lambda t:(52*(t*770/819)**2,0),32)
            for k in range(-5,6):
                x = k*68
                top = 324+52*(x/409.5)**2
                turn("Fusi",1 if k%2 else 0,(x,y,196),(x,y,top),
                     [(0,13),(.11,13),(.16,15),(.20,15),(.24,10),(.44,8),
                      (.62,9),(.76,13),(.79,15),(.85,15),(.89,12),(1,12)])
                if k%2 == 0:
                    self.stud((x,s*228,165),(0,s,0),5)
            for x in (-415,415):
                bar("Montanti",0,2,(x,y,272),286,62,60,6)
                bar("Capitelli",1,2,(x,y,410),18,70,68,4)
                bar("Capitelli",4,2,(x,y,396),10,64,62,3)
                turn("Pomoli",0,(x,y,417),(x,y,479),
                     [(0,21),(.13,21),(.24,13),(.39,20),(.62,24),(.81,17),(1,4)],16)
                self.stud((x,s*234,166),(0,s,0),8)
                self.stud((x,s*234,372),(0,s,0),7)
                for k in range(4):
                    self.salt((x*.887+self.rng.uniform(-9,9),s*self.rng.uniform(193,217),198),
                              self.rng.uniform(4,8))
            # Testate sagomate con doppia cornice e stella di sale intarsiata.
            x = s*407
            def crest(t):
                return (1-t*t)**2
            bar("Testate",1,1,(x,0,267),380,244,34,4,
                lambda t:(44*crest(t),88*crest(t)),32)
            bar("Cimase",0,1,(x,0,389),386,26,47,5,
                lambda t:(98*crest(t),0),32)
            for z in [341,356]:
                bar("Modanature",0,1,(x+s*17,0,z),360,6,5,1,
                    lambda t:(93*crest(t*180/193),0),28)
            for i in range(-3,4):
                t = i*47
                high = 328+90*crest(t/190)
                bar("Giunti",0,2,(x+s*17,t,(high+165)/2),high-165,3,2,0.5)
            for r, depth, material in [(70,19,0),(60,21,2),(55,23,0)]:
                turn("Medaglione",material,(x+s*(depth-2),0,302),(x+s*(depth+2),0,302),
                     [(0,r),(.7,r),(1,r-2)],24)
            for k in range(8):
                a = k*tau/8
                direction = (0,cos(a),sin(a))
                src = (x+s*25,0,302)
                turn("Raggi",2,add(src,mul(direction,8)),add(src,mul(direction,48 if k%2==0 else 35)),
                     [(0,3),(.25,7),(1,.9)],4)
            turn("Cuore",3,(x+s*24,0,302),(x+s*34,0,302),
                 [(0,13),(.46,13),(1,6)],8)
            for yy in (-151,151):
                self.stud((x+s*17,yy,216),(s,0,0),7)
                for k in range(12):
                    self.salt((self.rng.uniform(-381,381),yy+self.rng.uniform(-17,17),165),
                              self.rng.uniform(3,8))
        return self


def coords(p):
    return p[0],p[2],-p[1]


def geometry(parts):
    batches = [([],[],[],[]) for _ in NAMES]
    for group, material, points, sides, caps, smooth, offset in parts:
        pos, normal, uv, indices = batches[material]
        cache = {}
        adjacent = [(0.,0.,0.) for _ in points]
        faces = []
        for face, st in sides+caps:
            a,b,c = (points[i] for i in face[:3])
            norm = unit(cross(sub(b,a),sub(c,a)))
            for index in face:
                if len(face)==4:
                    adjacent[index] = add(adjacent[index],norm)
            faces.append((face,st,norm))
        for face,st,norm in faces:
            corners = []
            for index, (s,t) in zip(face,st):
                n = unit(adjacent[index]) if smooth and len(face)==4 else norm
                key = (index,s,t,n)
                if key not in cache:
                    cache[key] = len(pos)
                    pos.append(coords(mul(points[index],.001)))
                    normal.append(coords(n))
                    uv.append((s/720+offset[0],t/240+offset[1]))
                corners.append(cache[key])
            indices.extend(corners[:3])
            if len(face)==4:
                indices.extend((corners[0],corners[2],corners[3]))
    return batches


def encode(parts):
    blob = bytearray()
    layout, acc, prim, images = [], [], [], []
    def pack(data, target=None):
        view = dict(buffer=0,byteOffset=len(blob),byteLength=len(data))
        if target:
            view["target"] = target
        layout.append(view)
        blob.extend(data)
        blob.extend(bytes(-len(blob)%4))
        return len(layout)-1

    def attribute(rows, fmt, typ, limits=False):
        data = b"".join(struct.pack("<"+fmt,*row) for row in rows)
        a = dict(bufferView=pack(data,34962),componentType=5126,count=len(rows),type=typ)
        if limits:
            columns = list(zip(*struct.iter_unpack("<"+fmt,data)))
            a.update(min=list(map(min,columns)),max=list(map(max,columns)))
        acc.append(a)
        return len(acc)-1

    for mid,(pos,norm,uv,idx) in enumerate(geometry(parts)):
        attrs = dict(POSITION=attribute(pos,"3f","VEC3",True),
                     NORMAL=attribute(norm,"3f","VEC3"),
                     TEXCOORD_0=attribute(uv,"2f","VEC2"))
        data = struct.pack("<%dH"%len(idx),*idx)
        acc.append(dict(bufferView=pack(data,34963),componentType=5123,count=len(idx),type="SCALAR"))
        prim.append(dict(attributes=attrs,indices=len(acc)-1,mode=4,material=mid))
    for title,raw in zip(["Rovere_colore","Rovere_rugosita"],oak()):
        images.append(dict(name=title,mimeType="image/png",bufferView=pack(raw)))
    mats = []
    for i, (rgb,rough,metal) in enumerate([
            ((.62,.60,.58),1,0), ((1,.94,.87),.97,0),
            ((.38,.21,.068),.46,.74), ((.86,.825,.73),.39,0),
            ((.059,.052,.044),.61,.62)]):
        pbr = dict(baseColorFactor=[*rgb,1],metallicFactor=metal,roughnessFactor=rough)
        if i < 2:
            pbr.update(baseColorTexture={"index":0},metallicRoughnessTexture={"index":1})
        mats.append(dict(name=NAMES[i],pbrMetallicRoughness=pbr))
    doc = dict(asset=dict(version="2.0",generator="La Gola - culla_cenere.py"),
               scene=0, scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name="CullaCenere")],
               meshes=[dict(name="CullaCenere",primitives=prim,
                            extras=dict(units="m",up="+Y",lengthAxis="+X",pivot="ground_center"))],
               materials=mats,images=images,textures=[dict(source=i) for i in range(2)],
               buffers=[dict(byteLength=len(blob))],bufferViews=layout,accessors=acc)
    header = json.dumps(doc,separators=(",",":"),allow_nan=False).encode()
    header += b" "*(-len(header)%4)
    return (struct.pack("<4sIII4s",b"glTF",2,28+len(header)+len(blob),len(header),b"JSON")
            +header+struct.pack("<I4s",len(blob),b"BIN\0")+blob)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destinazione",type=Path)
    opt = parser.parse_args()
    out = opt.destinazione/"OggettiDungeon"/"Cenere"/"CullaCenere.glb"
    data = encode(Cradle().build().parts)
    if out.exists() and out.read_bytes()!=data:
        parser.error("File diverso già presente. Scegli una nuova cartella di uscita.")
    if not out.exists():
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.open("xb") as stream:
            stream.write(data)
    print(out,len(data),"byte",hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
