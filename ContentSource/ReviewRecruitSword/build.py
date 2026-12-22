"""Revise the study master. Use Blender -t 1 for repeatable grip tangents."""
import hashlib
from math import cos, sin, pi, tau
from pathlib import Path
import sys
import tempfile

import numpy as np
import bmesh
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import surfaces

SOURCE = '30bb84e7ba8c8fd640952e9d39c19cbc33a4c5479478943721146588945e4e4e'
NAMES = ('sword_forged_steel', 'sword_honed_edge', 'sword_dark_bronze', 'sword_grip_leather')


def loft(obj, rings, material):
    """Replace the local surface while retaining the imported node origin."""
    n = len(rings[0])
    assert all(len(r) == n for r in rings)
    verts, tones = zip(*(item for ring in rings for item in ring))
    verts = [Vector(v)*.001 - obj.location for v in verts]
    faces = [tuple(reversed(range(n)))]
    for start in range(0, len(verts)-n, n):
        for i in range(n):
            a, b = start+i, start+(i+1) % n
            faces.append((a, b, b+n, a+n))
    faces.append(tuple(range(len(verts)-n, len(verts))))
    mesh = bpy.data.meshes.new(obj.name + ' study')
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=list(bm.faces), quad_method='FIXED')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert len(mesh.vertices) == len(verts)
    for face in mesh.polygons:
        face.use_smooth = True
    colors = mesh.color_attributes.new(name='Wear', type='FLOAT_COLOR', domain='POINT')
    for el, val in zip(colors.data, tones):
        el.color = (val, val, val, 1)
    obj.data = mesh


def guard(obj, bronze, limit):
    # Bilateral flared arc. Each row is x, centre height, half-height,
    # half-depth, tint. The shoulders flow into one solid at each end.
    rows = [
        (0, 108, 23, 18.6, .75), (5, 107, 21, 18.5, .82),
        (16, 105, 17, 18.2, .88), (24, 104, 13.9, 17.65, .68),
        (32, 104, 12.5, 17.1, .61), (38, 104, 12, 16.8, .68),
        (47, 103.8, 11, 15.5, .73), (58, 103.5, 9.6, 14, .78),
        (69, 104, 8.6, 12.8, .81), (81, 106, 8.2, 11.6, .74),
        (90, 109.2, 8.55, 11, .68), (98, 113.6, 9.6, 10.6, .65),
        (103, 116.9, 10.9, 10.7, .61), (105, 118.2, 11.3, 10.9, .53),
        (106, 119, 11.1, 10.65, .24), (107, 119.5, 11.9, 11.1, .71),
        (110, 121, 12.45, 11.4, .94), (113, 122.8, 12.4, 11.45, .92),
        (115, 124.3, 11.9, 11.25, .79), (117.5, 126.3, 10.7, 10.6, .84),
        (119.4, 128, 8, 9, .91), (limit, 129, 5, 6, .94),
    ]
    # Shallow relieved channel and raised, rubbed lips along both faces.
    half = [(0, 1, 1), (.64, 1, 1), (.79, .955, .95), (.935, .81, .93),
            (1, .65, .93), (1, .54, .82), (.955, .45, .35),
            (.948, .37, .42), (.965, 0, .74)]
    side = half + [(y, -z, c) for y, z, c in half[-2::-1]]
    contour = side + [(-y, z, c) for y, z, c in side[-2:0:-1]]
    samples = [(-x, *r) for x, *r in reversed(rows[1:])] + rows
    rings = []
    for x, h, height, depth, tone in samples:
        rings.append([((x, y*depth, h + z*height), min(1., c*tone*1.22))
                      for y, z, c in contour])
    loft(obj, rings, bronze)


def collar(obj, bronze, top):
    # Both closed cuffs seat into adjacent surfaces, hiding the previous gaps.
    rows = [(-7, 18.8, .3), (-6, 21, .85), (-4.8, 21.3, 1),
            (-4, 20.7, .8), (-3.5, 20.1, .24), (-2.5, 20, .34),
            (1.3, 21.5, .65), (2, 21.8, .48), (2.6, 22.8, .81),
            (3.4, 23, 1), (4.4, 22.9, .79), (5.8, 19, .45), (6.6, 16, .43)]
    rings = []
    for z, r, tint in rows:
        center = 87 + z if top else -63 - z
        rings.append([((r*cos(t), r*sin(t), center), tint) for t in (tau*i/48 for i in range(48))])
    loft(obj, rings, bronze)


