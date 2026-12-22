"""Derive a single decorative grate from the installed First Descent GLB."""
from hashlib import sha256
from math import cos, sin, pi, tau
from pathlib import Path
import sys
import tempfile

import bmesh
import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import imported, SOURCE, MASTER_SHA
from verify import parts, IRON, BRONZE
import surfaces


def tint(v):
    return (v, v, v) if isinstance(v, (int, float)) else v


class Assembly:
    """Profile sweeps in millimetres. Material changes stay on the same two slots."""
    def __init__(self):
        self.xyz, self.colors, self.faces, self.tags = [], [], [], []

    def point(self, xyz, colour):
        self.xyz.append(xyz)
        self.colors.append(tint(colour))
        return len(self.xyz)-1

    def face(self, indices, metal):
        self.faces.append(indices)
        self.tags.append(metal)

    def bar(self, original):
        # Keep every triangle. Give the bevels the same metal as the shaft.
        weld = {}
        for tri in original['tris']:
            indices = []
            for p in tri:
                if p not in weld:
                    x, y, z = np.array(p)*1000
                    edge = abs(x-1000*original['center'][0]) > 21
                    value = (.97 if edge else .67) + .026*sin(x*.31+z*.025)
                    value *= .75 if z < 50 else .98
                    weld[p] = self.point((x, y, z), value)
                indices.append(weld[p])
            self.face(indices, IRON)

    def sweep(self, rows, metal):
        indices = [[self.point(p, col) for p, col in row] for row in rows]
        self.face(tuple(reversed(indices[0])), metal)
        for prev, row in zip(indices, indices[1:]):
            assert len(prev) == len(row)
            for i in range(len(row)):
                j = (i+1) % len(row)
                self.face((prev[i], prev[j], row[j], row[i]), metal)
        self.face(tuple(indices[-1]), metal)

    def finish(self, materials):
        m = bpy.data.meshes.new('First Descent / grate')
        m.from_pydata(np.array(self.xyz)*.001, [], self.faces)
        for mat in materials:
            m.materials.append(mat)
        slots = [mat.name for mat in materials]
        for poly, tag in zip(m.polygons, self.tags):
            poly.material_index = slots.index(tag)
            poly.use_smooth = True
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bmesh.ops.triangulate(bm, faces=list(bm.faces), quad_method='FIXED')
        bm.to_mesh(m)
        bm.free()
        m.update()
        assert len(m.vertices) == len(self.xyz)
        m.set_sharp_from_angle(angle=.72)
        colour = m.color_attributes.new(name='Finish', type='FLOAT_COLOR', domain='POINT')
        for dst, src in zip(colour.data, self.colors):
            dst.color = (*src, 1)
        # A planar chart on the dominant face of each solid. Project after
        # triangulation so the bevels and the narrow end caps have valid UV area.
        uv = m.uv_layers.new(name='Forging')
        for f in m.polygons:
            x, y = ((1, 2), (0, 2), (0, 1))[np.argmax(abs(np.asarray(f.normal)))]
            span = .285 if slots[f.material_index] == BRONZE else .472
            for j in f.loop_indices:
                pos = m.vertices[m.loops[j].vertex_index].co
                # A slight skew keeps the rust inclusions out of vertical rows.
                uv.data[j].uv = ((pos[x]+.12*pos[y])/span+.13, pos[y]/span+.37)
        m.update()
        return m


def rail(a, source):
    z = source['center'][2]*1000
    half = source['size'][0]*500
    # Two rolled lips catch the grazing light. Keep the face recessed.
    half_profile = [(-36.5, 39, .38), (-44, 48.5, .59), (-75, 48.5, .82),
                    (-86, 44, 1.), (-89, 38, .93), (-89, 34, .7),
                    (-82, 30, .23), (-84, 25, .46)]
    profile = half_profile + [(y, -h, v) for y, h, v in reversed(half_profile)]
    rows = []
    for x, k in [(-half, .80), (12-half, 1.), (-411, 1.), (-353, 1.13),
                 (-296, 1.), (296, 1.), (353, 1.13), (411, 1.),
                 (half-12, 1.), (half, .80)]:
        if abs(z-1300) > 1 and 150 < abs(x) < 650:
            continue
        rows.append([((x, y, z+h*k), v) for y, h, v in profile])
    a.sweep(rows, IRON)


def ferrule(a, x, z, direction):
    # Forged shoulders taper from the cross rail to the original square stock.
    octagon = [(1,-.59), (1,.59), (.59,1), (-.59,1), (-1,.59), (-1,-.59),
               (-.59,-1), (.59,-1)]
    rows = []
    for h, w, val in [(27, 45, .39), (53, 45, .88), (82, 31, .38)]:
        rows.append([((x+w*u, (w+7)*v if v < 0 else (w-8)*v, z+direction*h), val) for u, v in octagon])
    a.sweep(rows, IRON)


