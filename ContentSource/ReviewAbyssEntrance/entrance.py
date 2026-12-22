"""Valdris. Local glTF metres in the order right, up, out."""
from io import BytesIO
from math import pi

import numpy as np
from PIL import Image
from scipy.ndimage import zoom

BASALT, BRONZE, IRON, SHALE = 1, 2, 3, 5
RUBBED, EDGE = 12, 13


def inset(p, gap):
    d = np.roll(p, -1, axis=0)-p
    n = np.stack([-d[:, 1], d[:, 0]], axis=1)/np.linalg.norm(d, axis=1)[:, None]
    m = np.roll(n, 1, axis=0)
    return p + gap*(n+m)/(1+(n*m).sum(1))[:, None]


def rect(x, z, rx, rz):
    return np.array([(-rx, -rz), (rx, -rz), (rx, rz), (-rx, rz)]) + (x, z)


def ring(x, z, r, count=8):
    theta = (np.arange(count)+.5)*2*pi/count
    return np.stack([x+r*np.cos(theta), z+r*np.sin(theta)], axis=-1)


class Batch:
    def __init__(self):
        self.tris, self.tags = [], []

    def face(self, a, b, c, material):
        self.tris.append([a, b, c])
        self.tags.append(material)

    def profile(self, outline, sections):
        """Sweep a mitred cross section around a convex CCW outline."""
        n = len(outline)
        layers = []
        for gap, depth, mat in sections:
            points = inset(outline, gap)
            layers.append(np.c_[points, np.full(n, depth)])
        for k in range(2, n):
            self.face(layers[0][0], layers[0][k], layers[0][k-1], sections[0][2])
            self.face(layers[-1][0], layers[-1][k-1], layers[-1][k], sections[-1][2])
        for j in range(1, len(layers)):
            a, b = layers[j-1], layers[j]
            mat = sections[j][2]
            for k in range(n):
                q = (k+1) % n
                self.face(a[k], a[q], b[q], mat)
                self.face(a[k], b[q], b[k], mat)

    def block(self, shape, back, front, bevel, base, edge=None):
        assert front > back+bevel
        self.profile(shape, [(0, back, base), (0, front-bevel, base),
                             (bevel, front, edge if edge is not None else base)])


def unit(v):
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    assert np.min(length) > 1e-10
    return v/length


def pack(xyz, uv, normals):
    uv = uv.astype('<f4')
    e, f = xyz[:, 1].astype(float)-xyz[:, 0], xyz[:, 2].astype(float)-xyz[:, 0]
    g, j = uv[:, 1].astype(float)-uv[:, 0], uv[:, 2].astype(float)-uv[:, 0]
    det = g[:, 0]*j[:, 1]-j[:, 0]*g[:, 1]
    assert np.all(abs(det) > 1e-12)
    raw = ((e*j[:, 1:]-f*g[:, 1:])/det[:, None])[:, None]
    tan = unit(raw-normals*(raw*normals).sum(axis=-1, keepdims=True))
    sign = np.repeat(np.sign(det)[:, None, None], 3, axis=1)
    fields = np.concatenate([xyz, normals.round(6), uv, tan.round(6), sign], axis=2)
    unique, indices = np.unique(fields.astype('<f4').reshape(-1, 12), axis=0, return_inverse=True)
    return np.split(unique, [3, 6, 8], axis=1), indices.reshape(-1, 3)


def export(batch):
    tags = np.asarray(batch.tags)
    result = {}
    for mat in np.unique(tags % 10):
        mask = tags % 10 == mat
        xyz = np.asarray(batch.tris, dtype='<f4')[mask]
        t = xyz.astype(float)
        norm = unit(np.cross(t[:,1]-t[:,0], t[:,2]-t[:,0]))
        x, h, d = t.transpose(2,0,1)
        axis = np.abs(norm).argmax(1)[:,None]
        a = np.where(axis == 0, d, x)
        b = np.where(axis == 1, d+.75, h)
        if mat in (BRONZE, IRON):
            # Oxide and burnished edges on separate bands, with 10 px gutters.
            hot = tags[mask,None] >= 10
            u = a*.79+.51
            v = np.where(hot, .93-.052*b, .686-.178*b)
            assert np.all(np.where(hot, v>.742, v<.70)) and np.min(v)>.02 and np.max(v)<.98
        else:
            u, v = .31+a*.42, .61-b*.42
        result[mat] = pack(xyz, np.stack([u,v], axis=-1), np.repeat(norm[:,None],3,axis=1))
    return result


