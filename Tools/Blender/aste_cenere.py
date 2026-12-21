"""Genera le tre aste Cenere con Python standard. Un solo argomento: cartella GLB.
Coordinate di lavoro in mm, esportazione in metri, +Y verso la testa, +Z lato decorato.
Ogni file ha una mesh, origine nella presa principale e nessun riferimento esterno.
"""
import argparse
import hashlib
import json
from math import cos, sin, tau, pi, hypot, exp, sqrt
from pathlib import Path
import random
import struct
import zlib

WOOD, HIDE, IRON, EDGE, GOLD = range(5)
NAMES = ("Frassino_scuro", "Cuoio_bruno", "Ferro_brunito", "Filo_vivo", "Ottone_ossidato")
# Estremi, centro presa secondaria e raggio del fusto in mm.
SPECS = {"AsciaCenere": (-234, 1006, 355, 16),
         "LanciaCenere": (-740, 1330, 445, 15),
         "BastoneCenere": (-585, 1125, 385, 16)}
X, Y, Z = (1,0,0), (0,1,0), (0,0,1)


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
    def chunk(t,p):
        return struct.pack(">I",len(p))+t+p+struct.pack(">I",zlib.crc32(t+p))
    scan = b"".join(b"\0"+data[i:i+w*3] for i in range(0,len(data),w*3))
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))
            +chunk(b"IDAT",zlib.compress(scan,6))+chunk(b"IEND",b""))


def maps():
    """Quattro superfici originali, rugosità nel verde e metallo nel blu."""
    rng = random.Random(10103)
    w,h = 384,192
    colors = [bytearray() for _ in range(4)]
    orm = [bytearray() for _ in range(4)]
    def ch(x):
        return min(255,max(0,round(x)))
    for row in range(h):
        y = row/h
        for col in range(w):
            x = col/w
            noise = rng.gauss(0,1)
            cloud = .5*sin(tau*(3*x+2*y))+.28*cos(tau*(9*x-y))+.22*sin(tau*(x-13*y))
            rr = (x-.72)**2*680+(y-.34)**2*240
            v = y+.013*sin(tau*(x+3*y))+.007*cos(tau*(4*x-y))+(y-.34)*exp(-rr*.4)
            grain = tau*(11*v+.45*sin(tau*(2*v+x))+.19*cos(tau*(5*v-2*x)))
            ash = (10*sin(grain)-18*max(0,cos(grain))**12+4*sin(5*grain)
                   +9*cloud+5*noise-31*exp(-rr)*(1+sin(sqrt(rr)*30)))
            pores = max(0,noise-1.2)*23
            hide = 7*noise+12*cloud-pores+4*cos(57*tau*(x+y))
            score = max(0,sin(tau*(67*y-4*x)+.7*cloud))**26
            iron = 8*cloud+6*noise+18*score-1.6*pores
            patina = min(1,max(0,cloud*1.65+.14*noise-.26))
            for k,(rgb,delta,r,m) in enumerate((
                ((98,65,41),ash,169-.55*ash,0),
                ((83,42,27),hide,164+pores-16*cloud,0),
                ((78,84,89),iron,115-iron*.79,231-pores),
                ((172-111*patina,124-28*patina,63+13*patina),iron,105+89*patina,222-112*patina))):
                colors[k].extend(ch(c+delta) for c in rgb)
                orm[k].extend((255,ch(r),ch(m)))
    return [png(w,h,image) for i in range(4) for image in (colors[i],orm[i])]