def boss(a, x, z, profile, metal, count, phase=0.):
    rows = []
    for r, depth, colour in profile:
        row = []
        for j in range(count):
            angle = j*tau/count+phase
            row.append(((x+r*cos(angle), -depth, z+r*sin(angle)), colour))
        rows.append(row)
    a.sweep(rows, metal)


def seat(a, x, z, crown=False):
    # The shoe at the crest reaches the middle bar. The other two seat in the rail.
    boss(a, x, z, [(45, 32 if crown else 78, .24), (57, 88, .44), (57, 106, .74),
                    (52, 119, 1.), (46, 124, .72), (42, 122, .37), (34, 122, .22)],
         IRON, 8, pi/8)
    boss(a, x, z, [(32, 116, (.27, .48, .53)), (34, 124, .52),
                    (31, 128, 1.), (26, 129, .88), (23, 127, (.18, .39, .41)),
                    (19, 127, .40), (18, 134, .91), (12, 140, .85)], BRONZE, 12, pi/12)


def brace(a, side, x0, foot, crest):
    # Sweep a moulded strip through the original three attachment points.
    # Width follows the local perpendicular to the arch, including the shoulders.
    section = [(-1, 98, .38), (-.89, 92, .42), (.89, 92, .42), (1, 98, .38),
               (1, 106, .55), (.87, 113, 1.), (.67, 113, .83),
               (.53, 107, (.077, .29, .37)), (.34, 108, (.16, .38, .49)),
               (0, 119, .94), (-.34, 108, (.16, .38, .49)),
               (-.53, 107, (.077, .29, .37)), (-.67, 113, .83),
               (-.87, 113, 1.), (-1, 106, .55)]
    rows = []
    for t in np.linspace(.052, .938, 14):
        dx = side*(-x0 + 59*pi*cos(pi*t))
        dz = crest-foot
        length = np.hypot(dx, dz)
        x = side*(x0*(1-t)+59*sin(pi*t))
        z = foot + t*dz
        w = 25 + 18*(2*t-1)**4
        rows.append([((x+u*w*dz/length, -depth, z-u*w*dx/length), colour)
                     for u, depth, colour in section])
    a.sweep(rows, BRONZE)


def refine(obj):
    groups = parts(obj.data)
    bars = [g for g in groups if g['size'][2] > 2]
    rails = [g for g in groups if g['size'][0] > 1.]
    fixings = [g for g in groups if g['size'][0] < .05]
    arms = [g for g in groups if .4 < g['size'][2] < .6]
    assert (len(groups), len(bars), len(rails), len(fixings), len(arms)) == (41, 9, 3, 27, 2)
    low, mid, high = sorted(g['center'][2]*1000 for g in rails)
    crest = 2000*np.mean([g['center'][2] for g in arms])-mid
    a = Assembly()
    for g in bars:
        a.bar(g)
        x = g['center'][0]*1000
        ferrule(a, x, low, 1)
        ferrule(a, x, high, -1)
    for g in rails:
        rail(a, g)
    for g in fixings:
        x, y, z = g['center']*1000
        if abs(z-mid) < 1 and 340 < abs(x) < 350:
            seat(a, x, z)
            brace(a, 1 if x > 0 else -1, abs(x), z, crest)
        else:
            # Low domed heads over a dark foot, at the exact master centres.
            wear = .49 + .13*sin(.019*x+.027*z)
            boss(a, x, z, [(22, -y-12, (.11, .35, .48)), (21, -y, wear),
                            (12, -y+7, wear*.74)], BRONZE, 8, pi/8)
    seat(a, 0, crest, True)
    obj.data = a.finish(list(obj.data.materials))


def main(dest):
    assert sha256(SOURCE.read_bytes()).hexdigest() == MASTER_SHA
    assert not dest.exists() and dest.suffix == '.glb'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = imported(SOURCE)
    assert obj.name == 'SM_Descent_Grate'
    refine(obj)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        for material in obj.data.materials:
            surfaces.assign(material, Path(tmp), material.name == BRONZE)
        bpy.ops.export_scene.gltf(filepath=str(dest), export_format='GLB', export_tangents=True,
                                  export_animations=False, export_vertex_color='ACTIVE')
    print(dest.stat().st_size, sha256(dest.read_bytes()).hexdigest())


if __name__ == '__main__':
    main(Path(sys.argv[sys.argv.index('--')+1]).resolve())
