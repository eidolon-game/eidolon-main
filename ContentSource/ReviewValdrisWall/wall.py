"""Courtyard perimeter. Local axes run along the wall, upwards, then into the court."""
from io import BytesIO
from math import pi

import numpy as np
from PIL import Image
from scipy.ndimage import zoom

FIELD, DRESSING, SLATE = range(3)


def normalized(v):
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    assert length.min() > 1e-9
    return v/length


def inset(poly, step):
    edges = np.roll(poly,-1,axis=0)-poly
    n = normalized(np.stack([-edges[:,1],edges[:,0]],axis=1))
    prev = np.roll(n,1,axis=0)
    return poly + step*(n+prev)/(1+(n*prev).sum(1))[:,None]


class Masonry:
    def __init__(self):
        self.points, self.tags = [], []
        self.rng = np.random.default_rng(309)

    def orient(self, origin, inward):
        self.origin = np.asarray(origin)
        self.frame = np.array([[inward[2],0,-inward[0]],[0,1,0],inward])
        assert np.linalg.det(self.frame) == 1

    def solid(self, poly, back, front, mat, chamfer=0):
        """A convex dressed stone with a mitred front bevel."""
        outline = np.asarray(poly, dtype=float)
        count = len(poly)
        rings = [(outline,back),(outline,front-chamfer)]
        if chamfer:
            rings.append((inset(outline,chamfer),front))
        layers = [np.c_[p, np.full(count,d)] for p,d in rings]
        faces = []
        for j in range(2,count):
            faces.append(layers[0][[0,j,j-1]])
            faces.append(layers[-1][[0,j-1,j]])
        for a,b in zip(layers,layers[1:]):
            for i in range(count):
                k = (i+1)%count
                faces.extend(([a[i],a[k],b[k]],[a[i],b[k],b[i]]))
        points = np.asarray(faces)
        self.points.extend(points@self.frame + self.origin)
        # Project in each stone's own frame. Random start shifts the repeat at the piers.
        self.tags.extend([(mat, (outline[:,1].max()+outline[:,1].min())*.5,
                           self.rng.uniform(0,1), self.frame, self.origin,
                           np.ptp(outline[:,1]), outline[:,0].mean())]*len(points))

    def block(self, a, b, low, top, back, front, mat=DRESSING, bevel=.022):
        self.solid([(a,low),(b,low),(b,top),(a,top)],back,front,mat,bevel)

    def arch(self, x, half):
        # Shallow blind relieving arch. Individual stones have radial joints.
        spring = 4.53
        for i in range(11):
            key = i == 5
            a, b = np.array([i+.009,i+.991])*pi/11
            r, s = half-.83, 1.84
            def point(t, dr):
                return x+(r+dr)*np.cos(t), spring+(s+dr)*np.sin(t)
            bottom, top = (-.14,.53) if key else (0,.374)
            self.solid([point(a,bottom),point(a,top),point(b,top),point(b,bottom)],
                       .026,.215 if key else self.rng.uniform(.147,.174),DRESSING,.025)

    def pier(self, x):
        # Buttress spanning two neighbouring arch feet. The lower band runs
        # through its base. Course joints never open through the backing.
        b = self.block
        b(x-.84,x+.84,.005,.72,-.14,.218,SLATE,.043)
        b(x-.805,x+.805,.70,.91,.033,.214,DRESSING,.029)
        for k in range(5):
            w = .715-k*.028
            z = .90+k*.668
            b(x-w,x+w,z,z+.661,.029,.169+.005*(k%2),DRESSING,.018)
        b(x-.77,x+.77,4.228,4.43,.027,.193,SLATE,.025)
        b(x-.88,x+.88,4.40,4.55,.022,.218,DRESSING,.024)
        # A narrower spine rises in the spandrel to the parapet.
        b(x-.330,x+.330,4.54,7.22,.030,.165,DRESSING,.032)
        b(x-.44,x+.44,6.90,7.19,.035,.219,SLATE,.033)

    def merlon(self, x, width, top, high):
        w = width/2
        # Chamfered shoulders and coping distinguish heavy and low merlons.
        bottom, shoulder = 7.695, top-.15
        a = .124 if high else .074
        poly = [(x-w,bottom),(x+w,bottom),(x+w,shoulder-a),
                (x+w-a,shoulder),(x-w+a,shoulder),(x-w,shoulder-a)]
        self.solid(poly,-.23,.204 if high else .169,DRESSING,.024)
        self.solid([(x-w+.013,shoulder-.021),(x+w-.013,shoulder-.021),
                    (x+w-.013,top-.074),(x+w-.136,top),(x-w+.136,top),
                    (x-w+.013,top-.074)],-.258,.242,SLATE,.021)

    def side(self, span, count, maximum):
        half = span/count
        for i in range(count):
            left = -span+2*half*i
            x = left+half
            # Keep the original wall centre lines. A narrow overlap is hidden by each pier.
            self.block(left-.004,left+2*half+.004,.002,7.54,-.22,.047+i*.0001,FIELD,0)
            self.block(left+.02,left+2*half-.02,.003,.592,.005,.137,SLATE,.03)
            self.block(left+.03,left+2*half-.03,.577,.74,.011,.166,DRESSING,.021)
            self.arch(x, half)
            if i:
                self.pier(left)
                self.merlon(left,1.49,maximum,True)
            if count == 6:
                for sign in (-1,1):
                    self.merlon(x+sign*1.03,1.025,8.345,False)
            else:
                self.merlon(x,1.715,8.435,False)
        for low,top,back,front,mat in [(7.13,7.335,-.086,.22,DRESSING),
                                       (7.314,7.584,-.22,.162,SLATE),
                                       (7.55,7.75,-.28,.28,DRESSING)]:
            self.block(-span,span,low,top,back,front,mat,.03)

    def corner(self, x):
        # Two returns of the same corner pier. One coping per corner.
        sign = np.sign(x)
        center = x-sign*.47
        for j in range(7):
            self.block(center-.74,center+.74,.008+j*1.055,1.055*(j+1),-.205,
                       .211-.009*(j%2),DRESSING,.027)
        self.block(center-.75,center+.75,.015,.903,-.21,.218,SLATE,.036)
        self.block(center-.706,center+.706,4.214,4.554,.006,.219,SLATE,.032)
        self.block(center-.748,center+.748,6.955,7.205,.017,.219,DRESSING,.025)

    def export(self):
        xyz = np.array(self.points,dtype='<f4')
        material, center, shift, frames, origins, rises, centers = map(np.array,zip(*self.tags))
        e,f = xyz[:,1].astype(float)-xyz[:,0],xyz[:,2].astype(float)-xyz[:,0]
        n = normalized(np.cross(e,f))
        local = (xyz-origins[:,None,:])@frames.transpose(0,2,1)
        a,h,d = local.transpose(2,0,1)
        dominant = np.argmax(abs(np.einsum('tij,tj->ti',frames,n)),axis=1)[:,None]
        height = np.where(dominant == 1,d,h-center[:,None])
        s = np.where(dominant == 0,d,a)
        field = material[:,None] == FIELD
        # Wrap horizontally only. All UVs in a triangle stay on one material band.
        # Rotate the mapping on tall blocks to avoid stretched upright streaks.
        tall = ~field & (rises[:,None] > 1.65) & (dominant != 1)
        scale = np.minimum(.116,.115/rises[:,None])
        t = np.where(tall, np.where(dominant == 0,d,a-centers[:,None])*.075, height*scale)
        u = shift[:,None]+np.where(tall,-height,s)/8
        v = np.where(field,.751-np.where(dominant == 1,d+.36,h)*.096,
                     np.where(material[:,None] == DRESSING,.837-t,.953-t*.61))
        uv = np.stack([u,v],axis=-1).astype('<f4')
        assert (v > 0).all() and (v < 1).all()
        g,j = uv[:,1].astype(float)-uv[:,0], uv[:,2].astype(float)-uv[:,0]
        det = g[:,0]*j[:,1]-j[:,0]*g[:,1]
        assert abs(det).min() > 1.e-12
        tangent = normalized((e*j[:,1:]-f*g[:,1:])/det[:,None])
        tangent = np.c_[tangent,np.sign(det)]
        data = np.concatenate([xyz,np.repeat(n[:,None],3,axis=1).round(6),uv,
                               np.repeat(tangent[:,None],3,axis=1).round(6)],axis=2)
        vertices, indices = np.unique(data.astype('<f4').reshape(-1,12),axis=0,return_inverse=True)
        return np.split(vertices,[3,6,8],axis=1), indices.reshape(-1,3)


