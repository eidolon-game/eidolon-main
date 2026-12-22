"""Editable carving study derived from the installed First Descent source GLB."""
from hashlib import sha256
from math import cos, sin, pi, tau, copysign
from pathlib import Path
import sys
import tempfile

import bmesh
import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import MASTER, SOURCE, imported, islands, tree
import surfaces

DARK, OAK, RED, HONEY = ('Toy heartwood', 'Toy oak', 'Toy wood crimson', 'Toy wood honey')
PAINT = (.535, .033, .018)
GOLD = (.92, .55, .164)
MAPLE = (.84, .413, .113)
WALNUT = (.097, .031, .009)
COAL = (.024, .009, .004)


def tint(rgb, value):
    return tuple(min(1., c*value) for c in rgb)


def mix(a, b, u):
    return tuple(x*(1-u) + y*u for x, y in zip(a, b))


def signed(x, power=.8):
    return copysign(abs(x)**power, x)


def soften(rows):
    """Midpoints of a Catmull-Rom spline through the carved sections."""
    values = np.asarray(rows, float)
    for i in range(len(rows)-1):
        a, b = values[max(0, i-1)], values[i]
        c, d = values[i+1], values[min(i+2, len(rows)-1)]
        yield b
        yield (9*(b+c)-a-d)/16
    yield values[-1]


class Carving:
    def __init__(self):
        self.points, self.colors, self.faces, self.tags = [], [], [], []
        self.tread = {}

    def vertex(self, point, rgb):
        self.points.append(tuple(point))
        self.colors.append(rgb)
        return len(self.points)-1

    def face(self, indices, name, angle, center=None):
        self.faces.append(indices)
        self.tags.append((name, angle, center))

    def retain(self, island, name, rgb, angle=0):
        # Reuse the original triangles, giving bevels their parent material.
        by_point = {}
        for tri in island['tris']:
            indices = []
            for point in tri:
                if point not in by_point:
                    by_point[point] = self.vertex(np.array(point)*1000, rgb)
                indices.append(by_point[point])
            self.face(indices, name, angle)

    def loft(self, rings, name, angle=0):
        indices = [[self.vertex(p, rgb) for p, rgb in ring] for ring in rings]
        count = len(indices[0])
        center = np.mean([p for ring in rings for p, _ in ring], axis=0)
        for k, row in enumerate(indices):
            assert len(row) == count
            if k == 0:
                self.face(tuple(reversed(row)), name, angle, center)
            else:
                prev = indices[k-1]
                for i in range(count):
                    j = (i+1) % count
                    self.face((prev[i], prev[j], row[j], row[i]), name, angle, center)
        self.face(tuple(indices[-1]), name, angle, center)

    def finish(self, materials):
        mesh = bpy.data.meshes.new('Carved Veyr horse')
        mesh.from_pydata(np.array(self.points)*.001, [], self.faces)
        for mat in materials:
            mesh.materials.append(mat)
        names = [m.name for m in materials]
        mesh.update()
        uv = mesh.uv_layers.new(name='Grain')
        for poly, (material, angle, center) in zip(mesh.polygons, self.tags):
            poly.material_index = names.index(material)
            poly.use_smooth = material != OAK and len(poly.vertices) <= 4
            c, s = cos(angle), sin(angle)
            # Project in the local grain frame. The second coordinate measures
            # distance across the fibres. Reverse sides get the same scale.
            axes = np.array([(c, 0, s), (0, 1, 0), (-s, 0, c)])
            dominant = np.argmax(abs(axes @ np.array(poly.normal)))
            a, b = ((1, 2), (0, 2), (0, 1))[dominant]
            roller = all(k in self.tread for k in poly.vertices)
            if roller:
                wrap = max(self.tread[k][0] for k in poly.vertices) == 23
            for j in poly.loop_indices:
                index = mesh.loops[j].vertex_index
                pt = self.points[index]
                if roller:
                    segment, axial, phase = self.tread[index]
                    if wrap and segment == 0:
                        segment = 24
                    uv.data[j].uv = (segment/24 + phase, .876 + .005*axial)
                elif material == RED:
                    # Keep brushwork below the running-surface strip and its gutter.
                    local = axes @ (pt - center)
                    v = .38 + local[b]/340
                    assert .04 < v < .72
                    uv.data[j].uv = (local[a]/196 + center[0]*.003, v)
                elif center is not None:
                    # Cut across the same bundle on every facet of a carved
                    # part. Include depth so grain traverses the end faces.
                    u, depth, v = axes @ pt
                    uv.data[j].uv = ((u+.21*depth)/305+.2, (v+.16*depth)/305+.3)
                else:
                    uv.data[j].uv = (np.dot(axes[a], pt)/305+.2, np.dot(axes[b], pt)/305+.3)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bmesh.ops.triangulate(bm, faces=list(bm.faces), quad_method='FIXED')
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        assert len(mesh.vertices) == len(self.points)
        color = mesh.color_attributes.new(name='Paint', type='FLOAT_COLOR', domain='CORNER')
        for poly in mesh.polygons:
            roller = all(k in self.tread for k in poly.vertices)
            for j in poly.loop_indices:
                value = (1., 1., 1.) if roller else self.colors[mesh.loops[j].vertex_index]
                color.data[j].color = (*value, 1)
        return mesh