class Mesh:
    def __init__(self,name):
        self.name = name
        self.faces = [[] for _ in NAMES]
        self.count = 0

    def loft(self,rings,mat,soft=False,side=None,ends=None):
        """Sezioni orientate nel verso di avanzamento, con fondelli chiusi."""
        n = len(rings[0])
        assert all(len(r)==n for r in rings)
        self.count += 1
        origin = (.31*self.count%1,.71*self.count%1)
        dist = [0.]
        # V avvolge la sezione e U segue l'asta anche sui tratti curvi.
        wide = max(rings,key=lambda r:sum(hypot(*sub(a,b)) for a,b in zip(r,r[1:]+r[:1])))
        for a,b in zip(wide,wide[1:]+wide[:1]):
            dist.append(dist[-1]+hypot(*sub(a,b)))
        normals = [[(0.,0.,0.)]*n for _ in rings]
        fs = []
        u = 0.
        for k in range(len(rings)-1):
            step = sum(hypot(*sub(a,b)) for a,b in zip(rings[k+1],rings[k]))/n
            for i in range(n):
                j=(i+1)%n
                ids=((k,i),(k,j),(k+1,j),(k+1,i))
                coords=((u,dist[i]),(u,dist[i+1]),(u+step,dist[i+1]),(u+step,dist[i]))
                for tri in [(0,1,2),(0,2,3)]:
                    indices=[ids[p] for p in tri]
                    a,b,c=(rings[r][q] for r,q in indices)
                    normal=unit(cross(sub(b,a),sub(c,a)))
                    for r,q in indices:
                        normals[r][q]=add(normals[r][q],normal)
                    fs.append((side(k,i) if side else mat,indices,[coords[p] for p in tri],normal))
            u+=step
        for m,ids,tex,flat in fs:
            self.faces[m].append([(rings[r][q],unit(normals[r][q]) if soft else flat,
                                   (origin[0]+s/410,origin[1]+t/205))
                                  for (r,q),(s,t) in zip(ids,tex)])
        for k in (0,-1):
            edge=rings[k]
            center=tuple(sum(a)/n for a in zip(*edge))
            for i in range(n):
                a,b=edge[i],edge[(i+1)%n]
                if k==0:
                    a,b=b,a
                norm=unit(cross(sub(a,center),sub(b,center)))
                ux=unit(sub(a,center))
                uy=cross(norm,ux)
                def project(p):
                    v=sub(p,center)
                    return tuple(sum(i*j for i,j in zip(v,d))/205 for d in (ux,uy))
                self.faces[mat if ends is None else ends].append(
                    [(p,norm,project(p)) for p in (center,a,b)])

    def rod(self,mat,profile,n=12,axis=Y,at=(0,0,0),soft=True,phase=0):
        u=unit(cross(axis,Z if abs(axis[2])<.9 else Y))
        v=cross(axis,u)
        ring=[add(mul(u,cos(tau*i/n+phase)),mul(v,sin(tau*i/n+phase))) for i in range(n)]
        self.loft([[add(add(at,mul(axis,t)),mul(d,r)) for d in ring] for t,r in profile],mat,soft)

    def collar(self,y,r,h,mat=GOLD,n=12):
        t=h/2
        self.rod(mat,[(y-t,r*.92),(y-.62*t,r),(y+.62*t,r),(y+t,r*.92)],n)

    def path(self,mat,points,radii,n=6,smooth=False):
        # Curva nel piano XY. La binormale e' costante, senza torsione.
        rows=[]
        for i,(p,r) in enumerate(zip(points,radii)):
            t=unit(sub(points[min(i+1,len(points)-1)],points[max(i-1,0)]))
            a=unit(cross(t,Z))
            rows.append([add(p,add(mul(Z,r*cos(tau*j/n)),mul(a,r*sin(tau*j/n)))) for j in range(n)])
        self.loft(rows,mat,smooth)

    def rivet(self,x,y,z,r,mat=GOLD):
        for s in (-1,1):
            self.rod(mat,[(z-r*.33,r),(z+r*.18,r),(z+r*.45,r*.57)],8,
                     axis=(0,0,s),at=(x,y,0))

    def grip(self,y,r):
        # Nove fasce di cuoio con i bordi inclinati e la cucitura scura.
        for i in range(9):
            rows=[]
            for dy,dr in [(0,-.55),(1.6,2.1),(16.2,1.9),(17.9,-.55)]:
                ring=[]
                for k in range(12):
                    t=tau*k/12
                    radius=r+dr+.18*sin(3*t+i)
                    ring.append((radius*cos(t),y-81+i*18+dy+1.6*cos(t),-radius*sin(t)))
                rows.append(ring)
            self.loft(rows,HIDE,True)
        for s in (-1,1):
            self.collar(y+84*s,r+2.7,9,IRON)
            self.collar(y+89*s,r+2.3,3)

    def shaft(self,end):
        lo,_,second,r=SPECS[self.name]
        self.rod(WOOD,[(lo+30,r*.87),(lo+57,r),(end-135,r),(end,r+2)],14)
        self.rod(IRON,[(lo,5),(lo+8,r+2),(lo+18,r+5),(lo+24,r+4),(lo+55,r+1)],10,soft=False)
        self.collar(lo+45,r+2.7,5)
        self.grip(0,r)
        self.grip(second,r)
        for c in [end-93,end-80]:
            self.collar(c,r+2.6,5)

    def axe(self):
        self.shaft(947)
        # Barba rientrante, filo convesso e facce forgiate.
        rows=[]
        for y,left,right in [(648,168,173),(679,159,201),(718,146,224),(750,130,239),
                             (771,107,246),(787,80,251),(795,26,253),(836,25,258),
                             (876,25,256),(916,26,247),(956,28,232),(975,118,223),
                             (989,174,214),(1001,204,208)]:
            span=right-left
            b=min(26,span*.36)
            a=min(9,span*.20)
            t=min(1,span/38)
            h=10*t+1
            rows.append([(x,y,z) for x,z in [(left, .64*h),(left+a,h),(right-b,h),
                         (right,1),(right,-1),(right-b,-h),(left+a,-h),(left,-.64*h)]])
        self.loft(rows,IRON,side=lambda k,i: EDGE if i in (2,3,4) else IRON)
        self.rod(IRON,[(771,24),(797,41),(926,40),(958,30),(966,27)],10,soft=False)
        self.rod(IRON,[(-137,31),(-128,36),(-118,33),(-105,24),(-47,24),(-26,35)],8,
                 axis=X,at=(0,869,0),soft=False,phase=pi/8)
        self.rod(EDGE,[(-142,29),(-136,32),(-132,31)],8,axis=X,at=(0,869,0),soft=False,phase=pi/8)
        self.rod(WOOD,[(947,17),(989,19),(1006,14)],10)
        self.collar(980,24,16,IRON)
        for y,r in [(789,39),(942,36),(985,25),(749,21),(738,20)]:
            self.collar(y,r,5)
        for s in (-1,1):
            self.path(IRON,[(0,696,15*s),(0,748,15*s),(0,811,15*s)],[3,9,12],6)
            # Filetto di ottone sui due fianchi, arretrato rispetto al filo.
            self.path(GOLD,[(174,716,s*11),(205,778,s*11),(216,839,s*11),
                            (211,906,s*11),(198,953,s*11)], [1,2,2,2,1],5)
            for x,y,z in [(95,876,11),(0,865,38.5)]:
                motif=[]
                outline=[(0,1),(-1,0),(0,-1),(1,0)]
                if x==0:
                    outline=[(0,1),(-.66,.34),(-1,0),(-.66,-.34),
                             (0,-1),(.66,-.34),(1,0),(.66,.34)]
                for u,v in outline:
                    # Seguire gli spigoli del manicotto, evitando di tagliare le facce.
                    section=[]
                    for t,depth in [(0,2.6),(3,0),(0,-2.6),(-3,0)]:
                        xx,yy=u*(19+t),v*(34+t)
                        zz=z
                        if x==0:
                            radius=41-(y+yy-797)/129
                            zz=radius*cos(pi/10)+.62-.72654*max(0,abs(xx)-radius*sin(pi/10))
                        section.append((x+xx,y+yy,zz*s+depth))
                    motif.append(section)
                self.loop(motif,GOLD)
        self.rivet(0,865,39,9)
        self.rivet(95,876,11,7)
        for x in (136,149,162):
            self.rivet(x,876,11,3.8)
        self.rivet(0,759,22,4)

    def spear(self):
        self.shaft(901)
        self.rod(IRON,[(852,18),(872,23),(909,21),(973,13),(998,15)],12,soft=False)
        for y,r,h in [(857,22,6),(872,24,5),(912,22,8),(961,17,5)]:
            self.collar(y,r,h)
        # Nervatura centrale, due facce brunite e doppio bisello.
        rows=[]
        for y,w,d in [(966,10,9),(998,26,13),(1045,52,15),(1080,59,15),(1120,58,14),
                      (1170,49,12),(1235,32,9),(1301,11,5),(1330,.8,.7)]:
            rows.append([(w*a,y,d*b) for a,b in [(-1,0),(-.78,.31),(-.20,.52),(0,1),
                         (.20,.52),(.78,.31),(1,0),(.78,-.31),(.20,-.52),(0,-1),
                         (-.20,-.52),(-.78,-.31)]])
        self.loft(rows,IRON,side=lambda k,i: EDGE if i in (0,5,6,11) else IRON)
        for s in (-1,1):
            self.path(IRON,[(s*12,941,0),(s*48,931,0),(s*72,938,0),(s*93,958,0)],
                      [13,10,7,1],6)
            for side in (-1,1):
                self.path(GOLD,[(s*17,942,side*10),(s*47,932,side*9),(s*69,939,side*6)],
                          [2,2,1],5)
            # Tre sottili penne in ottone riprendono il profilo della foglia.
            for face in (-1,1):
                for i in range(3):
                    y=1042+26*i
                    self.path(GOLD,[(s*14,y,face*7.3),(s*23,y+11,face*6.6),
                                    (s*32,y+26,face*5.9)],[1.2,2.1,.55],5)
        for y,z in [(889,22),(944,17)]:
            self.rivet(0,y,z,4.7)

    def staff(self):
        self.shaft(825)
        self.rod(IRON,[(789,18),(812,24),(844,22),(866,35),(884,33),(899,15)],10,soft=False)
        for y,r,h in [(796,23,6),(812,25,5),(844,25,7),(869,36,6),(882,35,6)]:
            self.collar(y,r,h)
        # Tre cuspidi sopra il cerchio del rito.
        for s in (-1,1):
            points=[(s*x,y,0) for x,y in [(15,864),(52,891),(84,931),(101,981),
                    (97,1022),(80,1059),(68,1086),(73,1103)]]
            self.path(IRON,points,[16,14,12,11,11,10,7,1.3],8)
            for z in (-1,1):
                self.path(GOLD,[(x,y,z*r) for (x,y,_),r in zip(points,[13,13,11,10,10,9,6,1])],
                          [3.3,3.3,3,2.7,2.6,2.2,1.6,.7],5)
            self.rivet(s*101,981,10,5.6)
            self.rivet(s*52,891,13,4)
        # Anello chiuso con sezione a losanga.
        sections=[]
        for i in range(32):
            a=tau*i/32
            sections.append([((78+d)*cos(a),982+(78+d)*sin(a),z)
                             for d,z in [(0,6),(6,0),(0,-6),(-6,0)]])
        self.loop(sections,GOLD)
        self.rod(IRON,[(880,19),(908,12),(925,6),(940,17),(955,10)],8,soft=False)
        self.rod(IRON,[(1016,8),(1037,14),(1055,9),(1075,10),(1091,20),(1125,1.5)],8,soft=False)
        for y,r in [(918,11),(1040,15),(1075,12)]:
            self.collar(y,r,6)
        self.rod(EDGE,[(940,7),(964,25),(986,30),(1018,10),(1027,5)],8,soft=False,phase=pi/8)
        self.rod(GOLD,[(974,29),(981,32),(987,31)],8,soft=False,phase=pi/8)
        for s in (-1,1):
            self.path(IRON,[(s*99,982,0),(s*74,982,0),(s*56,982,0),(s*41,982,0)],
                      [8,6,9,1],6)
            self.rivet(s*77,982,5,4)
        self.rivet(0,874,33,8)

    def loop(self,sections,mat):
        for i,a in enumerate(sections):
            b=sections[(i+1)%len(sections)]
            for j in range(len(a)):
                k=(j+1)%len(a)
                pts=[a[j],a[k],b[k],b[j]]
                p0,p1=i/len(sections),(i+1)/len(sections)
                uv=[(p0,j/4),(p0,(j+1)/4),(p1,(j+1)/4),(p1,j/4)]
                for seq in [(0,1,2),(0,2,3)]:
                    p,q,r=[pts[t] for t in seq]
                    n=unit(cross(sub(q,p),sub(r,p)))
                    self.faces[mat].append([(pts[t],n,uv[t]) for t in seq])


