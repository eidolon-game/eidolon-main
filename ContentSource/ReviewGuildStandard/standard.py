"""Rigid painted timber and metalwork. Coordinates are glTF metres (right, up, out)."""
from io import BytesIO
from math import pi

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

RED, BRASS, GOLD, IRON, OAK, HONEY = range(6)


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


class Standard:
    def __init__(self, origin):
        self.x = origin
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
            points[:, 0] += self.x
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

    def pin(self, x, z, back, r, metal=GOLD):
        self.profile(ring(x, z, r, 6 if r < .016 else 8),
                     [(0, back, IRON), (0, back+r*.43, BRASS), (.46*r, back+r*.84, metal)])

    def export(self, side):
        xyz = np.asarray(self.tris, dtype='<f4')
        t = xyz.astype(float)
        tags = np.array(self.tags)
        e, f = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]
        norm = np.cross(e, f)
        assert np.min(np.linalg.norm(norm, axis=1)) > 1e-10
        norm /= np.linalg.norm(norm, axis=1)[:, None]
        # Dominant-axis projection. Use a narrow material strip for each trim.
        x, h, d = t.transpose(2, 0, 1)
        x = x-self.x
        axis = np.argmax(np.abs(norm), axis=1)[:, None]
        a = np.where(axis == 0, d-.25, x)
        b = np.where(axis == 1, .25-d, 2.34-h)
        base = tags[:, None] == RED
        u = np.where(base, 88+176*side + a*200,
                     352+(tags[:, None]-1)*32 + 16 + a*23)
        # Run the grain along each mitred stroke. For the horizontal foot
        # turn the two UV coordinates together to preserve handedness.
        light = (tags[:, None] == HONEY) & (axis == 2)
        sill = light & (np.ptp(x, axis=1)[:, None] > .35)
        diag = np.sign(x.mean(1))[:, None]*x - (.291/.669)*(2.83-h)
        v = 256 + b*213
        u = np.where(light, 496 + (diag+.047)*282, u)
        u = np.where(sill, 496 + (2.201-h)*247, u)
        v = np.where(sill, 256 + x*615, v)
        uv = (np.stack([u, v], axis=-1)/512).astype('<f4')
        assert (uv > 0).all() and (uv < 1).all()
        g, j = uv[:, 1].astype(float)-uv[:, 0], uv[:, 2].astype(float)-uv[:, 0]
        det = g[:, 0]*j[:, 1]-j[:, 0]*g[:, 1]
        assert np.all(abs(det) > 1e-12)
        tangent = (e*j[:, 1:]-f*g[:, 1:])/det[:, None]
        tangent /= np.linalg.norm(tangent, axis=1)[:, None]
        tangent = np.c_[tangent, np.sign(det)]
        # Weld only equivalent face corners, retaining intentional hard edges.
        fields = np.concatenate([xyz, np.repeat(norm[:, None], 3, 1).round(6), uv,
                                 np.repeat(tangent[:, None], 3, 1).round(6)], axis=2)
        unique, indices = np.unique(fields.astype('<f4').reshape(-1, 12), axis=0, return_inverse=True)
        return np.split(unique, [3, 6, 8], axis=1), indices.reshape(-1, 3)


def make_standard(side, x, board, source):
    model = Standard(x)
    for tri in board:
        model.face(*tri, RED)
    block, profile, pin = model.block, model.profile, model.pin
    _, bar, base, left, right, arm_l, arm_r = source
    ztop = bar[1]
    half = .5*(right[0]-left[0])

    # The bridge rests on two masonry anchors. Collars descend over the timber.
    for hand in (-1, 1):
        a = hand*.282
        block(rect(a, ztop, .035, .038), .029, .232, .006, IRON)
        block(rect(a, ztop-.039, .054, .092, .018), .192, .309, .008, IRON)
        block(rect(a, ztop-.04, .035, .081, .012), .303, .316, .004, BRASS)
        pin(a, ztop-.066, .314, .018)
    block(rect(0, ztop, .475, .045, .015), .218, .293, .012, IRON)
    for hand in (-1, 1):
        block(rect(hand*.431, ztop, .024, .051, .009), .213, .299, .006, BRASS)
    # Chamfered timber frame with brass runners and a recessed red field.
    w = half+.028
    rim = np.array([(-.208, 1.268), (.208, 1.268), (w, 1.407), (w, 3.29),
                    (.275, 3.415), (-.275, 3.415), (-w, 3.29), (-w, 1.407)])
    profile(rim, [(0, .251, OAK), (0, .270, OAK), (.007, .277, BRASS),
                  (.014, .277, GOLD), (.021, .271, BRASS), (.032, .271, OAK),
                  (.038, .280, BRASS), (.044, .280, GOLD), (.052, .267, BRASS),
                  (.057, .263, OAK), (.057, .251, OAK)], closed=True)
    for hand in (-1, 1):
        for z in (1.53, 2.34, 3.17):
            pin(hand*(w-.026), z, .268, .014, BRASS)
    # Retain the original triangular mark and horizontal sill. The backing
    # seats it on the board. The mitres meet on a single continuous ridge.
    z0 = base[1]-.049
    apex = .5*(arm_l[1]+arm_r[1])+.33
    span = .5*(arm_r[0]-arm_l[0])+.186
    sigil = np.array([(-span, z0), (span, z0), (0, apex)])
    profile(sigil, [(0, .250, IRON), (0, .272, IRON), (.010, .282, OAK),
                    (.017, .282, BRASS), (.019, .293, BRASS), (.028, .302, GOLD),
                    (.042, .307, HONEY), (.057, .302, HONEY), (.062, .295, GOLD),
                    (.068, .279, BRASS), (.079, .272, OAK), (.079, .25, IRON)], True)
    block(rect(0, base[1]-.009, .228, .022, .012), .297, .312, .004, BRASS)
    for hand in (-1, 1):
        pin(hand*.218, base[1]-.009, .307, .022)
    pin(0, apex-.103, .301, .024)
    return model.export(side)


