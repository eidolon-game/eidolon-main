"""Compare the actual GLBs and check mounting contacts again after Blender import."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def inspect_mesh(path, revised):
    import bpy
    from mathutils.bvhtree import BVHTree
    from render import imported

    bpy.ops.wm.read_factory_settings(use_empty=True)
    hall = imported(path)
    mesh = hall.data
    xyz = np.empty(len(mesh.vertices)*3, np.float32)
    mesh.vertices.foreach_get('co', xyz)
    points, inverse = np.unique(xyz.reshape(-1, 3)[:, [0, 2, 1]]*[1, 1, -1],
                                axis=0, return_inverse=True)
    indices = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', indices)
    faces = inverse.reshape(-1)[indices.reshape(-1, 3)]
    assert len(faces) == len(mesh.polygons) and len(mesh.materials) == 10
    # Re-discover physical components after importing, independent of source indices.
    parent = list(range(len(points)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in faces.tolist():
        parent[root(b)] = parent[root(a)]
        parent[root(c)] = root(a)
    groups, label = np.unique([root(i) for i in range(len(parent))], return_inverse=True)
    low = np.full((len(groups), 3), np.inf)
    high = -low
    np.minimum.at(low, label, points)
    np.maximum.at(high, label, points)
    mid = (low+high)/2
    tri_ids = label[faces[:, 0]]
    signs = [np.flatnonzero((abs(mid[:, 0]-x) < .48) & (mid[:, 2] > .09) &
                            (mid[:, 1] > 1.24) & (mid[:, 1] < 3.55)) for x in (.47, 4.62)]
    assert all(len(g) == (24 if revised else 7) for g in signs)
    assert len(groups)-sum(map(len, signs)) == 340

    def tree(tris):
        used, local = np.unique(tris, return_inverse=True)
        return BVHTree.FromPolygons(points[used].tolist(), local.reshape(-1, 3).tolist(),
                                    all_triangles=True)

    outside = tree(faces[~np.isin(tri_ids, signs)])
    results = []
    for ids in signs:
        surfaces, contacts, overlap = {}, {}, []
        roots, embed = set(), []
        internal = 0
        for i in ids:
            f = faces[tri_ids == i]
            surfaces[i] = obj = tree(f)
            contacts[i] = set()
            internal += sum(1 for a, b in obj.overlap(obj)
                            if a < b and not set(f[a]).intersection(f[b]))
            if obj.overlap(outside):
                overlap.append(mid[i].round(5).tolist())
                if low[i, 2] < .03:
                    x, z, _ = mid[i]
                    hit, *_ = outside.ray_cast((x, z, .16), (0, 0, -1), .16)
                    assert hit is not None
                    embed.append(round((hit.z-low[i, 2])*1000, 2))
                    roots.add(i)
            for j in surfaces:
                if j != i and surfaces[j].overlap(obj):
                    contacts[i].add(j)
                    contacts[j].add(i)
        reached = set(roots)
        for _ in ids:
            reached.update(set().union(*(contacts[k] for k in reached)))
        results.append(dict(parts=len(ids), hits_on_facade_by_part_center_m=overlap,
                            anchors=len(roots), anchor_depth_mm=embed,
                            parts_linked_to_anchors=len(reached),
                            isolated_parts=[mid[i].round(5).tolist() for i in ids if not contacts[i]],
                            nonadjacent_self_intersections_within_parts=internal))
    return dict(blender=bpy.app.version_string, triangles=len(faces), slots=len(mesh.materials),
                components=len(groups), signs=results)


def reimport():
    a, b, dest = map(Path, sys.argv[sys.argv.index('--')+1:])
    results = [inspect_mesh(a, False), inspect_mesh(b, True)]
    dest.write_text(json.dumps(results, indent=2))


if __name__ == '__main__' and '--' in sys.argv:
    reimport()


def audit(path, revised):
    from build import read, groups, identify, CRIMSON
    from PIL import Image
    doc, data = read(path)
    assert len(doc['meshes']) == len(doc['nodes']) == 1
    assert not doc.get('animations') and not doc.get('skins')
    records, faces, low, high = groups(doc, data)
    picks = list(set(faces[CRIMSON])) if revised else sum(identify(faces, low, high), [])
    original_slabs = [i for i in picks if np.allclose(high[i]-low[i], (.79, 2.19, .048))]
    assert len(original_slabs) == 2
    boards, outside, counts = [], sha256(), []
    for i, ((fields, tri), labels) in enumerate(zip(records, faces)):
        mask = np.isin(labels, picks)
        counts.append(int(mask.sum()))
        for arr in fields:
            outside.update(arr[tri[~mask]].tobytes())
        boards.extend(t.tobytes() for t in fields[0][tri[np.isin(labels, original_slabs)]])
    assert len(boards) == 120
    result = dict(sha256=sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size,
                  triangles=sum(len(t) for _, t in records),
                  vertices=sum(len(arr[0]) for arr, _ in records),
                  primitives=len(records), materials=len(doc['materials']),
                  signs_triangles=sum(counts), signs_triangles_by_material_index=counts,
                  signs_parts=len(picks), components=len(low), images=len(doc['images']),
                  boards_position_sha256=sha256(b''.join(sorted(boards))).hexdigest(),
                  outside_attributes_sha256=outside.hexdigest(),
                  bounds_gltf_m=[low.min(0).round(6).tolist(), high.max(0).round(6).tolist()])
    result['outside_triangles'] = result['triangles']-sum(counts)
    images = []
    for image in doc['images']:
        blob = data[image['bufferView']]
        with Image.open(BytesIO(blob)) as pic:
            pic.load()
            images.append(dict(size=list(pic.size), bytes=len(blob), sha256=sha256(blob).hexdigest()))
    result['texels'] = sum(w*h for w, h in (i['size'] for i in images))
    if revised:
        result['new_images'] = images[12:]
        (pos, norm, uv, tan), tri = records[CRIMSON]
        # Check geometry, tangent basis, UV borders and closed edges per shell.
        assert np.isfinite(np.column_stack([pos, norm, uv, tan])).all()
        p, q, r = pos[tri].astype(float).transpose(1, 0, 2)
        n = np.cross(q-p, r-p)
        n /= np.linalg.norm(n, axis=1)[:, None]
        assert np.allclose(norm[tri], n[:, None], atol=2e-6)
        assert np.allclose(np.linalg.norm(tan[:, :3], axis=1), 1)
        assert np.all(np.abs((norm*tan[:, :3]).sum(1)) < 2e-6)
        assert np.all(np.abs(tan[:, 3]) == 1)
        _, remap = np.unique(pos, axis=0, return_inverse=True)
        f = remap.reshape(-1)[tri]
        edges = np.c_[f.ravel(), np.roll(f, 1, axis=1).ravel()]
        _, cnt = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
        assert np.all(cnt == 2) and len(np.unique(edges, axis=0)) == len(edges)
        u, v = uv.T*512
        strips = np.array([0, 176, 352, 384, 416, 448, 480, 512])
        assert np.all(np.ptp(np.searchsorted(strips, u)[tri], axis=1) == 0)
        pad = abs(u[:, None]-strips).min()
        # Only U separates materials. V repeats the same strip.
        vertical = min(v.min(), 512-v.max())
        assert vertical > 1
        assert pad >= 5
        result.update(min_base_v_margin_px=round(float(vertical), 3),
                      min_base_u_strip_margin_px=round(float(pad), 3),
                      signs_closed_edges=len(cnt), basis_checked=True)
    # Compare the full material definitions, node, scene, texture references and image bytes.
    lock = [{k: doc.get(k) for k in ('nodes', 'scene', 'scenes', 'samplers')},
            [m for i, m in enumerate(doc['materials']) if i != CRIMSON],
            doc['textures'][:12], doc['images'][:12], images[:12]]
    return result, lock


def color_difference(image, coords, lens):
    # Project a patch of the left board and the centre of a single oak door plank.
    eye, target = map(np.asarray, coords)
    def unit(v):
        return v/np.linalg.norm(v)
    look = unit(target-eye)
    side = unit(np.cross(look, [0, 0, 1]))
    up = np.cross(side, look)
    height, width = image.shape[:2]

    def patch(x, dx, depth):
        rays = np.array([[-4.75+depth, -1.05+x+i, h] for i in (-dx, dx)
                         for h in (1.53, 2.01)])-eye
        scale = width*lens/36/(rays@look)
        px = width/2+scale*(rays@side)
        py = height/2-scale*(rays@up)
        a, b = int(np.ceil(max(px[:2]))), int(min(px[2:]))
        c, d = int(np.ceil(max(py[1::2]))), int(min(py[::2]))
        assert 0 <= a < b < width and 0 <= c < d < height
        rgb = np.median(image[c:d, a:b], axis=(0, 1))/255
        lin = np.where(rgb <= .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4)
        xyz = np.array([[.4124564, .3575761, .1804375], [.2126729, .7151522, .072175],
                        [.0193339, .119192, .9503041]])@lin/[.95047, 1, 1.08883]
        l, m, n = np.where(xyz > (6/29)**3, np.cbrt(xyz), xyz/(3*(6/29)**2)+4/29)
        return dict(rect_xyxy=[a, c, b, d], rgb_median=(rgb*255).tolist()), np.array(
            [116*m-16, 500*(l-m), 200*(m-n)])

    panel, p = patch(.47, .16, .254)
    door, q = patch(2.55-2.5*.97/4, .065, .1065)
    return dict(panel=panel, door=door, delta_E76=round(float(np.linalg.norm(p-q)), 2))


def media(folder):
    from PIL import Image
    views = {'square': ((5.9, 2., 1.72), (-4.72, -.62, 2.26), 26),
             'guild': ((-1.14, 2.32, 1.71), (-4.71, 1.54, 2.), 27)}
    out = {}
    for key in [*views, 'near', 'joint']:
        out[key] = {}
        for stage in ('before', 'after'):
            with Image.open(folder/f'{key}_{stage}.png') as frame:
                frame.load()
                assert frame.size == ((1600, 900) if key in views else (1280, 720))
                out[key][stage] = {'pixels': list(frame.size)}
                if key in views:
                    pose = views[key]
                    out[key][stage].update(color_difference(np.asarray(frame), pose[:2], pose[2]))
    clip = folder/'approach.mp4'
    stream, = json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-count_frames', '-show_entries',
         'stream=codec_name,width,height,r_frame_rate,duration,nb_read_frames',
         '-of', 'json', str(clip)]))['streams']
    assert stream == dict(codec_name='h264', width=1280, height=444, r_frame_rate='24/1',
                          duration='2.000000', nb_read_frames='48')
    out['approach'] = stream
    return out


def verify(candidate, dest, *proof):
    from build import SOURCE, MASTER
    a, lock = audit(SOURCE, False)
    b, changed = audit(candidate, True)
    assert a['sha256'] == MASTER and lock == changed
    for key in ('outside_triangles', 'outside_attributes_sha256', 'boards_position_sha256',
                'bounds_gltf_m', 'materials', 'primitives'):
        assert a[key] == b[key], key
    assert a['outside_triangles'] == 20400 and b['signs_triangles'] == 2224
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'mounts.json'
        subprocess.run(['blender', '-b', '--factory-startup', '--disable-autoexec', '-t', '4',
                        '--python-exit-code', '1', '-P', str(HERE/'verify.py'), '--',
                        str(SOURCE), str(candidate), str(path)], check=True)
        imported = json.loads(path.read_text())
    for info, scene in zip((a, b), imported):
        assert info['triangles'] == scene['triangles'] and info['components'] == scene['components']
        info['reimport'] = scene
    for sign in b['reimport']['signs']:
        assert sign['parts_linked_to_anchors'] == sign['parts'] == 24
        assert sign['anchors'] == len(sign['hits_on_facade_by_part_center_m']) == 2
        assert min(sign['anchor_depth_mm']) > 0
        assert not sign['isolated_parts'] and not sign['nonadjacent_self_intersections_within_parts']
    delta = {k: b[k]-a[k] for k in ('bytes', 'triangles', 'vertices', 'materials', 'primitives',
                                    'images', 'texels', 'signs_parts', 'outside_triangles')}
    result = dict(before=a, after=b, delta=delta, preserved_original_images=12,
                  preserved_other_materials=9, same_node_and_scene=True, unreal='NON ESEGUITO',
                  game='NON ESEGUITO')
    if proof:
        result['proof'] = media(*proof)
    dest.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(delta))


if __name__ == '__main__' and '--' not in sys.argv:
    verify(*map(Path, sys.argv[1:]))