def body(model, tip):
    # One continuous surface from rump to poll and muzzle. Each section is
    # specified by the dorsal and ventral points in profile, then half breadth.
    rows = [(-211, 325, -211, 306, 15), (-204, 351, -204, 280, 43),
            (-182, 375, -182, 257, 64), (-148, 384, -150, 249, 75),
            (-109, 378, -108, 254, 73), (-63, 370, -62, 251, 71),
            (-26, 366, -15, 247, 72), (15, 368, 34, 248, 73),
            (45, 381, 95, 252, 74), (66, 404, 150, 251, 75),
            (82, 428, 192, 267, 70), (98, 464, 212, 307, 64),
            (116, 506, 214, 355, 55), (136, 541, 211, 401, 50),
            (160, 563, 216, 438, 51), (187, 576, 223, 460, 59),
            (215, 575, 238, 466, 65), (242, 562, 253, 465, 60),
            (260, 543, 269, 456, 49), (283, 527, 284, 445, 44),
            (307, 516, 301, 441, 49), (324, 508, 319, 448, 44),
            (tip, 490, tip, 469, 22)]
    rings = []
    for j, (x1, z1, x2, z2, width) in enumerate(soften(rows)):
        ring = []
        for i in range(20):
            t = i*tau/20
            a = (1+signed(cos(t)))*.5
            pt = (x2+(x1-x2)*a, width*signed(sin(t)), z2+(z1-z2)*a)
            shade = .8 + .22*a + .024*sin(j*1.7+t*3)
            color = mix(MAPLE, (.92, .61, .29), max(0, min(1, (j-37)*.32)))
            ring.append((pt, tint(color, shade)))
        rings.append(ring)
    # A single oblique cut through the blank, independent of the outline.
    # Ears, legs, tail, deck and pins are separate pieces with their own axes.
    model.loft(rings, HONEY, .34)


def legs(model, x):
    side = 1 if x > 0 else -1
    rows = [(101, 20, 29, 45, WALNUT), (111, 20, 34, 52, WALNUT),
            (132, 19, 34, 51, (.22, .081, .025)), (136, 18, 32, 49, (.42, .15, .03)),
            (139, 17, 30, 48, GOLD), (160, 13, 27, 45, MAPLE),
            (196, 2, 27, 42, MAPLE), (207, 0, 31, 45, MAPLE),
            (221, -2, 31, 46, MAPLE), (247, -9, 36, 50, MAPLE),
            (275, -14, 43, 55, MAPLE), (310, -16, 37, 47, MAPLE)]
    rings = []
    for z, offset, rx, ry, color in rows:
        ring = []
        for i in range(16):
            t = tau*i/16
            pt = (x+side*offset + rx*signed(cos(t), .61), ry*signed(sin(t), .61), z)
            ring.append((pt, tint(color, .95+.045*cos(3*t))))
        rings.append(ring)
    model.loft(rings, HONEY, pi/2+side*.18)