def maps():
    """Two separate painted faces plus five strips for their trim, in one atlas."""
    size = 512
    y, x = np.indices((size, size), dtype=float)+.5
    rng = np.random.default_rng(642)

    def noise(w, h):
        field = rng.normal(size=(h, w))
        return map_coordinates(field, [y*h/size, x*w/size], order=3, mode='reflect')

    def fade(t):
        a = np.clip(t, 0, 1)
        return a*a*(3-2*a)

    # Long pores, slight wandering cut, a few knots under the red stain.
    u = (x % 176-88)/200
    z = 2.34+(256-y)/213
    knot = np.zeros_like(x)
    shift = 1.8*noise(13, 4)+.64*noise(41, 8)+.17*noise(130, 24)
    for k, h, r in [(45, 188, 1), (121, 400, .64), (217, 306, .9), (303, 119, .55)]:
        dx, dy = (x-k)/r, (y-h)/r
        d = (dx/6.4)**2+(dy/15)**2
        shift += dx*1.85*np.exp(-.24*d)
        knot += np.exp(-.93*d)
    bands = x+shift
    grain = (.46*np.sin(bands*1.55)+.25*np.sin(bands*.69)+.66*noise(217, 6)
             + .53*noise(107, 18)+.31*noise(361, 39))
    dust = noise(330, 379)
    rough = noise(52, 49)
    cloud = noise(14, 8)
    # Wear follows raised mouldings and lower end grain. Keep the middle quiet.
    dist = np.minimum(.326-np.abs(u), np.minimum(3.358-z, z-1.325))
    dist = np.minimum(dist, (z-1.325-.795*(np.abs(u)-.183))*.78)
    dist = np.minimum(dist, (3.358-z-1.157*(np.abs(u)-.25))*.65)
    scar = fade((.028-dist)/.032)*fade((rough+.77*dust-.02)/1.2)
    shadow = np.exp(-np.maximum(0, dist)*23)
    grain_drop = np.exp(-((z-1.35)/.24)**2)
    shine = fade((grain+.4*cloud+dust*.28-.68)*1.7)
    glaze = 1+.072*grain+.026*dust+.032*rough+.041*cloud-.24*knot-.27*shadow-.14*grain_drop
    base = glaze[..., None]*np.array([114, 14, 24])
    base += (scar+.095*shine)[..., None]*np.array([49, 63, 24])
    # Broken gilt fillet just inside the existing brass border.
    rub = fade((noise(32, 18)+.56*dust+.55)/1.62)
    line = np.exp(-((dist-.027)/.0046)**2)*(.15+.85*rub)
    base += line[..., None]*np.array([94, 91, 27])
    relief = .46*grain+.17*dust+.15*rough-.95*scar-.75*knot-.47*line
    roughness = 186 + 13*grain + 7*rough + 11*scar + 8*cloud - 42*line
    metal = np.zeros_like(x)
    # Each strip has its own aged finish. The running grain of the light wood
    # diverges along the sloping legs, anchored to local panel coordinates.
    fleck = noise(251, 198)
    wear = fade((noise(47, 32)+.5*fleck+.38*dust-.93)/1.35)
    for i, (rgb, value, metallic) in enumerate([
            ((163, 94, 43), 139, 233), ((237, 166, 72), 108, 225),
            ((64, 58, 59), 134, 202), ((67, 22, 16), 166, 0),
            ((190, 106, 35), 161, 0)]):
        mask = (x >= 352+i*32) & (x < 384+i*32)
        patina = wear*([.82, .28, .53, 0, 0][i])
        intensity = 1+.025*dust+.034*rough+.052*cloud+.026*fleck
        if i >= 3:
            intensity += .105*grain
        rgb_map = intensity[..., None]*rgb
        base[mask] = (rgb_map*(1-patina[..., None])+patina[..., None]*(47, 65, 53))[mask]
        relief[mask] = (.22*rough+.15*dust+.16*fleck-.66*patina)[mask]
        roughness[mask] = (value+9*dust+12*rough+31*patina)[mask]
        metal[mask] = metallic*(1-.58*patina[mask])

    def half(v):
        return v.reshape(256, 2, 256, 2).mean((1, 3))

    dh, dw = np.gradient(gaussian_filter(half(relief), .48))
    normal = np.stack([-dw, dh, np.ones_like(dh)], axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    packed = np.stack([np.full_like(dh, 255), half(roughness), half(metal)], axis=-1)

    def encode(rgb, fmt):
        buffer = BytesIO()
        data = np.clip(np.rint(rgb), 0, 255).astype(np.uint8)
        opt = dict(quality=95, subsampling=0) if fmt == 'JPEG' else dict(compress_level=9)
        Image.fromarray(data).save(buffer, fmt, **opt)
        return buffer.getvalue()

    return encode(base, 'JPEG'), encode(127.5*(1+normal), 'PNG'), encode(packed, 'PNG')