def vault(batch, sections, steps=20):
    """Sweep a convex profile up both jambs and around the intrados."""
    a = np.linspace(0, pi, steps+1)
    layers = []
    for radius, depth, _ in sections:
        arc = np.c_[radius*np.cos(a), 2.4+radius*np.sin(a)]
        curve = np.vstack([[radius,0],arc,[-radius,0]])
        layers.append(np.c_[curve,np.full(len(curve),depth)])
    for i, (_, _, mat) in enumerate(sections):
        a, b = layers[i-1], layers[i]
        for k in range(len(a)-1):
            batch.face(a[k],a[k+1],b[k+1],mat)
            batch.face(a[k],b[k+1],b[k],mat)
        if i > 1:
            batch.face(layers[0][0],a[0],b[0],mat)
            batch.face(layers[0][-1],b[-1],a[-1],mat)


def stonework(batch):
    # Blind rear and full-depth arch, all within the old 2 m backing.
    batch.profile(rect(0,2.18,2.314,2.18), [(0,-2.02,BASALT),(0,-1.68,BASALT)])
    for side in (-1,1):
        batch.profile(rect(side*1.698,2.18,.512,2.18),[(0,-1.78,BASALT),(0,.079,BASALT)])
        for i in range(12):
            # Return the existing twelve shale courses along the exposed flank.
            layer = Batch()
            edge = 2.35-(i % 3)*.009
            layer.profile(rect(1.02*side,.185+i*.37,.988,.178),
                          [(0,2.18,SHALE),(.012,edge,SHALE)])
            for tri,tag in zip(layer.tris,layer.tags):
                batch.face(*(np.asarray(tri)[:,[2,1,0]]*[side,1,-side]),tag)
    batch.profile(rect(0,3.965,1.20,.395),[(0,-1.80,BASALT),(0,.077,BASALT)])
    # One solid spandrel following the curve under the header.
    a = np.linspace(0,pi,21)
    arc = np.stack([1.20*np.cos(a), 2.40+1.20*np.sin(a)], axis=-1)
    strip = np.concatenate([arc, np.c_[arc[::-1,0], np.full(len(a),3.65)]])
    back, front = [np.c_[strip,np.full(len(strip),d)] for d in (-1.74,.076)]
    for i in range(len(strip)):
        j = (i+1) % len(strip)
        batch.face(back[i],front[i],front[j],BASALT)
        batch.face(back[i],front[j],back[j],BASALT)
    for i in range(len(a)-1):
        for tri in ([i,-1-i,-2-i],[i,-2-i,i+1]):
            batch.face(*front[tri], BASALT)
            batch.face(*back[tri[::-1]], BASALT)
    vault(batch, [(1.21,-1.79,BASALT),(1.21,.048,BASALT),
                  (1.119,.048,BASALT),(1.119,-1.79,BASALT)])
    for offset in (-.55,-1.28):
        vault(batch, [(1.147,offset-.19,BASALT),(1.147,offset,BASALT),
                      (1.005,offset-.03,BASALT),(1.005,offset-.19,BASALT)], 10)
    for k in (-3,-1,1,3):
        x = k*.677
        # Seat the four merlons just inside the retained ledge.
        batch.profile(rect(x,4.774,.314,.206),[(0,-.305,SHALE),(.008,.30,SHALE)])
        batch.block(rect(x,5.002,.3305,.063),-.321,.32,.018,SHALE)


def stud(batch, x, h, d, r):
    # A shallow, forged hexagonal head. The base is buried in the strap.
    shape = ring(x,h,r,6)
    rim = np.c_[shape,np.full(6,d-.004)]
    for k in range(6):
        batch.face(rim[k],rim[(k+1)%6],(x,h,d+.016),EDGE)
    for k in range(2,6):
        batch.face(rim[0],rim[k],rim[k-1],IRON)


def gate(batch):
    # Arched yoke and recessed bronze lip. Both shoulders bite into the stone.
    vault(batch, [(1.152,-.06,IRON),(1.152,.081,IRON),(1.13,.105,EDGE),
                  (1.041,.105,IRON),(1.026,.09,EDGE),(1.026,-.06,IRON)])
    vault(batch, [(1.097,.098,BRONZE),(1.097,.112,BRONZE),
                  (1.065,.112,RUBBED),(1.065,.098,BRONZE)])
    for k in range(-4,5):
        x = k*.239
        top = 2.4+np.sqrt(1.087**2-x*x)
        batch.block(rect(x,top/2,.036,top/2),-.026,.058,.009,IRON,EDGE)
    # A pair of diagonal braces behind the bars transfers the load to the shoe.
    for s in (-1,1):
        strap = np.array([[.003,.277],[.081,.277],[1.05,1.718],[.952,1.718]])
        batch.block(strap if s > 0 else strap[::-1]*[-1,1],-.084,-.018,.009,IRON,EDGE)
    for h in (.28,1.72,2.25):
        batch.profile(rect(0,h,1.144,.064),[(0,.046,IRON),(0,.103,IRON)])
        batch.block(rect(0,h,1.126,.041),.091,.121,.006,BRONZE,RUBBED)
        for k in range(-4,5):
            if k or h == 2.25:
                stud(batch,.239*k,h,.121,.029)
        for s in (-1,1):
            x = s*1.079
            batch.block(rect(x,h,.064,.112),.085,.151,.012,IRON,EDGE)
            stud(batch,x,h,.151,.038)
    # Swaged central joint, based on the existing axial upright.
    for h in (.28,1.72):
        p = np.array([[0,-.202],[.107,-.043],[.107,.043],[0,.202],
                      [-.107,.043],[-.107,-.043]])+[0,h]
        batch.block(p,.049,.153,.009,IRON,EDGE)
        batch.block(np.array([[0,-.103],[.069,0],[0,.103],[-.069,0]])+[0,h],
                    .145,.169,.01,BRONZE,RUBBED)
        stud(batch,0,h,.169,.046)