def mane(model):
    # Lobes follow the neck and recede into the crest. No floating strands.
    rows = [(374, 58, 76, 19), (382, 51, 94, 37), (395, 48, 105, 43),
            (407, 55, 109, 41), (423, 41, 115, 46), (437, 48, 119, 48),
            (450, 67, 126, 43), (466, 59, 130, 46), (482, 66, 136, 46),
            (496, 84, 142, 42), (510, 78, 150, 45), (526, 88, 158, 46),
            (535, 103, 167, 43), (548, 103, 176, 45), (562, 114, 184, 43),
            (575, 139, 185, 37), (579, 157, 182, 25)]
    rings = []
    for j, (z, a, b, wide) in enumerate(soften(rows)):
        ring = []
        for i in range(12):
            t = i*tau/12
            pt = ((a+b)/2+(b-a)*.5*signed(cos(t)), wide*signed(sin(t)), z)
            # Local touches on two high points where a hand grips the mane.
            contact = {8: .14, 9: .07, 23: .09, 24: .19}.get(j, 0)
            color = mix(PAINT, MAPLE, max(0, -cos(t))**8 * contact)
            ring.append((pt, tint(color, .92+.08*cos(j*.78))))
        rings.append(ring)
    model.loft(rings, RED, 1.24)


def tail(model, left):
    rows = [(343, -174, 21, 26), (340, -208, 19, 28),
            (321, -232, 21, 34), (296, -244, 21, 31),
            (257, -245, 25, 30), (221, -250, 31, 37),
            (185, -261, -left-261, 40), (157, -271, 20, 34), (147, -280, 8, 15)]
    rings = []
    for k, (z, x, rx, ry) in enumerate(rows):
        ring = []
        for i in range(16):
            t = tau*i/16
            f = .95+.05*cos(t*8)
            angle = (1.48, 1.13, .62, .22, .05, .05, 0, .26, .42)[k]
            delta = rx*cos(t)*f
            pt = (x+delta*cos(angle), ry*sin(t)*f, z-delta*sin(angle))
            ring.append((pt, tint(WALNUT, f**8*1.44)))
        rings.append(ring)
    model.loft(rings, DARK, 1.28)


def saddle(model, x):
    # The ochre line is trim. Handling is limited to two points along the raised lip.
    rings = []
    for k in range(13):
        r = (k-6)/6
        high = 384 + 23*r*r
        low = 277 + 22*r*r
        wide = 84 - 7*r*r
        top = [(0, high, PAINT), (.42, high-3, PAINT), (.72, high-11, PAINT),
               (.92, high-26, PAINT), (.99, high-41, PAINT),
               (1, low+30, PAINT), (1, low+23, PAINT), (1, low+21, GOLD),
               (1, low+17, GOLD), (1, low+15, PAINT), (1, low+8, PAINT),
               (.97, low+4, PAINT), (.91, low, (.57, .049, .021)),
               (.85, low+2, PAINT), (.69, low+20, PAINT)]
        shape = top + [(0, 321, PAINT)] + [(-y, z, col) for y, z, col in reversed(top[1:])]
        ring = []
        for y, z, col in shape:
            if k in (1, 11):
                col = mix(col, GOLD, .28)
            if k in (0, 12):
                if (k == 0 and y == -.42) or (k == 12 and y == .72):
                    col = mix(col, MAPLE, .29)
                z = 338 + (z-338)*.91
            ring.append(((x+r*71, y*wide, z), col))
        rings.append(ring)
    model.loft(rings, RED)


def wheel(model, wheel):
    origin = wheel['center']*1000
    x, y, z = origin
    r = (wheel['high'][2]-wheel['low'][2])*500
    # The tyre keeps the source extrema and the original lateral seat.
    rows = [(-20, .82, PAINT), (-19, .94, PAINT),
            (-15, .989, PAINT), (-11, 1, PAINT),
            (11, 1, PAINT), (16, .985, PAINT),
            (20, .91, PAINT), (20, .887, GOLD),
            (20, .85, GOLD), (20, .83, PAINT),
            (17, .75, (.25, .01, .004)), (17, .61, PAINT),
            (18, .56, PAINT), (20, .53, (.56, .054, .024))]
    rings = []
    phase = (.21 if x > 0 else .63) + (.07 if y < 0 else .31)
    for axial, fraction, color in rows:
        ring = []
        for i in range(24):
            t = tau*i/24
            pos = (x+r*fraction*cos(t), y+copysign(1, y)*axial, z+r*fraction*sin(t))
            if fraction == 1:
                model.tread[len(model.points)+len(rings)*24+i] = (i, axial, phase)
            ring.append((pos, color))
        rings.append(ring)
    model.loft(rings, RED)


