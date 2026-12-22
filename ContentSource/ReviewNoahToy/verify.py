"""Independent reimport of three states of the toy, camera masks and bench contact checks."""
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
from render import HOUSE, HOUSE_SHA, SEAT, SHIFT_Y, NEAR, DETAIL, GAME, FRAMES, imported, approach

ROOT = Path(__file__).resolve().parents[1] / 'FirstDescent'
SOURCE = ROOT / 'SM_Descent_Toy.glb'
MASTER = '12716ccce9ec088abbdf3fde4059bba214f0359315e0fa031be9c58006aca459'
FIRST_SHA = 'd303b8360d6e7cc47a8047173c519be073baa8b3c93b29a0bad7b47a777fa036'


def islands(mesh):
    """Group triangles sharing positions across glTF seams, including bevels."""
    edges = defaultdict(set)
    points = [tuple(v.co) for v in mesh.vertices]
    faces = []
    for f in mesh.polygons:
        keys = [points[i] for i in f.vertices]
        for key in keys:
            edges[key].update(keys)
        faces.append(keys)
    ids = {}
    groups = []
    for seed in edges:
        if seed in ids:
            continue
        stack = [seed]
        while stack:
            key = stack.pop()
            if key not in ids:
                ids[key] = len(groups)
                stack.extend(edges[key])
        groups.append(dict(tris=[], area=defaultdict(float)))
    for tri, f in zip(faces, mesh.polygons):
        group = groups[ids[tri[0]]]
        group['tris'].append(tri)
        group['area'][mesh.materials[f.material_index].name] += f.area
    for item in groups:
        item['material'] = max(item['area'], key=item['area'].get)
        coords = np.unique(np.array(item['tris']).reshape(-1, 3), axis=0)
        item['low'] = coords.min(axis=0)
        item['high'] = coords.max(axis=0)
        item['center'] = (item['high'] + item['low'])/2
        item['points'] = coords
    return sorted(groups, key=lambda g: (g['material'], *g['center']))


def tree(tris):
    vertices = np.asarray(tris).reshape(-1, 3)
    return BVHTree.FromPolygons(vertices.tolist(), np.arange(len(vertices)).reshape(-1, 3).tolist(),
                                all_triangles=True)


def bench():
    assert sha256(HOUSE.read_bytes()).hexdigest() == HOUSE_SHA
    house = imported(HOUSE)
    coords = np.array([v.co[:] for v in house.data.vertices]) - np.array(SEAT)
    triangles = coords[[f.vertices[:] for f in house.data.polygons]]
    return tree(triangles)