def glb(mesh,textures):
    binary=bytearray()
    views,accessors,primitives,materials,images=[],[],[],[],[]
    def view(data,target=None):
        entry=dict(buffer=0,byteOffset=len(binary),byteLength=len(data))
        if target:
            entry['target']=target
        views.append(entry)
        binary.extend(data)
        binary.extend(bytes(-len(binary)%4))
        return len(views)-1

    def attribute(rows,kind,position=False):
        fmt,ct={'VEC3':('<3f',5126),'VEC2':('<2f',5126),'SCALAR':('<H',5123)}[kind]
        buf=b''.join(struct.pack(fmt,*row) for row in rows)
        item=dict(bufferView=view(buf,34963 if ct==5123 else 34962),
                  componentType=ct,count=len(rows),type=kind)
        if position:
            columns=list(zip(*struct.iter_unpack(fmt,buf)))
            item.update(min=list(map(min,columns)),max=list(map(max,columns)))
        accessors.append(item)
        return len(accessors)-1

    for i,faces in enumerate(mesh.faces):
        assert faces
        verts={}
        indices=[]
        for tri in faces:
            for p,n,uv in tri:
                key=mul(p,.001),n,uv
                indices.append((verts.setdefault(key,len(verts)),))
        pos,norm,uv=zip(*verts)
        attrs=dict(POSITION=attribute(pos,"VEC3",True),NORMAL=attribute(norm,"VEC3"),
                   TEXCOORD_0=attribute(uv,"VEC2"))
        primitives.append(dict(attributes=attrs,indices=attribute(indices,"SCALAR"),material=i,mode=4))
        t=[0,2,4,4,6][i]
        # Il filo levigato ha colore proprio e riusa la rugosità dell'acciaio.
        pbr=dict(baseColorFactor=[1,1,1,1],roughnessFactor=1,metallicFactor=1,
                 metallicRoughnessTexture=dict(index=t+1))
        if i==EDGE:
            pbr.update(baseColorFactor=[.57,.62,.65,1],roughnessFactor=.63)
        else:
            pbr['baseColorTexture']=dict(index=t)
        materials.append(dict(name=NAMES[i],pbrMetallicRoughness=pbr))
    for k,data in enumerate(textures):
        label=NAMES[[WOOD,HIDE,IRON,GOLD][k//2]]+('_MR' if k%2 else '_BaseColor')
        images.append(dict(name=label,mimeType='image/png',bufferView=view(data)))
    lo,hi,second,r=SPECS[mesh.name]
    info=dict(units="m",up="+Y",main_hand=[0,0,0],support_hand=[0,second/1000,0],
              butt_y=lo/1000,tip_y=hi/1000,grip_radius=(r+2.1)/1000)
    doc=dict(asset=dict(version="2.0",generator="La Gola / aste_cenere.py"),
             scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=mesh.name,extras=info)],
             meshes=[dict(name=mesh.name,primitives=primitives)],materials=materials,
             buffers=[dict(byteLength=len(binary))],bufferViews=views,accessors=accessors,
             images=images,textures=[dict(source=i) for i in range(len(images))])
    js=json.dumps(doc,allow_nan=False,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    return (struct.pack('<4sIII4s',b'glTF',2,len(js)+len(binary)+28,len(js),b'JSON')+js+
            struct.pack('<I4s',len(binary),b'BIN\0')+binary)


def build():
    textures=maps()
    for name,recipe in zip(SPECS,[Mesh.axe,Mesh.spear,Mesh.staff]):
        mesh=Mesh(name)
        recipe(mesh)
        yield name,glb(mesh,textures)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destinazione',type=Path)
    folder=parser.parse_args().destinazione
    folder.mkdir(parents=True,exist_ok=True)
    for name,data in build():
        path=folder/(name+'.glb')
        if path.exists():
            if data!=path.read_bytes():
                parser.error(f"{path} esiste con contenuto diverso. Usare una directory nuova.")
        else:
            with path.open('xb') as f:
                f.write(data)
        print(path,len(data),hashlib.sha256(data).hexdigest())


if __name__=='__main__':
    main()
