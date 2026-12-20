"""Superfici chiuse e materiali del gigante di sale. Solo libreria standard.

Coordinate di officina in metri, come il mondo UE prima della scala x100.
Un file per perno, una mesh per file, una primitiva per materiale.
"""
import json
import math
import random
import struct
import zlib
from collections import defaultdict
from math import cos, sin, tau

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ORIGIN = (0, 0, 0)

# Colore lineare, metallo, rugosità, emissione. Gli intarsi usano la pietra
# solo come microstruttura, le superfici luminose mantengono il proprio colore.
PALETTE = {
    "Basalto": ((.115, .121, .119), .028, .87, None),
    "Torre":   ((.294, .253, .206), .06, .83, None),
    "Osso":    ((.525, .465, .375), .045, .78, None),
    "Sale":    ((.77, .742, .669), .055, .61, None),
    "Carbone": ((.031, .024, .022), .015, .92, None),
    "Ombra":   ((.006, .004, .005), .0, .98, None),
    "Bronzo":  ((.508, .236, .062), .71, .58, None),
    "Verderame": ((.080, .173, .157), .28, .74, None),
    "Vena":    ((.32, .004, .001), .24, .45, (.42, .009, .001)),
    "Occhio":  ((.83, .079, .006), .04, .20, (.92, .081, .004)),
    "Fiamma":  ((1., .658, .193), .0, .20, (1., .79, .47)),
    "Veste":   ((.171, .013, .018), .0, .92, None),
}


def add(a, b):
    return a[0]+b[0], a[1]+b[1], a[2]+b[2]


def sub(a, b):
    return a[0]-b[0], a[1]-b[1], a[2]-b[2]


def mul(a, k):
    return a[0]*k, a[1]*k, a[2]*k


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]


def cross(a, b):
    return a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]


def length(a):
    return math.sqrt(dot(a, a))


def unit(a):
    d = length(a)
    if d < 1e-10:
        raise ValueError(f"Asse nullo {a}")
    return mul(a, 1/d)


def spot(p, q, t):
    return add(p, mul(sub(q, p), t))


def side_axis(tangent, preferred):
    # Trasporto parallelo. Un asse fisso si capovolgerebbe lungo le dita.
    seed = preferred
    if abs(dot(tangent, preferred)) > .96:
        seed = min((X, Y, Z), key=lambda v: abs(dot(v, tangent)))
    return unit(sub(seed, mul(tangent, dot(seed, tangent))))


def rounded(a, sharp):
    return math.copysign(abs(a)**sharp, a)


def _png(n, pixels):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))
    scan = b"".join(b"\0" + pixels[i:i+n*3] for i in range(0, len(pixels), n*3))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", n, n, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(scan, 4)) + chunk(b"IEND", b""))


def _octave(rng, n, period, levels, weight):
    grid = [rng.uniform(-1, 1) for _ in range(period*period)]
    samples = []
    for i in range(n):
        pos = period*i/n
        ix = int(pos)
        f = pos-ix
        samples.append((ix, (ix+1)%period, f*f*(3-2*f)))
    for y, (a, b, fy) in enumerate(samples):
        for x, (c, d, fx) in enumerate(samples):
            lo = grid[a*period+c]*(1-fx) + grid[a*period+d]*fx
            hi = grid[b*period+c]*(1-fx) + grid[b*period+d]*fx
            levels[y*n+x] += ((1-fy)*lo + fy*hi)*weight