def budget(path, mesh):
    data = path.read_bytes()
    header = json.loads(data[20:20+struct.unpack_from('<I', data, 12)[0]])
    assert header['nodes'] == [{'name': 'SM_Descent_Toy', 'mesh': 0}]
    assert len(header['meshes']) == len(header['buffers']) == 1
    assert not any(k in header for k in ('animations', 'skins', 'cameras', 'extensions'))
    assert 'uri' not in header['buffers'][0]
    assert all('bufferView' in img and 'uri' not in img for img in header['images'])
    primitives = header['meshes'][0]['primitives']
    assert [p['material'] for p in primitives] == list(range(4))
    attrs = set(primitives[0]['attributes'])
    assert all(set(p['attributes']) == attrs for p in primitives)
    assert {'POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0'} <= attrs
    assert ('COLOR_0' in attrs) == (path != SOURCE)
    assert all(len(f.vertices) == 3 and f.area > 0 for f in mesh.polygons)
    uv = np.array([v.uv[:] for v in mesh.uv_layers.active.data]).reshape(-1, 3, 2)
    assert np.isfinite(uv).all() and np.min(abs(np.linalg.det(uv[:, 1:]-uv[:, :1]))) > 1e-12
    images = {n.image.name: n.image for mat in mesh.materials
              for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE'}
    assert len(images) == len(header['images'])
    digest = sha256(data).hexdigest()
    finish = {}
    if path != SOURCE:
        mr = images['Enamel_MR']
        assert mr.colorspace_settings.name == 'Non-Color'
        buf = np.empty(len(mr.pixels), dtype=np.float32)
        mr.pixels.foreach_get(buf)
        roughness = buf.reshape(-1, 4)[:, 1]
        finish['roughness_texels_p10_p50_p90'] = np.percentile(roughness, (10, 50, 90)).round(4).tolist()
        if digest != FIRST_SHA:
            # Only the four cylindrical rolling strips may sample the chipped paint.
            counts = defaultdict(int)
            for f in mesh.polygons:
                if mesh.materials[f.material_index].name != 'Toy wood crimson':
                    continue
                v = uv[f.index, :, 1]
                if v.max() < .72:
                    assert v.min() > .04
                    continue
                assert v.min() > .8 and v.max() < .96
                x, y = np.sign(f.center.x)*.191, np.sign(f.center.y)*.115
                for index in f.vertices:
                    px, py, pz = mesh.vertices[index].co
                    assert abs(abs(py-y)-.011) < 1e-5
                    assert abs(np.hypot(px-x, pz-.079)-.0783743) < 1e-5
                counts[(x, y)] += 1
            assert sorted(counts.values()) == [48]*4
            finish['rolling_strip_triangles_per_wheel'] = sorted(counts.values())
    return dict(sha256=digest, bytes=len(data), finish=finish,
                materials=[m.name for m in mesh.materials], attributes=sorted(attrs),
                triangles=len(mesh.polygons), vertices_glTF=sum(
                    header['accessors'][p['attributes']['POSITION']]['count'] for p in primitives),
                embedded_images=[list(images[n].size) for n in sorted(images)],
                image_pixels=sum(i.size[0]*i.size[1] for i in images.values()))


def contact(parts, stage, offset):
    shifted = [tree(np.array(p['tris']) + (0, offset, 0)) for p in parts]
    wheels = [p for p in parts if p['low'][2] < .01]
    assert len(wheels) == 4
    gaps, samples, margins = [], 0, []
    # Scan towards the free edge at each axle with a 0.1 mm pitch.
    edges = {}
    for x in set(p['center'][0] for p in wheels):
        flat = outer = 0
        for i in range(1900, 2301):
            hit = stage.ray_cast((x, -i/10000, .04), (0, 0, -1))[0]
            if hit is not None:
                outer = i/10
                if abs(hit.z) < 1e-6:
                    flat = i/10
        assert outer > flat > 190
        edges[x] = flat, outer
    for wheel in wheels:
        x, y, _ = wheel['center']
        hit, normal, *_ = stage.ray_cast((x, y+offset, .04), (0, 0, -1))
        assert hit is not None and normal.z > .999
        gaps.append(round(1000*(wheel['low'][2]-hit.z), 4))
        for px, py, pz in wheel['points']:
            if pz <= wheel['low'][2]+1e-6:
                surface, normal, *_ = stage.ray_cast((px, py+offset, .04), (0, 0, -1))
                assert surface and normal.z > .999 and abs(surface.z-hit.z) < 1e-6
                margins.append(edges[x][0] + 1000*(py+offset))
                samples += 1
    pin_front = min(p['low'][1] for p in parts if abs(p['center'][1]) > .14) + offset
    outer = min(edge[1] for edge in edges.values())
    return dict(studio_dy_mm=round(1000*offset), wheel_gaps_mm=gaps, low_points_over_seat=samples,
                min_tread_margin_to_flat_edge_mm=round(min(margins), 1),
                signed_pin_margin_to_outer_edge_mm=round(outer + 1000*pin_front, 1),
                islands_touching_house=[i for i, t in enumerate(shifted) if stage.overlap(t)])


def check_parts(parts):
    # Component overlap is expected at joints. Check each shell separately.
    trees = [tree(p['tris']) for p in parts]
    graph = []
    for i, t in enumerate(trees):
        tris = parts[i]['tris']
        assert not any(a < b and set(tris[a]).isdisjoint(tris[b]) for a, b in t.overlap(t))
        graph.append([j for j, other in enumerate(trees) if j != i and t.overlap(other)])
    seen, stack = set(), [0]
    while stack:
        key = stack.pop()
        if key not in seen:
            seen.add(key)
            stack.extend(graph[key])
    assert len(seen) == len(parts)
    return graph


def retained(parts):
    # Same triangles across normal, UV and material splits. Units of 0.001 mm.
    original = [p for p in parts if p['material'] == 'Toy oak' or abs(p['center'][1]) > .14]
    assert len(original) == 5
    faces = [sorted(tuple(round(x*1e6) for x in v) for v in tri)
             for p in original for tri in p['tris']]
    return dict(deck_and_hub_triangles=len(faces),
                geometric_sha256=sha256(json.dumps(sorted(faces)).encode()).hexdigest())
def eye_test(parts, house):
    """Count pixel centres whose first hit is the near eye, without AA."""
    eye, = [p for p in parts if p['material'] == 'Toy heartwood'
            and .2 < p['center'][0] < .26 and p['center'][1] < 0]
    tris = eye['tris'] + [tri for p in parts if p is not eye for tri in p['tris']]
    model = tree(tris)

    def count(pose, width):
        xyz, target, lens = pose
        cam = Vector(xyz) - Vector(SEAT)
        rotation = (Vector(target)-Vector(xyz)).to_track_quat('-Z', 'Y')
        focal = width*lens/36
        half = np.array([width/2, width*9/32])
        corners = np.array([rotation.inverted() @ (Vector(v)-cam) for v in eye['points']])
        xy = half + corners[:, :2]*focal / -corners[:, 2:]
        x0, y0 = np.maximum(np.floor(xy.min(axis=0)), 0).astype(int)
        x1, y1 = np.minimum(np.ceil(xy.max(axis=0)), half*2).astype(int)
        total = 0
        for y in range(y0, y1):
            for x in range(x0, x1):
                direction = rotation @ Vector((x+.5-half[0], y+.5-half[1], -focal))
                _, _, face, depth = model.ray_cast(cam, direction)
                if face is not None and face < len(eye['tris']):
                    if house.ray_cast(cam, direction, depth)[0] is None:
                        total += 1
        return total

    frames = [count(approach(i), 768) for i in range(FRAMES)]
    assert min(frames) > 0
    return dict(near=count(NEAR, 1440), detail=count(DETAIL, 1440),
                game=count(GAME, 1920), movie_min=min(frames), movie_max=max(frames),
                movie_frames_visible=sum(val > 0 for val in frames))


def inspect(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = imported(path)
    cost = budget(path, model.data)
    parts = islands(model.data)
    assert len(parts) == 21
    stage = bench()
    points = np.concatenate([p['points'] for p in parts])
    bounds = np.round(1000*np.array([points.min(axis=0), points.max(axis=0)]), 4).tolist()
    contacts = contact(parts, stage, 0)
    trial = contact(parts, stage, SHIFT_Y)
    if path != SOURCE:
        assert not trial['islands_touching_house']
    # Sort triangle corners to ignore the seam splits and index order in glTF.
    faces = sorted(sorted(t) for p in parts for t in p['tris'])
    geometry = sha256(np.asarray(faces, dtype='<f4').tobytes()).hexdigest()
    return dict(budget=cost, bounds_mm=bounds, retained=retained(parts), joints=check_parts(parts),
                xyz_triangles_sha256=geometry,
                centers_mm_by_island=[np.round(1000*p['center'], 3).tolist() for p in parts],
                placement=contacts, studio_shift_only=trial, eye_pixels=eye_test(parts, stage))


def media(proof):
    sizes = {}
    for shot, width in [('game', 1920), ('near', 1440), ('detail', 1440)]:
        for state in ('before', 'after'):
            path = proof / f'{shot}_{state}.png'
            image = bpy.data.images.load(str(path.resolve()), check_existing=False)
            assert list(image.size) == [width, width*9//16]
            sizes[path.name] = list(image.size)
    for name in ('seat_side_ref.png', 'seat_side.png', 'seat_near.png'):
        img = bpy.data.images.load(str((proof / name).resolve()), check_existing=False)
        assert list(img.size) == [1440, 810]
        sizes[name] = list(img.size)
    meta = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-count_frames', '-show_entries',
        'stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration',
        '-of', 'json', str(proof / 'approach.mp4')]))
    stream, = meta['streams']
    assert int(stream['nb_read_frames']) == FRAMES and stream['avg_frame_rate'] == '24/1'
    assert [stream['width'], stream['height']] == [2304, 516]
    return dict(stills=sizes, clip=stream)