def wrap(obj, leather):
    # One continuous skin. Track the sloping overlapping lip down a helix,
    # including the seam at angle 2π. Both ends taper into the cuffs.
    rings = []
    profile = [(0, -.94, .22), (.07, -.5, .44), (.17, .08, .68), (.39, .42, .84),
               (.64, .48, .98), (.82, .65, .96), (.908, .74, .91),
               (.954, .47, .61), (.985, -.52, .26)]
    phases, heights, tones = zip(*profile, (1, -.94, .22))
    for pos in range(217):
        ring = []
        u = pos / 24
        z0 = -58 + (82+58)*u/9
        margin = min(1, max(0, min((z0+57)/8, (80-z0)/8)))
        for i in range(48):
            t = tau*i/48
            wobble = .68*sin(2*t + u*.73) + .27*sin(t*5 + u*.92)
            z = z0 + margin*wobble
            phase = (u - i/48) % 1
            relief = np.interp(phase, phases, heights)
            tone = np.interp(phase, phases, tones)
            r = 17 + 1.45*cos((z-10)*.034) + margin*(relief + .14*sin(3*t+u))
            worn = .85 + .09*cos(u*1.72) + .055*sin(3*t+u*.61)
            ring.append((((r+.85)*cos(t), (r-.7)*sin(t), z), tone*worn))
        rings.append(ring)
    loft(obj, rings, leather)


def wheel(obj, bronze):
    # Flattened octagonal wheel around the retained steel centre.
    rows = [(0, 1, .73), (6, .995, .71), (9.5, .97, .87), (11.4, .92, .99),
            (12.7, .85, .92), (13, .80, .73), (12.8, .77, .39),
            (11.9, .738, .24), (11.8, .695, .24), (12.5, .65, .78),
            (13.6, .59, .93), (13.9, .53, .88), (13.4, .43, .49), (13, .31, .56)]
    rings = []
    for y, radius, tone in [(-y, r, c) for y, r, c in reversed(rows[1:])] + rows:
        ring = []
        for i in range(48):
            t = i*tau/48
            radius_i = radius * (.981 + .019*cos(8*t))
            ring.append(((26.5*radius_i*cos(t), y, -88+24*radius_i*sin(t)), tone))
        rings.append(ring)
    loft(obj, rings, bronze)


def project(obj):
    mesh = obj.data
    # Physical-scale tiling per dominant plane. Front/back use the same height axis.
    uv = mesh.uv_layers.active or mesh.uv_layers.new(name='Surface')
    planes = ((1, 2), (0, 2), (0, 1))
    for poly in mesh.polygons:
        a, b = planes[max(range(3), key=lambda k: abs(poly.normal[k]))]
        # Reserve a separate UV band for the guard's central workshop mark.
        v0 = .755 if obj.name == 'Centered crossguard' and (a, b) == (0, 2) else .37
        for j in poly.loop_indices:
            p = mesh.vertices[mesh.loops[j].vertex_index].co
            uv.data[j].uv = (.47 + p[a]*6.25, v0 + p[b]*6.25)


def main():
    source, dest, *extra = [Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]]
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE
    assert not dest.exists() and dest.suffix == '.glb'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    bpy.context.view_layer.update()
    objs = bpy.context.scene.objects
    assert len(objs) == 23
    limit = max((obj.matrix_world @ v.co).x for obj in objs for v in obj.data.vertices)*1000
    for obj in list(objs):
        if obj.name.startswith(('Raised binding', 'Swept quillon')):
            bpy.data.objects.remove(obj, do_unlink=True)
    materials = [bpy.data.materials[name] for name in NAMES]
    bronze, leather = materials[2:]
    guard(objs['Centered crossguard'], bronze, limit)
    wrap(objs['Grip core'], leather)
    collar(objs['Upper ferrule'], bronze, True)
    collar(objs['Lower ferrule'], bronze, False)
    wheel(objs['Wheel pommel'], bronze)
    for obj in objs:
        project(obj)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        for i, mat in enumerate(materials):
            surfaces.finish(mat, i, Path(tmp))
        if extra:
            assert not extra[0].exists()
            bpy.ops.wm.save_as_mainfile(filepath=str(extra[0]))
        bpy.ops.export_scene.gltf(filepath=str(dest), export_format='GLB', export_tangents=True,
                                  export_all_vertex_colors=True, export_animations=False,
                                  export_vertex_color='ACTIVE')
    print(hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