def brackets(batch):
    for s in (-1,1):
        x = s*1.83
        # Tapered wall plate with a folded keel and a bronze flared head.
        plate = np.array([[0,1.20],[.124,1.398],[.124,2.495],[-.124,2.495],[-.124,1.398]])
        batch.block(plate+[x,0],.222,.298,.014,IRON,EDGE)
        for h in (1.444,2.22):
            batch.block(rect(x,h,.162,.056),.232,.314,.009,BRONZE,RUBBED)
            for dx in (-.104,.104):
                stud(batch,x+dx,h,.314,.024)
        keel = np.array([[0,1.31],[.039,1.455],[.087,2.384],[-.087,2.384],[-.039,1.455]])
        batch.block(keel+[x,0],.271,.37,.031,IRON,EDGE)
        band = np.array([[-.092,2.323],[.092,2.323],[.204,2.615],[-.204,2.615]])
        batch.profile(band+[x,0],[(0,.228,BRONZE),(0,.364,BRONZE),(.036,.400,RUBBED)])
        batch.block(rect(x,2.608,.224,.042),.227,.42,.009,BRONZE,RUBBED)
        batch.block(rect(x,2.344,.127,.031),.272,.41,.007,BRONZE,RUBBED)
        for dx in (-.08,0,.08):
            strip = np.array([[-.016+dx*.6,2.372],[.016+dx*.6,2.372],
                              [.021+dx,2.57],[-.021+dx,2.57]])
            batch.profile(strip+[x,0],[(0,.38,BRONZE),(.004,.413,RUBBED)])


def make_entrance():
    batch = Batch()
    stonework(batch)
    gate(batch)
    brackets(batch)
    return export(batch)


def maps(kind):
    """Local 512 px metal maps. Wrap across U so the beams can use metric UVs."""
    bronze = kind == 'bronze'
    rng = np.random.default_rng(104 if bronze else 105)

    def noise(rows, cols):
        return zoom(rng.normal(size=(rows,cols)), (512/rows,512/cols),
                    order=3, grid_mode=True, mode='grid-wrap')

    def clip(x):
        return np.clip(x,0,1)

    hot = (np.arange(512)[:,None]/512 > .72).astype(float)
    fine = noise(512,512)
    weather = .59*noise(9,11)+.36*noise(26,38)+.23*noise(68,89)
    pits = clip(-noise(241,227)-1.31)
    oxide = clip(-weather*1.45+.015+.28*noise(31,139))*(.91-.57*hot)
    metal = .83+.042*hot-.46*oxide
    base = np.array([145,87,39] if bronze else [49,43,41])
    worn = np.array([201,143,72] if bronze else [90,79,71])
    patina = np.array([46,77,68] if bronze else [70,37,20])
    rough = (.56 if bronze else .69)-.092*hot+.15*oxide+.072*pits+.023*fine
    rgb = base+(worn-base)*hot[...,None]
    rgb = (rgb+(patina-rgb)*oxide[...,None])*(1+.132*weather+.053*fine-.27*pits)[...,None]
    height = .09*noise(65,72)+.17*noise(19,22)+.011*fine-.104*pits
    dv, du = np.gradient(height)
    normal = unit(np.stack([-du,dv,np.ones_like(du)],axis=-1))
    mr = np.stack([np.ones_like(du),rough,metal],axis=-1)
    for values, fmt in [(rgb/255,'JPEG'),(.5+.5*normal,'PNG'),(mr,'PNG')]:
        im = Image.fromarray(np.rint(255*clip(values)).astype('uint8'))
        buf = BytesIO()
        im.save(buf, fmt, optimize=True, quality=94, subsampling=0)
        yield buf.getvalue()
