"""Arched oak leaf, ironwork and bronze. Coordinates in glTF metres (right, up, out)."""
from io import BytesIO
from math import pi

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, zoom

IRON, STEEL, BRONZE, RUBBED, OAK = range(5)


def inset(p, gap):
    d = np.roll(p, -1, axis=0)-p
    n = np.stack([-d[:, 1], d[:, 0]], axis=1)/np.linalg.norm(d, axis=1)[:, None]
    m = np.roll(n, 1, axis=0)
    return p + gap*(n+m)/(1+(n*m).sum(1))[:, None]


def rect(x, z, rx, rz, cut=0):
    if not cut:
        return np.array([(-rx, -rz), (rx, -rz), (rx, rz), (-rx, rz)]) + (x, z)
    a, b = rx-cut, rz-cut
    return np.array([(-a, -rz), (a, -rz), (rx, -b), (rx, b), (a, rz),
                     (-a, rz), (-rx, b), (-rx, -b)]) + (x, z)


def ring(x, z, r, count=8):
    theta = (np.arange(count)+.5)*2*pi/count
    return np.stack([x+r*np.cos(theta), z+r*np.sin(theta)], axis=-1)


class Batch:
    def __init__(self):
        self.tris, self.tags = [], []

    def face(self, a, b, c, material):
        self.tris.append([a, b, c])
        self.tags.append(material)

    def profile(self, outline, sections, closed=False):
        """Sweep a mitred cross section around a convex CCW outline."""
        n = len(outline)
        layers = []
        for gap, depth, mat in sections:
            points = inset(outline, gap)
            layers.append(np.c_[points, np.full(n, depth)])
        if not closed:
            for k in range(2, n):
                self.face(layers[0][0], layers[0][k], layers[0][k-1], sections[0][2])
                self.face(layers[-1][0], layers[-1][k-1], layers[-1][k], sections[-1][2])
        links = range(len(layers)) if closed else range(1, len(layers))
        for j in links:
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


    def pin(self, x, z, d, r):
        self.profile(ring(x, z, r), [(0, d-.004, IRON), (0, d+.004, BRONZE),
                                      (.54*r, d+.004+.45*r, RUBBED)])

    def export(self):
        xyz = np.asarray(self.tris, dtype='<f4')
        t = xyz.astype(float)
        tags = np.array(self.tags)[:, None]
        e, f = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]
        norm = unit(np.cross(e, f))
        x, h, d = t.transpose(2, 0, 1)
        axis = np.argmax(np.abs(norm), axis=1)[:, None]
        # Planar cut for the wood. Keep small bevels with the front face.
        if (tags == OAK).all():
            front = abs(norm[:, 2:]) > .4
            u = np.where((axis == 0) & ~front, x+.4*(.176-d)*np.sign(norm[:, :1]), x)
            v = np.where((axis == 1) & ~front, h+.24*(.176-d), h)
            uv = np.stack([.5+u/1.6, 1-(v+.09)/2.9], axis=-1)
        else:
            # Four horizontal strips. Unwrap the eye separately.
            band = np.where(h.mean(1, keepdims=True) < .75, .41,
                            np.where(h.mean(1, keepdims=True) > 1.44, 1.66, 1.159))
            a = np.where(axis == 0, d-.20, x)
            b = np.where(axis == 1, d-.20, h-band)
            high = band == 1.159
            u = np.where(high, .49 + (a - np.where(axis == 0, 0, .463))*2.7, .65+a*.826)
            v = np.array([.125, .375, .565, .695])[tags]-b*np.where(tags >= 2, .36, .72)
            uv = np.stack([u, v], axis=-1)
        return pack(xyz, uv, np.repeat(norm[:, None], 3, axis=1))


def unit(v):
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    assert np.min(length) > 1e-10
    return v/length


def pack(xyz, uv, normals, tangent=None):
    assert (uv > 0).all() and (uv < 1).all()
    uv = uv.astype('<f4')
    e, f = xyz[:, 1].astype(float)-xyz[:, 0], xyz[:, 2].astype(float)-xyz[:, 0]
    g, j = uv[:, 1].astype(float)-uv[:, 0], uv[:, 2].astype(float)-uv[:, 0]
    det = g[:, 0]*j[:, 1]-j[:, 0]*g[:, 1]
    assert np.all(abs(det) > 1e-12)
    raw = ((e*j[:, 1:]-f*g[:, 1:])/det[:, None])[:, None]
    if tangent is not None:
        raw = tangent
    tan = unit(raw-normals*(raw*normals).sum(axis=-1, keepdims=True))
    sign = np.repeat(np.sign(det)[:, None, None], 3, axis=1)
    fields = np.concatenate([xyz, normals.round(6), uv, tan.round(6), sign], axis=2)
    unique, indices = np.unique(fields.astype('<f4').reshape(-1, 12), axis=0, return_inverse=True)
    return np.split(unique, [3, 6, 8], axis=1), indices.reshape(-1, 3)


