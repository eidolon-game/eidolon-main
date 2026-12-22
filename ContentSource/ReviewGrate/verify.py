"""Audit source and candidate after fresh glTF imports into Blender."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import SOURCE, SHELL, MASTER_SHA, ROOM_SHA, STILLS, FRAMES, HIDE, imported

IRON, BRONZE = 'Grate iron', 'Grate bronze'


def parts(mesh):
    """Index connected surfaces by position, ignoring the splits at UV seams."""
    faces, links = [], defaultdict(set)
    vertices = [tuple(v.co) for v in mesh.vertices]
    for f in mesh.polygons:
        tri = [vertices[k] for k in f.vertices]
        for v in tri:
            links[v].update(tri)
        faces.append(tri)
    ids, groups = {}, []
    for v in links:
        if v in ids:
            continue
        stack = [v]
        while stack:
            p = stack.pop()
            if p not in ids:
                ids[p] = len(groups)
                stack.extend(links[p])
        groups.append(dict(tris=[], area=defaultdict(float)))
    for tri, f in zip(faces, mesh.polygons):
        g = groups[ids[tri[0]]]
        g['tris'].append(tri)
        g['area'][mesh.materials[f.material_index].name] += f.area
    for g in groups:
        g['metal'] = max(g['area'], key=g['area'].get)
        pts = np.unique(np.array(g['tris']).reshape(-1, 3), axis=0)
        g['low'], g['high'] = pts.min(axis=0), pts.max(axis=0)
        g['center'] = (g['low']+g['high'])/2
        g['size'] = g['high']-g['low']
    return sorted(groups, key=lambda g: (g['metal'], *g['center']))


def tree(tris):
    vertices = np.asarray(tris).reshape(-1, 3)
    return BVHTree.FromPolygons(vertices.tolist(), np.arange(len(vertices)).reshape(-1, 3).tolist(),
                                all_triangles=True)


def budget(path, mesh):
    binary = path.read_bytes()
    size, = struct.unpack_from('<I', binary, 12)
    doc = json.loads(binary[20:20+size])
    assert doc['nodes'] == [{'name': 'SM_Descent_Grate', 'mesh': 0}]
    assert len(doc['meshes']) == len(doc['buffers']) == 1
    assert 'uri' not in doc['buffers'][0]
    assert not any(k in doc for k in ('animations', 'skins', 'cameras'))
    assert all('bufferView' in i and 'uri' not in i for i in doc['images'])
    assert [m.name for m in mesh.materials] == [BRONZE, IRON]
    images = {n.image.name: list(n.image.size) for m in mesh.materials
              for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'}
    assert len(images) == len(doc['images']) == 6
    assert all(len(f.vertices) == 3 for f in mesh.polygons)
    degenerate = sum(f.area <= 0 for f in mesh.polygons)
    if path != SOURCE:
        assert not degenerate
    uv = np.array([v.uv[:] for v in mesh.uv_layers.active.data]).reshape(-1, 3, 2)
    assert np.isfinite(uv).all()
    flat = int((abs(np.linalg.det(uv[:, 1:]-uv[:, :1])) < 1.e-12).sum())
    primitives = doc['meshes'][0]['primitives']
    assert [p['material'] for p in primitives] == [0, 1]
    count, bad = 0, {}
    for p in primitives:
        flags = p['attributes']
        assert {'POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT'} <= flags.keys()
        assert ('COLOR_0' in flags) == (path != SOURCE)
        a = doc['accessors'][flags['TANGENT']]
        assert a['componentType'] == 5126 and a['type'] == 'VEC4'
        v = doc['bufferViews'][a['bufferView']]
        offset = size+28+v.get('byteOffset', 0)+a.get('byteOffset', 0)
        tangents = np.ndarray((a['count'], 4), '<f4', binary, offset,
                              strides=(v.get('byteStride', 16), 4))
        count += a['count']
        assert a['count'] == doc['accessors'][flags['POSITION']]['count']
        assert np.isfinite(tangents).all()
        lengths = np.linalg.norm(tangents[:, :3], axis=1)
        bad[mesh.materials[p['material']].name] = int((lengths == 0).sum())
        if path != SOURCE:
            assert np.max(abs(lengths-1)) < 1.e-4 and np.all(abs(tangents[:, 3]) == 1)
            assert not flat
    return dict(bytes=len(binary), sha256=sha256(binary).hexdigest(),
                triangles=len(mesh.polygons), vertices_gltf=count, slots=len(primitives),
                attributes=sorted(flags), zero_tangents=bad, collapsed_uv_faces=flat, zero_area_faces=degenerate,
                embedded=images, texels=sum(w*h for w, h in images.values()))


def contacts(groups, room):
    solids = [tree(g['tris']) for g in groups]
    graph = defaultdict(list)
    overlaps = 0
    for i, a in enumerate(solids):
        tris = groups[i]['tris']
        overlaps += sum(u < v and set(tris[u]).isdisjoint(tris[v]) for u, v in a.overlap(a))
        for j in range(i):
            if a.overlap(solids[j]):
                graph[i].append(j)
                graph[j].append(i)
    seen, todo = set(), [0]
    while todo:
        k = todo.pop()
        if k not in seen:
            seen.add(k)
            todo.extend(graph[k])
    assert len(seen) == len(groups)
    bars = [i for i, g in enumerate(groups) if g['size'][2] > 2]
    assert len(bars) == 9
    # Intersections with the shell must be restricted to the original feet.
    depths = []
    for i, a in enumerate(solids):
        hits = a.overlap(room)
        if i not in bars:
            assert not hits
            continue
        assert hits
        g = groups[i]
        # The middle bar spans a paving joint. Sample on the flat tile at
        # the foot, 18 mm off the bar axis and 20 mm in front of the gate.
        px = g['center'][0] + .018
        top, normal, *_ = room.ray_cast((px, -.02, .04), (0, 0, -1))
        assert top and normal.z > .99
        depths.append(round(1000*(top.z-g['low'][2]), 3))
        assert all(min(v[2] for v in g['tris'][face]) < .0031 for face, _ in hits)
    assert min(depths) >= 0 and max(depths) <= 1.501
    faces = sorted(sorted(t) for i in bars for t in groups[i]['tris'])
    return dict(bar_triangles=len(faces), bar_xyz_sha256=sha256(np.array(faces, '<f4').tobytes()).hexdigest(),
                bar_x_mm=[round(groups[i]['center'][0]*1000, 2) for i in bars],
                foot_inset_mm=depths, pieces=len(groups), nonadjacent_triangle_pairs=overlaps, connected=len(seen),
                other_pieces_intersecting_room=0)


def opening(room):
    # Match Studio/Tools/environment/review_first_descent.py. No actor or collision.
    blocked = 0
    for i in range(-15, 16):
        for j in range(49):
            hit = room.ray_cast((i*.0496, -.7, .015+j*.0494), (0, 1, 0), 1.4)
            blocked += int(hit[0] is not None)
    assert not blocked
    return dict(sample_rays=31*49, blocked=blocked)


def lab(srgb):
    """8-bit sRGB under D65 to CIE L*a*b*. Use the image after display transform."""
    v = srgb.astype(float)/255
    rgb = np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)
    xyz = np.array([[.4124564, .3575761, .1804375],
                    [.2126729, .7151522, .0721750],
                    [.0193339, .1191920, .9503041]]) @ rgb
    v = xyz / [.95047, 1., 1.08883]
    d = 6/29
    x, y, z = np.where(v > d**3, np.cbrt(v), v/(3*d*d)+4/29)
    return np.array([116*y-16, 500*(x-y), 200*(y-z)])


def sample_frame(groups, room, path, pose, width):
    """Compare rendered colour on the two stays and surrounding visible shafts."""
    frame = bpy.data.images.load(str(path.resolve()), check_existing=False)
    height = width*9//16
    assert list(frame.size) == [width, height] and frame.colorspace_settings.name == 'sRGB'
    rgba = np.empty(len(frame.pixels), dtype=np.float32)
    frame.pixels.foreach_get(rgba)
    rgb = rgba.reshape(height, width, 4)[:, :, :3]
    # Blender decodes the PNG to linear RGB. Express medians in 8-bit sRGB.
    def code(values):
        return np.where(values <= .0031308, 12.92*values,
                        1.055*values**(1/2.4)-.055)*255

    triangles, labels = [], []
    for g in groups:
        h = g['size'][2]
        label = 'brace' if .4 < h < .6 else ('bars' if h > 2 else None)
        labels.extend([label]*len(g['tris']))
        triangles.extend(g['tris'])
    model = tree(triangles)
    origin, target, lens = pose
    eye = Vector(origin)
    q = (Vector(target)-eye).to_track_quat('-Z', 'Y')
    focal = width*lens/36
    half = np.array([width/2, height/2])
    # Crop the central height band using the same 3D volume in both takes.
    corners = np.array([q.inverted() @ (Vector((x, y, z))-eye)
                        for x in (-.55, .55) for y in (-.14, .039) for z in (1.35, 1.79)])
    xy = half + corners[:, :2]*focal / -corners[:, 2:]
    x0, y0 = np.maximum(np.floor(xy.min(axis=0)), 0).astype(int)
    x1, y1 = np.minimum(np.ceil(xy.max(axis=0)), half*2).astype(int)
    samples = defaultdict(list)
    for y in range(y0, y1):
        for x in range(x0, x1):
            ray = q @ Vector((x+.5-half[0], y+.5-half[1], -focal))
            pos, _, face, distance = model.ray_cast(eye, ray)
            if face is None or labels[face] is None:
                continue
            if abs(pos.x) > .55 or not 1.35 <= pos.z <= 1.79:
                continue
            if room.ray_cast(eye, ray, distance)[0] is None:
                samples[labels[face]].append(rgb[y, x])
    assert set(samples) == {'bars', 'brace'}
    med = {k: np.median(code(np.array(v)), axis=0) for k, v in samples.items()}
    return dict(pixels={k: len(v) for k, v in samples.items()},
                median_srgb={k: v.astype(float).round(1).tolist() for k, v in med.items()},
                delta_e_76=round(float(np.linalg.norm(lab(med['brace'])-lab(med['bars']))), 1))


def inspect(path, proof, label):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    gate = imported(path)
    cost = budget(path, gate.data)
    groups = parts(gate.data)
    low = np.min([g['low'] for g in groups], axis=0)
    high = np.max([g['high'] for g in groups], axis=0)
    room_obj = imported(SHELL)
    room = BVHTree.FromObject(room_obj, bpy.context.evaluated_depsgraph_get())
    readings = {k: sample_frame(groups, room, proof/f'{k}_{label}.png', *STILLS[k])
                for k in ('game', 'near')}
    return dict(budget=cost, contrast=readings, bounds_mm=np.round(np.array([low, high])*1000, 3).tolist(),
                assembly=contacts(groups, room), without_grate=opening(room))


def compare(candidate, proof):
    manifest = json.loads((SOURCE.parent/'manifest.json').read_bytes())['meshes']
    assert sha256(SOURCE.read_bytes()).hexdigest() == MASTER_SHA == manifest['Grate']['sha256']
    assert sha256(SHELL.read_bytes()).hexdigest() == ROOM_SHA == manifest['Catacombs']['sha256']
    a = inspect(SOURCE, proof, 'before')
    b = inspect(candidate, proof, 'after')
    assert a['budget']['triangles'] == manifest['Grate']['triangles']
    assert a['bounds_mm'] == b['bounds_mm']
    for k in ('bar_triangles', 'bar_xyz_sha256', 'bar_x_mm', 'foot_inset_mm'):
        assert a['assembly'][k] == b['assembly'][k]
    assert b['assembly']['nonadjacent_triangle_pairs'] == 0
    delta = {k: b['budget'][k]-a['budget'][k]
             for k in ('bytes', 'triangles', 'vertices_gltf', 'texels', 'slots')}
    return dict(blender=bpy.app.version_string, unreal='NON ESEGUITO',
                room_sha256=ROOM_SHA, before=a, after=b, delta=delta)


def media(proof, reference):
    sizes = {}
    for name, (_, width) in STILLS.items():
        for label in ('before', 'after'):
            path = proof / f'{name}_{label}.png'
            frame = bpy.data.images.load(str(path.resolve()), check_existing=False)
            assert list(frame.size) == [width, width*9//16]
            sizes[path.name] = list(frame.size)
    opened = bpy.data.images.load(str((proof/'open.png').resolve()), check_existing=False)
    other = bpy.data.images.load(str(reference.resolve()), check_existing=False)
    assert list(opened.size) == list(other.size) == [1440, 810]
    pixels = np.empty((2, len(opened.pixels)), dtype=np.float32)
    for image, buf in zip((opened, other), pixels):
        image.pixels.foreach_get(buf)
    changed = int(np.any((pixels[0] != pixels[1]).reshape(-1, 4), axis=1).sum())
    assert not changed
    stream, = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-count_frames', '-show_entries',
        'stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration',
        '-of', 'json', str(proof / 'approach.mp4')]))['streams']
    assert int(stream['nb_read_frames']) == FRAMES and stream['avg_frame_rate'] == '24/1'
    assert [stream['width'], stream['height']] == [1536, 516]
    return dict(stills=sizes, open_size=list(opened.size), changed_pixels_open=changed,
                clip=stream, closed_frames=HIDE, open_frames=FRAMES-HIDE)


if __name__ == '__main__':
    candidate, proof, reference, out = map(Path, sys.argv[sys.argv.index('--')+1:])
    report = compare(candidate, proof)
    report['media'] = media(proof, reference)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