def ear(model, y, high):
    rows = [(551, 187, 24, 14), (571, 183, 24, 16), (589, 178, 20, 14),
            (605, 171, 14, 11), (618, 163, 8, 7), (high, 160, 3, 3)]
    rings = []
    for k, (z, x, rx, ry) in enumerate(rows):
        ring = []
        for i in range(12):
            t = tau*i/12
            inside = k in (2, 3, 4) and cos(t) > .3
            pt = (x+rx*cos(t)*(.62 if inside else 1),
                  y*(.82+.113*k)+ry*sin(t), z)
            ring.append((pt, (.53, .145, .061) if inside else MAPLE))
        rings.append(ring)
    model.loft(rings, HONEY, 1.93)


def inset(model, surface, side, x, z, rx, rz, angle, kind):
    """Project a domed inlay onto the actual flank rather than a flat billboard."""
    rings = []
    rows = {
        'eye': [(1, -3, WALNUT), (.97, .9, WALNUT), (.81, 2, (.33, .126, .027)),
                (.75, 2.6, COAL), (.49, 4.6, COAL), (.18, 5.3, COAL)],
        'nose': [(1, -2, WALNUT), (.9, .65, (.19, .064, .019)), (.59, .73, WALNUT)],
    }
    for fraction, depth, color in rows[kind]:
        ring = []
        for i in range(16):
            t = tau*i/16
            u, v = rx*fraction*cos(t), rz*fraction*sin(t)
            px, pz = x+u*cos(angle)-v*sin(angle), z+u*sin(angle)+v*cos(angle)
            p, _, _, _ = surface.ray_cast((px, side*160, pz), (0, -side, 0))
            assert p is not None
            ring.append(((px, p.y+side*depth, pz), color))
        rings.append(ring)
    model.loft(rings, DARK, angle)


def carve(obj):
    parts = islands(obj.data)
    assert len(parts) == 21
    wheels = [p for p in parts if p['low'][2] < .01]
    hubs = [p for p in parts if abs(p['center'][1]) > .14]
    feet = [p for p in parts if .18 < p['center'][2] < .21]
    deck, = [p for p in parts if p['material'] == OAK]
    blanket, = [p for p in parts if p['material'] == RED and .34 < p['center'][2] < .35]
    assert len(wheels) == len(hubs) == 4 and len(feet) == 2
    low = np.min([p['low'] for p in parts], axis=0)*1000
    high = np.max([p['high'] for p in parts], axis=0)*1000
    model = Carving()
    body(model, high[0])
    surface = tree([[model.points[f[0]], model.points[f[i]], model.points[f[i+1]]]
                    for f in model.faces for i in range(1, len(f)-1)])
    for side in (-1, 1):
        ear(model, 32*side, high[2])
        inset(model, surface, side, 225, 527, 14, 14.6, .04, 'eye')
        inset(model, surface, side, 312, 487, 6, 8.4, -.6, 'nose')
    model.retain(deck, OAK, (.31, .111, .033))
    for p in hubs:
        model.retain(p, HONEY, GOLD, pi/4)
    for p in wheels:
        wheel(model, p)
    for p in feet:
        legs(model, p['center'][0]*1000)
    mane(model)
    saddle(model, blanket['center'][0]*1000)
    tail(model, low[0])
    obj.data = model.finish(list(obj.data.materials))


def main():
    dest = Path(sys.argv[sys.argv.index('--')+1]).resolve()
    assert sha256(SOURCE.read_bytes()).hexdigest() == MASTER
    assert not dest.exists() and dest.suffix == '.glb'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = imported(SOURCE)
    assert obj.name == 'SM_Descent_Toy'
    carve(obj)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        wood, enamel = (surfaces.textures(Path(tmp), flag) for flag in (False, True))
        for mat in obj.data.materials:
            surfaces.finish(mat, enamel if mat.name == RED else wood)
        bpy.ops.export_scene.gltf(filepath=str(dest), export_format='GLB', export_tangents=True,
                                  export_animations=False, export_vertex_color='ACTIVE')
    print(sha256(dest.read_bytes()).hexdigest(), dest.stat().st_size)


if __name__ == '__main__':
    main()