def pull(x, z, depth, radius):
    """Continuous cast loop. More stock and a rubbed lip on the lower arc."""
    n, m = 36, 10
    i, j = np.mgrid[:n, :m]
    theta, phi = 2*pi*i/n+pi/2, 2*pi*j/m
    bottom = .5-.5*np.sin(theta)
    r = .0125+.007*bottom**2
    c, s = np.cos(theta), np.sin(theta)
    p, q = np.cos(phi), np.sin(phi)
    xyz = np.stack([x+c*(radius+r*p), z+s*(radius+r*p), depth+r*q], axis=-1)
    dt = np.stack([-s*(radius+r*p)-.007*c*c*p*bottom,
                   c*(radius+r*p)-.007*c*s*p*bottom, -.007*c*q*bottom], axis=-1)
    normal = unit(np.cross(dt, np.stack([-c*q, -s*q, p], axis=-1)))
    indices = np.stack([i, j], axis=-1).reshape(-1, 1, 2) + np.array(
        [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]])
    a, b = indices.reshape(-1, 3, 2).transpose(2, 0, 1)
    # Seam on the top, under the socket. Keep the lower arc on polished metal.
    uv = np.stack([.02+.96*a/n, .974-.190*b/m], axis=-1)
    return pack(xyz[a % n, b % m], uv, normal[a % n, b % m], dt[a % n, b % m])


def make_door(lo, hi):
    wood, iron = Batch(), Batch()
    centers = (lo+hi)/2
    for left, right in zip(lo[:8], hi[:8]):
        # Follow a concentric arc inside the original fifteen voussoirs.
        x0, x1 = left[0], right[0]
        angle = np.linspace(np.arccos(x1/.718), np.arccos(x0/.718), 5)
        arc = np.stack([.718*np.cos(angle), 2.035+.718*np.sin(angle)], axis=1)
        outline = np.vstack([[[x0, left[1]], [x1, left[1]]], arc])
        wood.block(outline, left[2], right[2], .005, OAK)

    for key in (8, 14):
        h = centers[key, 1]
        # Swaged hinge root, tapering towards a small spear-shaped end.
        strap = np.array([[-.701,-.068], [-.60,-.068], [.21,-.034], [.267,0],
                          [.21,.034], [-.60,.068], [-.701,.068]]) + [0,h]
        iron.profile(strap, [(0, .172, IRON), (0, .198, IRON), (.006, .204, STEEL),
                             (.013, .204, IRON), (.016, .206, STEEL), (.02, .206, IRON)])
        tip = np.array([[.103,0], [.205,-.072], [.239,-.068], [.302,0], [.239,.068],
                        [.205,.072]]) + [0,h]
        iron.block(tip, .179, .214, .009, IRON, STEEL)
        iron.block(rect(-.683, h, .029, .119, .012), .168, .239, .011, IRON, STEEL)
        for sign in (-1, 1):
            iron.block(rect(-.683, h+sign*.079, .032, .014), .193, .242, .006, BRONZE)
        for k, (a, b, _) in enumerate(centers[key+1:key+6]):
            iron.pin(a, b, .214 if k == 4 else .206, .026 if k in (0,4) else .021)

    x, h, d = centers[20:32].mean(axis=0)
    radius = centers[20,0]-x
    z = centers[-1,1]
    # Retain the diamond. A stepped forged edge frames a recessed centre.
    plate = np.array([[0,-.139], [.112,-.012], [.112,.012], [0,.139],
                      [-.112,.012], [-.112,-.012]])+[x,z]
    iron.profile(plate, [(0,.170,IRON), (0,.192,IRON), (.005,.197,STEEL),
                         (.012,.197,IRON), (.014,.200,BRONZE), (.018,.200,BRONZE),
                         (.021,.196,IRON)])
    for a, b in [(-.077,0), (.077,0), (0,.092), (0,-.092)]:
        iron.pin(x+a, z+b, .196, .011)
    iron.block(ring(x, h+radius, .054, 12), .190, .236, .009, IRON, STEEL)
    # Turn an axial profile sideways to capture the top of the loop.
    sleeve = Batch()
    sleeve.profile(ring(0, 0, .036, 16), [
        (.005,-.039,BRONZE), (0,-.035,RUBBED), (0,-.027,BRONZE), (.005,-.023,BRONZE),
        (.005,.023,IRON), (0,.027,RUBBED), (0,.035,BRONZE), (.005,.039,BRONZE)])
    for triangle, tag in zip(sleeve.tris, sleeve.tags):
        iron.face(*(np.asarray(triangle)[:, [2,0,1]] + [x,h+radius,d]), tag)
    body, body_idx = iron.export()
    hoop, hoop_idx = pull(x, h, d, radius)
    hardware = [np.concatenate(parts) for parts in zip(body, hoop)]
    return {2: (hardware, np.concatenate([body_idx, hoop_idx+len(body[0])])), 4: wood.export()}