def make_wall(lo, hi):
    m = Masonry()
    dx, maximum, dz = hi.max(0)
    assert np.allclose(lo.min(0)[[0,2]],[-dx,-dz])
    for sign in (-1,1):
        for long in (True,False):
            if long:
                span = round(dz-.28,3)
                m.orient((sign*round(dx-.28,3),0,0),(-sign,0,0))
            else:
                span = round(dx-.28,3)
                m.orient((0,0,sign*round(dz-.28,3)),(0,0,-sign))
            m.side(span,6 if long else 4,maximum)
            for hand in (-1,1):
                m.corner(hand*span)
                if long:
                    m.merlon(hand*(span-.56),1.58,maximum,True)
    return m.export()


def maps():
    """Laid masonry, warm cut stone, and dark coping. All sources are procedural."""
    rng = np.random.default_rng(9007)
    size = 1024
    v,u = (np.mgrid[:size,:size]+.5)/size

    def noise(rows, cols):
        return zoom(rng.normal(size=(rows,cols)), (size/rows,size/cols),
                    order=3,mode='grid-wrap',grid_mode=True)

    def saturate(q):
        return np.clip(q,0,1)

    def smooth(q):
        t = saturate(q)
        return t*t*(3-2*t)

    fine, grit, chisel = noise(1024,1024),noise(394,392),noise(137,142)
    mottle = .47*noise(13,16)+.35*noise(39,41)+.18*noise(95,94)
    rain = noise(5,82)*.58+noise(12,169)*.24+noise(47,256)*.16
    # V follows height. Row heights and bond lengths vary independently.
    h = (.751-v)/.096
    y = h+.013*noise(18,17)+.005*chisel+.002*grit
    x = u*8+.009*noise(31,27)+.003*chisel+.002*grit
    rows = np.r_[-.65,-.18,.30,.77,1.14,1.52,1.97,2.33,2.69,3.12,3.52,3.92,
                 4.34,4.73,5.07,5.48,5.85,6.24,6.65,7.08,7.52,7.98,8.51]
    distance, value, tint = (np.zeros_like(h) for _ in range(3))
    for i,(low,top) in enumerate(zip(rows,rows[1:])):
        use = (y >= low)&(y < top)
        count = rng.integers(9,13)
        lengths = rng.uniform(.55,1.27,count)
        edges = np.r_[0,np.cumsum(lengths)*8/lengths.sum()]
        local = (x[use]+.36*(i%2)+rng.random()*.16)%8
        j = np.searchsorted(edges,local)-1
        a = np.minimum(local-edges[j],edges[j+1]-local)
        b = np.minimum(y[use]-low,top-y[use])
        distance[use] = np.minimum(a,b)-.020*np.exp(-abs(a-b)*34)
        value[use] = rng.uniform(.89,1.11,count)[j]
        tint[use] = rng.normal(size=count)[j]
    stone = smooth((distance-.004-.003*grit)/.021)
    edge = np.exp(-((distance-.029-.005*chisel)/.018)**2)
    cracks = saturate((.046-abs(chisel+.27*grit))*21)*saturate(mottle-.14)
    pits = saturate((-grit-1.35)*.84)
    wet = smooth((1.66-h+.38*rain+.13*mottle)/1.25)
    moss = smooth((wet+.29*mottle+.28*rain-.55)*1.65)
    runoff = saturate((h-4.65)*.36)*saturate(rain+.18)
    tone = 1+.11*mottle+.042*chisel+.033*grit+.048*fine-.14*pits-.19*cracks
    # Ashlar on the face is less reflective than the rubbed coping stones.
    scale = (.63*(1-stone)+stone*value+.068*edge)*(1-.27*wet-.34*runoff)
    wall = scale[...,None]*([114,110,103]+tint[...,None]*[3,1,-2])
    wall += moss[...,None]*[-8,3,-15]
    trim = v > .766
    dark = v > .908
    dress = np.where(dark[...,None],[90,87,82],[143,134,118])
    trim_tone = 1+.117*mottle-.043*rain+.032*noise(36,178)
    rgb = np.where(trim[...,None],dress*trim_tone[...,None],wall)*tone[...,None]
    depth = .090*chisel+.065*grit+.025*fine-.16*pits-.14*cracks
    depth += np.where(trim,.22*mottle,1.08*stone+.16*value+.14*mottle)
    rough = .738+.047*grit+.048*mottle-.147*wet+.04*moss
    rough = np.where(trim,.691+.05*rain+.038*grit,rough)

    def half(a):
        return a.reshape(512,2,512,2).mean((1,3))

    height = half(depth)
    dv = np.gradient(height,axis=0)
    du = (np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.5
    normal = normalized(np.stack([-du,dv,np.ones_like(height)],axis=-1))
    mr = np.stack([np.ones_like(height),half(rough),np.zeros_like(height)],axis=-1)
    for values, fmt in [(rgb/255,'JPEG'),(.5+.5*normal,'PNG'),(mr,'PNG')]:
        im = Image.fromarray(np.rint(255*saturate(values)).astype('uint8'))
        buf = BytesIO()
        im.save(buf, fmt, optimize=True, quality=93, subsampling=0)
        yield buf.getvalue()