def grain(n=256):
    """Una crosta stratificata periodica, incisa da venature e piccole cavità."""
    rng = random.Random(1791)
    stone = [0.]*(n*n)
    for freq, amount in ((3, .49), (6, .32), (12, .23), (24, .16), (48, .11), (96, .07)):
        _octave(rng, n, freq, stone, amount)
    relief, albedo, normal = [], bytearray(), bytearray()
    for i, g in enumerate(stone):
        y = (i//n)/n
        patina = abs(sin(5*tau*y + 7*g))
        fissure = max(0., 1-28*abs(g+.16))
        sand = rng.uniform(-.026, .026)
        h = g*.45 + .075*patina + sand - .088*fissure
        relief.append(h)
        v = max(75, min(248, int(186 + h*116 + 23*g - 36*fissure)))
        albedo.extend((v, min(255, v+1), min(255, v+3+int(9*g))))
    for i in range(n*n):
        x, y = i%n, i//n
        dx = relief[y*n+(x-1)%n]-relief[y*n+(x+1)%n]
        dy = relief[((y-1)%n)*n+x]-relief[((y+1)%n)*n+x]
        normal.extend(round(127.5*(1+v)) for v in unit((dx*2.35, dy*2.35, 1.)))
    return _png(n, albedo), _png(n, normal)


class Stone:
    def __init__(self, name):
        self.name = name
        self.parts = defaultdict(lambda: ([], [], [], []))

    def _surface(self, mat, rings, arc, tile, faceted=False):
        """Mantello con cucitura UV e due fondi piani dai bordi netti."""
        if mat not in PALETTE:
            raise ValueError(mat)
        pos, normal, uv, index = self.parts[mat]
        slices, cols = len(rings), len(rings[0])
        base = len(pos)
        cols1 = cols+1
        radius = max(sum(length(sub(p, r[(j+1)%cols])) for j, p in enumerate(r)) for r in rings)
        repeat = max(1, round(radius/tile))
        for ring, along in zip(rings, arc):
            pos.extend(ring + [ring[0]])
            uv.extend((j*repeat/cols, along/tile) for j in range(cols1))
            normal.extend([ORIGIN]*cols1)

        def tri(i, j, k):
            face = cross(sub(pos[j], pos[i]), sub(pos[k], pos[i]))
            if dot(face, face) < 1e-18:
                raise ValueError(f"Triangolo nullo {self.name} {mat} {i} {j} {k}")
            index.extend((i, j, k))
            for v in (i, j, k):
                normal[v] = add(normal[v], face)

        for s in range(slices-1):
            for j in range(cols):
                a = base + s*cols1+j
                b = a + cols1
                tri(a, a+1, b)
                tri(a+1, b+1, b)
        for s in range(slices):
            a = base+s*cols1
            normal[a] = normal[a+cols] = add(normal[a], normal[a+cols])
        for ring, end in ((rings[0], -1), (rings[-1], 1)):
            a = len(pos)
            pos.extend(ring)
            pos.append(tuple(sum(axis)/cols for axis in zip(*ring)))
            normal.extend([ORIGIN]*cols1)
            uv.extend((.5+.45*cos(j*tau/cols), .5+.45*sin(j*tau/cols)) for j in range(cols))
            uv.append((.5, .5))
            for j in range(cols):
                tri(a+cols, a+j, a+(j+end)%cols)
        for i in range(base, len(pos)):
            normal[i] = unit(normal[i])
        if faceted:
            # Ogni cresta di sale rifrange la luce su una faccia diversa.
            # Un solo duplicato per cresta, senza spigoli lungo la diagonale.
            first = len(index) - 6*cols*slices
            for j in range(cols):
                offset = first+j*6
                own = {}
                for s in range(slices-1):
                    k = offset+s*cols*6
                    for t in range(k, k+6):
                        source = index[t]
                        if source not in own:
                            ring = (source-base)//cols1
                            edge = sub(rings[ring][(j+1)%cols], rings[ring][j])
                            smooth = normal[source]
                            normal_in_plane = sub(smooth, mul(edge, dot(smooth, edge)/dot(edge, edge)))
                            own[source] = len(pos)
                            pos.append(pos[source])
                            uv.append(uv[source])
                            normal.append(unit(spot(smooth, normal_in_plane, .94)))
                        index[t] = own[source]

    def tube(self, mat, path, widths, n=10, *, axis=X, rough=.022, sharp=1., tile=4., twist=0., phase=0., faceted=False):
        """Sezione ellittica, squadrata o irregolare attorno a una polilinea."""
        if isinstance(widths, (int, float)):
            widths = [widths]*len(path)
        if len(widths) != len(path) or len(path) < 2:
            raise ValueError("Percorso incoerente")
        arc, rings = [0.], []
        edge = [unit(sub(b, a)) for a, b in zip(path, path[1:])]
        for i, (p, width) in enumerate(zip(path, widths)):
            if i:
                arc.append(arc[-1] + length(sub(p, path[i-1])))
            t = edge[0] if not i else edge[-1] if i == len(edge) else unit(add(edge[i-1], edge[i]))
            u = side_axis(t, axis)
            axis = u
            v = cross(t, u)
            a, b = width if isinstance(width, tuple) else (width, width)
            if min(a, b) <= 0.:
                raise ValueError((a, b))
            row = []
            offset = phase + twist*i/(len(path)-1)
            for j in range(n):
                theta = j*tau/n + offset
                q = 1+rough*(sin(3*theta+.41*i)+.63*cos(7*theta-1.13*i)+.39*sin(13*theta+.7*i))
                ru = a*rounded(cos(theta), sharp)*q
                rv = b*rounded(sin(theta), sharp)*q
                row.append(add(p, add(mul(u, ru), mul(v, rv))))
            rings.append(row)
        self._surface(mat, rings, arc, tile, faceted)

    def form(self, mat, rows, n=16, **kw):
        """Anelli orizzontali per labbra, guance e strati della montagna."""
        rings = []
        rough = kw.get("rough", .028)
        sharp = kw.get("sharp", 1.)
        phi = kw.get("phase", 0.)
        arc = []
        for i, (x, y, z, a, b) in enumerate(rows):
            if i and z <= rows[i-1][2]:
                raise ValueError((self.name, z))
            ring = []
            arc.append(z-rows[0][2])
            for j in range(n):
                th = tau*j/n + phi
                w = 1+rough*(sin(th*3+i*.3)+.64*cos(th*7-i*.8)+.53*cos(th*11-.92*i))
                ring.append((x+a*w*rounded(cos(th), sharp), y+b*w*rounded(sin(th), sharp), z))
            rings.append(ring)
        self._surface(mat, rings, arc, kw.get("tile", 4.))

    def bulb(self, mat, p, size, n=12, steps=7, **kw):
        a, b, c = size
        angles = [(-.485+i*.97/steps)*math.pi for i in range(steps+1)]
        rows = [(p[0], p[1], p[2]+c*sin(t), a*cos(t), b*cos(t)) for t in angles]
        self.form(mat, rows, n, **kw)

    def spur(self, mat, p, q, r, *, lean=ORIGIN, n=6):
        end = max(.022, r*.055)
        self.tube(mat, [p, add(spot(p, q, .31), lean), add(spot(p, q, .84), mul(lean, .61)), q],
                  [r*.82, r, r*.43, end], n, twist=.17, rough=.073, faceted=True)

    def export(self, textures):
        data = bytearray()
        views, accessors, primitives, materials, images = [], [], [], [], []

        def put(buf, target=0):
            while len(data)%4:
                data.append(0)
            d = {"buffer": 0, "byteOffset": len(data), "byteLength": len(buf)}
            if target:
                d["target"] = target
            views.append(d)
            data.extend(buf)
            return len(views)-1

        def attr(values, size, bounds=False):
            if size == 1:
                fmt, typ = ("I", 5125) if max(values) >= 65536 else ("H", 5123)
                buf = struct.pack(f"<{len(values)}{fmt}", *values)
            else:
                typ = 5126
                row = struct.Struct(f"<{size}f")
                buf = b"".join(row.pack(*v) for v in values)
            d = {"bufferView": put(buf, 34963 if size == 1 else 34962), "componentType": typ,
                 "count": len(values), "type": ["", "SCALAR", "VEC2", "VEC3"][size]}
            if bounds:
                for key, op in (("min", min), ("max", max)):
                    d[key] = [op(axis) for axis in zip(*values)]
            accessors.append(d)
            return len(accessors)-1

        for tag, png in zip(("Pietra", "Grana"), textures):
            images.append({"name": f"T_Gola_{self.name}_{tag}", "mimeType": "image/png", "bufferView": put(png)})
        for mat, (pos, normal, uv, index) in self.parts.items():
            used = dict.fromkeys(index)
            remap = {source: i for i, source in enumerate(used)}
            pos, normal, uv = ([values[i] for i in used] for values in (pos, normal, uv))
            index = [remap[i] for i in index]
            color, metallic, rough, emissive = PALETTE[mat]
            pbr = {"baseColorFactor": [*color, 1.], "metallicFactor": metallic, "roughnessFactor": rough}
            desc = {"name": f"MI_{self.name}_{mat}", "pbrMetallicRoughness": pbr}
            if emissive:
                desc["emissiveFactor"] = list(emissive)
            elif mat not in ("Ombra", "Veste"):
                pbr["baseColorTexture"] = {"index": 0}
                desc["normalTexture"] = {"index": 1, "scale": .81 if mat == "Bronzo" else 1.}
            materials.append(desc)
            # Cambio di assi X,Z,Y del convertitore GLTFCore di Unreal.
            # Invertiamo una sola volta l'ordine dei vertici per faccia.
            flipped = index.copy()
            flipped[1::3], flipped[2::3] = index[2::3], index[1::3]
            attributes = {"POSITION": attr([(x, z, y) for x, y, z in pos], 3, True),
                          "NORMAL": attr([(x, z, y) for x, y, z in normal], 3), "TEXCOORD_0": attr(uv, 2)}
            primitives.append({"material": len(materials)-1, "attributes": attributes, "indices": attr(flipped, 1)})
        while len(data)%4:
            data.append(0)
        doc = {"asset": {"version": "2.0", "generator": "La Gola / Varn"},
               "buffers": [{"byteLength": len(data)}], "bufferViews": views, "accessors": accessors,
               "images": images, "textures": [{"source": i} for i in range(len(images))], "materials": materials,
               "meshes": [{"name": "SM_"+self.name, "primitives": primitives}],
               "nodes": [{"name": self.name, "mesh": 0}], "scenes": [{"nodes": [0]}], "scene": 0}
        header = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode("utf-8")
        header += b" "*(-len(header)%4)
        return (struct.pack("<4sIII4s", b"glTF", 2, 28+len(header)+len(data), len(header), b"JSON")
                + header + struct.pack("<I4s", len(data), b"BIN\0") + data)