def maps(name):
    """Embedded maps from seeded fields. No external inputs."""
    rng = np.random.default_rng(819)
    H, W = (1024 if name == 'Oak' else 512), 512
    v, u = np.mgrid[:H, :W]
    u, v = (u+.5)/W, (v+.5)/H

    def noise(rows, cols):
        field = rng.normal(size=(rows, cols))
        return zoom(field, (H/rows, W/cols), order=3, mode='reflect')

    def clip(t):
        return np.clip(t, 0, 1)

    fine = noise(H, W)
    if name == 'Oak':
        x, z = 1.6*(u-.5), 2.9*(1-v)-.09
        index = np.clip(np.floor(x/.178+4).astype(int), 0, 7)
        local = x-(index-3.5)*.178
        stain = np.array([-.08, .105, .01, -.115, .025, .08, -.14, .035])[index]
        # Irregular fibres bend locally around knots. Short dark pores break
        # up the longer streaks. No sine-wave contour pattern.
        warp = .006*noise(7, 17)+.002*noise(19, 21)
        knots = np.zeros_like(x)
        for a, b, w in [(-.611, 1.44, .022), (-.398, .86, .016), (-.26, 2.16, .027),
                        (-.083, 1.81, .016), (.153, .24, .015), (.282, 1.3, .019),
                        (.459, 2.20, .029), (.65, .754, .018), (.393, .85, .009)]:
            dx, dy = x-a, z-b
            r = np.hypot(dx+.064*dy, dy*.38)/w
            warp -= .68*dx*np.exp(-.23*r**2)
            knots += np.exp(-3*r**2) + .22*np.exp(-17*(r-1.17)**2)
        def grain(rows, cols):
            field = rng.normal(size=(rows, cols))
            return map_coordinates(field, [v*rows, (u+warp/1.6)*cols], mode='reflect')
        streak = .065*grain(6, 58)+.061*grain(13, 180)+.085*grain(30, 468)
        pores = np.maximum(grain(89, 505)-.82, 0)
        edge = np.exp(-((abs(local)-.083)/.008)**2)
        dirt = clip((.27-z+.044*noise(11, 37))/.24)
        touch = np.exp(-((x-.464)/.19)**2-((z-1.034)/.21)**2)
        shadow = np.exp(-((x-.463)/.119)**2-((z-1.153)/.14)**2)
        for level in (.41, 1.66):
            shadow += np.exp(-((z-level+.014)/.065)**2)*clip((.31-x)*14)
        patina = .078*noise(9, 18)+.036*noise(40, 58)+.03*fine
        tone = 1+stain+streak+patina-.33*pores-.55*knots-.26*dirt+.12*touch-.26*shadow
        tone += edge*(.11+.06*noise(126, 30))
        rgb = tone[...,None]*[107,70,47]+(dirt+.37*noise(12,22))[...,None]*[-4,5,10]
        micro = 1.35*streak-.27*pores-.4*knots+.012*fine
        metal = 0*u
        rough = .68-.16*touch+.042*noise(20, 24)-.052*edge-.35*streak
        step = 2
    else:
        tag = np.searchsorted([.25,.5,.63], v)
        # Dark iron, burnished bevel, aged bronze, polished bronze.
        base = np.array([[72,61,55],[139,124,100],[166,105,55],[231,170,91]])[tag]
        wear = .6*noise(14,14)+.35*noise(38,38)+.18*noise(113,113)
        contact = clip(.10-.75*np.cos((u-.02)/.96*2*pi)+.31+.10*wear)
        polish = np.where(v > .76, contact, (tag == RUBBED)*1.)
        base = np.where((v > .76)[...,None], [148,93,45]+polish[...,None]*[84,80,54], base)
        patina = clip((-wear-.11)*1.45)*(.88-.56*polish)
        pits = clip(-noise(236,236)-1.05)
        marks = np.maximum(noise(224,16)-1.6,0)
        rgb = base*(1+.088*wear+.047*fine-.37*pits+.125*marks)[...,None]
        oxide = np.where((tag < 2)[...,None], [46,33,26], [48,68,58])
        rgb = rgb+(oxide-rgb)*patina[...,None]
        micro = .084*noise(71,71)+.11*noise(19,19)+.022*fine-.146*pits+.038*marks
        metal = np.array([.67,.81,.77,.79])[tag]-.39*patina
        rough = np.array([.56,.44,.47,.50])[tag]+.20*patina+.1*pits+.034*fine-.16*polish
        step = 1

    def reduce(a):
        return a.reshape(H//step, step, W//step, step).mean((1,3))
    dv, du = np.gradient(reduce(micro))
    normal = unit(np.stack([-du, dv, np.ones_like(du)], axis=-1))
    mr = np.stack([np.ones_like(du), reduce(rough), reduce(metal)], axis=-1)
    for values, fmt in [(rgb/255, 'JPEG'), (.5+.5*normal, 'PNG'), (mr, 'PNG')]:
        im = Image.fromarray(np.rint(255*clip(values)).astype('uint8'))
        buf = BytesIO()
        im.save(buf, fmt, optimize=True, quality=94, subsampling=0)
        yield buf.getvalue()