def compare(first_path, candidate):
    assert sha256(SOURCE.read_bytes()).hexdigest() == MASTER
    assert sha256(first_path.read_bytes()).hexdigest() == FIRST_SHA
    before, first, after = inspect(SOURCE), inspect(first_path), inspect(candidate)
    for key in ('bounds_mm', 'retained'):
        assert before[key] == first[key] == after[key]
    assert before['budget']['materials'] == first['budget']['materials'] == after['budget']['materials']
    assert before['placement']['wheel_gaps_mm'] == after['placement']['wheel_gaps_mm']
    for key in ('xyz_triangles_sha256', 'eye_pixels', 'placement', 'studio_shift_only', 'joints'):
        assert first[key] == after[key], key
    assert after['studio_shift_only']['min_tread_margin_to_flat_edge_mm'] > 0

    def delta(previous):
        return {k: after['budget'][k]-previous['budget'][k]
                for k in ('triangles', 'vertices_glTF', 'bytes', 'image_pixels')}

    return dict(blender=bpy.app.version_string, unreal='NON ESEGUITO',
                house_sha256=HOUSE_SHA, before=before, first=first, after=after,
                delta=delta(before), delta_from_first=delta(first))


if __name__ == '__main__':
    first, candidate, proof, out = map(Path, sys.argv[sys.argv.index('--')+1:])
    report = compare(first, candidate)
    report['media'] = media(proof)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
