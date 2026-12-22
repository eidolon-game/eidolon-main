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
    front = imported(path)
    mesh = front.data
    xyz = np.empty(len(mesh.vertices)*3, np.float32)
    mesh.vertices.foreach_get('co', xyz)
    points, inverse = np.unique(xyz.reshape(-1, 3)[:, [0, 2, 1]]*[1, 1, -1],
                                axis=0, return_inverse=True)
    indices = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', indices)
    faces = inverse.reshape(-1)[indices.reshape(-1, 3)]
    assert len(faces) == len(mesh.polygons) and len(mesh.materials) == 9
    # Re-discover physical components after importing, independent of source indices.
    parent = list(range(len(points)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in faces.tolist():
        parent[root(b)] = root(a)
        parent[root(c)] = root(a)
    groups, label = np.unique([root(i) for i in range(len(parent))], return_inverse=True)
    low = np.full((len(groups), 3), np.inf)
    high = -low
    np.minimum.at(low, label, points)
    np.maximum.at(high, label, points)
    mid = (low+high)/2
    tri_ids = label[faces[:, 0]]
    ids = np.flatnonzero((abs(mid[:,0]) < .724) & (mid[:,1] < 2) & (mid[:,2] > .01))
    assert len(ids) == (36 if revised else 33)
    assert len(groups)-len(ids) == 206
    boards = {i for i in ids if low[i,2] < .03}
    assert len(boards) == 8

    def tree(tris):
        used, local = np.unique(tris, return_inverse=True)
        return BVHTree.FromPolygons(points[used].tolist(), local.reshape(-1, 3).tolist(),
                                    all_triangles=True)

    outside = tree(faces[~np.isin(tri_ids, ids)])
    surfaces, contacts, overlap = {}, {}, []
    internal = 0
    for i in ids:
        f = faces[tri_ids == i]
        surfaces[i] = obj = tree(f)
        contacts[i] = set()
        internal += sum(1 for a, b in obj.overlap(obj)
                        if a < b and not set(f[a]).intersection(f[b]))
        if obj.overlap(outside):
            overlap.append(mid[i].round(5).tolist())
        for j in surfaces:
            if j != i and surfaces[j].overlap(obj):
                contacts[i].add(j)
                contacts[j].add(i)
    reached = set(boards)
    for _ in ids:
        reached.update(set().union(*(contacts[k] for k in reached)))
    plate, = [i for i in ids if abs(mid[i,0]-.463)<1e-5 and
              abs(mid[i,1]-1.159)<1e-5 and high[i,0]>.55]
    plate_gap = (low[plate,2] - high[list(boards),2].max())*1000
    # Board tips at the two outer edges sample the worst step under the arch.
    tips = []
    for i in boards:
        board = points[label == i]
        for x in (low[i,0], high[i,0]):
            top = board[abs(board[:,0]-x)<1e-6,1].max()
            tips.append(1000*(.728-np.hypot(x, top-2.035)))
    return dict(blender=bpy.app.version_string, triangles=len(faces), slots=len(mesh.materials),
                components=len(groups), door_parts=len(ids), connected_to_wood=len(reached),
                plate_gap_mm=round(float(plate_gap),2),
                signed_radial_tip_clearance_vs_nominal_arch_mm=[round(float(x),2)
                                                                for x in (min(tips),max(tips))],
                other_facade_hits_by_part_center_m=overlap,
                nonadjacent_self_intersections_within_parts=internal)
def reimport():
    a, b, dest = map(Path, sys.argv[sys.argv.index('--')+1:])
    results = [inspect_mesh(a, False), inspect_mesh(b, True)]
    dest.write_text(json.dumps(results, indent=2))


if __name__ == '__main__' and '--' in sys.argv:
    reimport()


def check_shells(record):
    (pos, norm, uv, tan), tri = record
    assert np.isfinite(np.column_stack([pos, norm, uv, tan])).all()
    p, q, r = pos[tri].astype(float).transpose(1, 0, 2)
    n = np.cross(q-p, r-p)
    n /= np.linalg.norm(n, axis=1)[:, None]
    assert ((norm[tri]*n[:, None]).sum(-1) > .9).all()
    assert np.allclose(np.linalg.norm(norm, axis=1), 1)
    assert np.allclose(np.linalg.norm(tan[:, :3], axis=1), 1)
    assert np.all(np.abs((norm*tan[:, :3]).sum(1)) < 2e-6)
    assert np.all(np.abs(tan[:, 3]) == 1)
    assert (uv > 0).all() and (uv < 1).all()
    a, b, c = uv[tri].astype(float).transpose(1, 0, 2)
    det = np.linalg.det(np.stack([b-a, c-a], axis=1))
    assert np.all(np.sign(det)[:,None] == tan[tri, 3])
    _, remap = np.unique(pos, axis=0, return_inverse=True)
    f = remap.reshape(-1)[tri]
    edges = np.c_[f.ravel(), np.roll(f, 1, axis=1).ravel()]
    _, cnt = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    assert np.all(cnt == 2) and len(np.unique(edges, axis=0)) == len(edges)
    return len(cnt)


def audit(path, revised):
    from build import read, groups, identify
    from PIL import Image
    doc, data = read(path)
    assert len(doc['meshes']) == len(doc['nodes']) == 1
    assert not doc.get('animations') and not doc.get('skins')
    records, faces, low, high = groups(doc, data)
    if revised:
        picks = list(set(faces[2]) | set(faces[4]))
        hoop, = [i for i in picks if np.count_nonzero(faces[2] == i) == 720]
        centre = (low[hoop]+high[hoop])/2
        # At 0 and pi the section is the same. Use the left and right extremes
        # for the centreline, since the bottom of the grip is thicker.
        points = records[2][0][0][records[2][1][faces[2] == hoop]].reshape(-1,3)
        centre[1] = points[points[:,0].argmax(),1]
    else:
        picks = identify(faces, low, high)
        centre = ((low+high)[picks[20:32]]/2).mean(0)
    outside, counts = sha256(), []
    for (fields, tri), labels in zip(records, faces):
        mask = np.isin(labels, picks)
        counts.append(int(mask.sum()))
        for arr in fields:
            outside.update(arr[tri[~mask]].tobytes())
    result = dict(sha256=sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size,
                  triangles=sum(len(t) for _, t in records),
                  vertices=sum(len(arr[0]) for arr, _ in records),
                  primitives=len(records), materials=len(doc['materials']),
                  door_triangles=sum(counts), door_triangles_by_material_index=counts,
                  door_parts=len(picks), components=len(low), images=len(doc['images']),
                  pull_center_gltf_m=centre.round(6).tolist(),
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
    result['door_maps'] = images[3:6]+images[9:]
    if revised:
        result['closed_edges'] = sum(check_shells(records[i]) for i in (2,4))
        result['basis_checked'] = True
    lock = [{k: doc.get(k) for k in ('nodes', 'scene', 'scenes', 'samplers')},
            [m for i, m in enumerate(doc['materials']) if i not in (2,4)]]
    for i in (0, 1, 2, 6, 7, 8):
        lock.extend([doc['textures'][i], doc['images'][i], images[i]])
    return result, lock


def measure_grip(image, pose):
    """Sample the lower arc and the adjacent opening at fixed projected radii."""
    eye, target, lens = pose
    def unit(v):
        return v/np.linalg.norm(v)
    look = unit(np.subtract(target, eye))
    side = unit(np.cross(look, [0, 0, 1]))
    up = np.cross(side, look)
    h, w = image.shape[:2]

    def project(r, theta):
        rays = np.stack([.463+r*np.cos(theta), np.full_like(theta, -.252),
                         1.075+r*np.sin(theta)], axis=-1)-eye
        scale = w*lens/36/(rays@look)
        return np.stack([w/2+scale*(rays@side), h/2-scale*(rays@up)], axis=1)

    def sample(r):
        points = project(r, np.radians(np.linspace(215,325,121)))
        x, y = np.unique(np.floor(points).astype(int), axis=0).T
        luma = image[y,x,:3]@[.2126, .7152, .0722]
        return round(float(np.median(luma)), 2)

    ring, inner = sample(.097), sample(.05)
    px = project(.097, np.array([0.,np.pi]))
    return dict(centerline_width_px=round(float(np.linalg.norm(px[1]-px[0])), 2),
                lower_arc_luma_8bit=ring, inside_luma_8bit=inner,
                difference=round(ring-inner, 2))


def media(folder):
    from PIL import Image
    # Read the same literals as Blender, without importing bpy.
    import ast
    tree = ast.parse((HERE/'render.py').read_text())
    views = {s.targets[0].id.lower(): ast.literal_eval(s.value) for s in tree.body
             if isinstance(s, ast.Assign) and s.targets[0].id in ('SQUARE', 'RETURN', 'LEAF', 'RING')}
    assert len(views) == 4
    out = {}
    for key, pose in views.items():
        out[key] = {}
        for stage in ('before', 'after'):
            with Image.open(folder/f'{key}_{stage}.png') as frame:
                frame.load()
                assert frame.size == ((1440, 810) if key in ('square','return') else (1280, 720))
                out[key][stage] = dict(pixels=list(frame.size),
                                        grip=measure_grip(np.asarray(frame), pose))
    clip = folder/'return.mp4'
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
    for key in ('outside_triangles', 'outside_attributes_sha256', 'pull_center_gltf_m',
                'bounds_gltf_m', 'materials', 'primitives', 'images', 'texels'):
        assert a[key] == b[key], key
    assert a['outside_triangles'] == 12360 and b['door_triangles'] == 2432
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'mounts.json'
        subprocess.run(['blender', '-b', '--factory-startup', '--disable-autoexec', '-t', '4',
                        '--python-exit-code', '1', '-P', str(HERE/'verify.py'), '--',
                        str(SOURCE), str(candidate), str(path)], check=True)
        imported = json.loads(path.read_text())
    for info, scene in zip((a, b), imported):
        assert info['triangles'] == scene['triangles'] and info['components'] == scene['components']
        assert info['door_parts'] == scene['door_parts']
        info['reimport'] = scene
    scene = b['reimport']
    assert scene['connected_to_wood'] == scene['door_parts'] == 36
    assert scene['plate_gap_mm'] == -6 and not scene['other_facade_hits_by_part_center_m']
    assert not scene['nonadjacent_self_intersections_within_parts']
    delta = {k: b[k]-a[k] for k in ('bytes', 'triangles', 'vertices', 'materials', 'primitives',
                                    'images', 'texels', 'door_parts', 'outside_triangles')}
    result = dict(before=a, after=b, delta=delta, preserved_original_images=6,
                  preserved_other_materials=7, same_node_and_scene=True, unreal='NON ESEGUITO',
                  game='NON ESEGUITO')
    if proof:
        result['proof'] = media(*proof)
    dest.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(delta))


if __name__ == '__main__' and '--' not in sys.argv:
    verify(*map(Path, sys.argv[1:]))
