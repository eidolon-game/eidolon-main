"""Binary comparison, Blender reimport and contact checks. Does not run the game."""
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


def geometry(obj):
    mesh = obj.data
    p = np.empty(len(mesh.vertices)*3, np.float32)
    mesh.vertices.foreach_get('co', p)
    f = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', f)
    m = np.empty(len(mesh.polygons), np.int32)
    mesh.polygons.foreach_get('material_index', m)
    assert len(f) == 3*len(m)
    return p.reshape(-1, 3), f.reshape(-1, 3), m


def shells(xyz, tri, slot):
    p, inv = np.unique(xyz, axis=0, return_inverse=True)
    f = inv.reshape(-1)[tri]
    parent = list(range(len(p)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, b, c in f.tolist():
        parent[root(b)] = root(a)
        parent[root(c)] = root(a)
    idx = np.array([root(i) for i in f[:, 0]])
    names = {(3, 484): 'eye', (0, 720): 'socket', (4, 4704): 'wedge', (5, 4284): 'keel',
             (2, 2436): 'jaw', (1, 624): 'hook', (4, 284): 'brow', (2, 236): 'cheek'}
    found = {}
    for k in np.unique(idx):
        mask = idx == k
        m, = np.unique(slot[mask])
        faces = f[mask]
        piece = names[m, len(faces)]
        if piece not in ('jaw', 'wedge', 'keel'):
            piece += '+' if p[faces][:, :, 0].mean() > 0 else '-'
        if piece.startswith('hook'):
            piece += str(len(found))
        assert piece not in found
        found[piece] = faces
    return p, found


def projected(parts, target):
    # Visible material IDs from a 4 px regular grid over the PNG.
    # Ray test the reimported mesh of the head AND the rest of the creature.
    from mathutils.bvhtree import BVHTree
    from render import FAR
    eye, aim, lens = FAR
    look = np.subtract(aim, eye)
    look /= np.linalg.norm(look)
    side = np.cross(look, [0, 0, 1])
    side /= np.linalg.norm(side)
    up = np.cross(side, look)
    points, faces, slots = [], [], []
    for key, node in parts.items():
        p, f, m = geometry(node)
        mat = np.array(node.matrix_world)
        faces.extend((f+len(points)).tolist())
        points.extend((p@mat[:3, :3].T+mat[:3, 3]).tolist())
        slots.extend(m.tolist() if key == 'Head' else [-1]*len(f))
    tree = BVHTree.FromPolygons(points, faces, all_triangles=True)
    y, x = np.mgrid[0:810:4, 0:1440:4]
    rays = look*1440*lens/36+(x[..., None]+.5-720)*side+(405-y[..., None]-.5)*up
    ids = [tree.ray_cast(eye, ray)[2] for ray in rays.reshape(-1, 3).tolist()]
    np.save(target, np.array([-1 if i is None else slots[i] for i in ids], np.int8).reshape(y.shape))


def reimport(path, revised, folder):
    import bpy
    from mathutils.bvhtree import BVHTree
    from render import assembly, position, phase, COUNT

    obj = assembly(path)
    head = obj['Head']
    p, parts = shells(*geometry(head))
    assert len(parts) == (17 if revised else 13)
    v, tri, _ = geometry(obj['Body'])

    def world(points, node):
        mat = np.array(node.matrix_world)
        return points@mat[:3, :3].T+mat[:3, 3]

    def tree(vertices, faces):
        used, remap = np.unique(faces, return_inverse=True)
        return BVHTree.FromPolygons(vertices[used].tolist(), remap.reshape(-1, 3).tolist(),
                                    all_triangles=True)
    poses = {}
    for frame in (9, 20):
        position(obj, frame)
        event, d, pitch = phase(frame)
        projected(obj, folder/f'{event}_{int(revised)}.npy')
        points = world(p, head)
        tip = points[p[:, 1].argmin()]
        body = tree(world(v, obj['Body']), tri)
        surfaces = {name: tree(points, f) for name, f in parts.items()}
        contacts = {name: sorted(k for k, other in surfaces.items()
                                 if k != name and surface.overlap(other))
                    for name, surface in surfaces.items()}
        hits = sorted(k for k, surface in surfaces.items() if body.overlap(surface))
        inner = {}
        for name, surf in surfaces.items():
            f = parts[name]
            inner[name] = sum(1 for a, b in surf.overlap(surf)
                              if a < b and not set(f[a]).intersection(f[b]))
        assert sum(inner.values()) == 0
        assert 'wedge' in contacts['keel'] and 'wedge' in contacts['jaw']
        for hand in ('+', '-'):
            assert 'socket'+hand in contacts['eye'+hand]
            if revised:
                for label in ('brow', 'cheek'):
                    assert {'wedge', 'socket'+hand} <= set(contacts[label+hand])
        poses[event] = dict(frame=frame, pitch_deg=pitch, travel_m=d,
                            tip_height_cm=round(float(tip[2]*100), 3),
                            low_point_cm=round(float(points[:, 2].min()*100), 3),
                            body_contacts=hits, self_intersections_within_parts=sum(inner.values()),
                            orbit_contacts={k: c for k, c in contacts.items()
                                            if k.startswith(('eye', 'brow', 'cheek'))})
    # Independently predict the transform for all original and added vertices.
    worst = 0.
    for i in range(COUNT):
        position(obj, i)
        dist = min(.05*i*1.55, .775)+max(0, i-28)*.05*7.7/1.05
        x, y, z = p.T.astype(float)
        a = np.deg2rad(16 if 10 <= i < 47 else 0)
        target = np.c_[x, y*np.cos(a)-z*np.sin(a)-.99-min(7.70, dist),
                       y*np.sin(a)+z*np.cos(a)+1.84]
        worst = max(worst, np.linalg.norm(world(p, head)-target, axis=1).max())
    assert worst < .000002
    return dict(blender=bpy.app.version_string, poses=poses, transform_frames=COUNT,
                max_position_error_mm=round(float(worst*1000), 6), shells=len(parts),
                triangles=len(head.data.polygons), materials=len(head.data.materials))


if __name__ == '__main__' and '--' in sys.argv:
    a, b, dest = map(Path, sys.argv[sys.argv.index('--')+1:])
    dest.write_text(json.dumps([reimport(a, False, dest.parent), reimport(b, True, dest.parent)], indent=2))


def audit(path, revised):
    from build import read, slot
    from PIL import Image

    doc, chunks = read(path)
    assert len(doc['meshes']) == len(doc['nodes']) == 1
    assert not doc.get('skins') and not doc.get('animations')
    assert doc['nodes'] == [dict(mesh=0, name='SM_MineBorer_Head')]
    records = [slot(doc, chunks, i) for i in range(6)]
    pos = np.vstack([r[0] for r in records])
    for p, n, uv, t, f in records:
        assert np.isfinite(np.column_stack([p, n, uv, t])).all()
        assert f.max() < len(p) and uv.min() >= 0 and uv.max() <= 1
        assert np.allclose(np.linalg.norm(n, axis=1), 1, atol=.0001)
        assert np.allclose(np.linalg.norm(t[:, :3], axis=1), 1, atol=.0001)
        assert np.all(np.abs(t[:, 3]) == 1)
        a, b, c = uv[f].transpose(1, 0, 2)
        g, h = b-a, c-a
        assert np.all(abs(g[:, 0]*h[:, 1]-g[:, 1]*h[:, 0]) > 1e-12)
        a, b, c = p[f].astype(float).transpose(1, 0, 2)
        assert np.all(np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-11)
        _, remap = np.unique(p, axis=0, return_inverse=True)
        tri = remap.reshape(-1)[f]
        edges = np.c_[tri.ravel(), np.roll(tri, 1, axis=1).ravel()]
        _, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
        assert np.all(counts == 2) and len(np.unique(edges, axis=0)) == len(edges)
    images = []
    for info in doc['images']:
        blob = chunks[info['bufferView']]
        with Image.open(BytesIO(blob)) as im:
            im.load()
            images.append(dict(pixels=list(im.size), bytes=len(blob), format=im.format,
                               sha256=sha256(blob).hexdigest()))
    m = doc['materials']
    assert len(m) == len(doc['meshes'][0]['primitives']) == 6
    assert sum('normalTexture' in k for k in m) == 4
    assert all(not k.get('emissiveTexture') and not any(k.get('emissiveFactor', [])) for k in m)
    ue = pos[:, [2, 0, 1]].astype(float)*[100, -100, 100]
    info = dict(bytes=path.stat().st_size, sha256=sha256(path.read_bytes()).hexdigest(),
                vertices=len(pos), triangles=sum(len(r[-1]) for r in records),
                bounds_local_cm=[ue.min(0).round(5).tolist(), ue.max(0).round(5).tolist()],
                materials=len(m), primitives=len(records), normal_mapped=4,
                textures=len(images), texels=sum(w*h for w, h in (j['pixels'] for j in images)),
                material_names=[j['name'] for j in m], maps=images)
    if revised:
        assert len(images) == 13
    return info, records


def media(folder, masks):
    from PIL import Image
    results = {}
    for view in ('approach', 'windup', 'profile', 'detail'):
        items = {}
        for stage in ('before', 'after'):
            with Image.open(folder/f'{view}_{stage}.png') as im:
                assert im.size == (1440, 810) and im.mode == 'RGB'
                rgb = np.asarray(im)[::4, ::4]
            if view in ('profile', 'detail'):
                items[stage] = {'pixels': [1440, 810]}
                continue
            # Fixed pixels where the nearest surface is the same material on both GLBs.
            a, b = [np.load(masks/f'{view}_{i}.npy') for i in range(2)]
            y = rgb@[.2126, .7152, .0722]
            assert y.shape == a.shape == b.shape
            wedge, keel = [y[(a == i) & (b == i)] for i in (4, 5)]
            items[stage] = dict(wedge_samples=len(wedge), keel_samples=len(keel),
                                wedge_luma_median=round(float(np.median(wedge)), 2),
                                keel_luma_median=round(float(np.median(keel)), 2),
                                delta_medians=round(float(np.median(keel)-np.median(wedge)), 2))
        results[view] = items
    stream, = json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-count_frames', '-show_entries',
         'stream=codec_name,width,height,r_frame_rate,duration,nb_read_frames',
         '-of', 'json', str(folder/'charge.mp4')]))['streams']
    assert stream == dict(codec_name='h264', width=1472, height=500, r_frame_rate='20/1',
                          duration='3.100000', nb_read_frames='62')
    results['charge'] = stream
    return results


def verify(candidate, dest, *proof):
    from build import SOURCE, MASTER, BASE
    before, orig = audit(SOURCE, False)
    after, changed = audit(candidate, True)
    assert before['sha256'] == MASTER
    meta = json.loads((BASE/'manifest.json').read_bytes())['parts']
    ref, = [p for p in meta if p['name'] == 'Head']
    assert before['bounds_local_cm'] == after['bounds_local_cm'] == [
        ref['local_bounds_cm'][k] for k in ('min', 'max')]
    assert before['maps'][:6] == after['maps'][:6]
    assert before['material_names'] == after['material_names']
    for i, (a, b) in enumerate(zip(orig, changed)):
        for j, (field, new) in enumerate(zip(a, b)):
            if i == 3 and j in (2, 3):
                continue
            assert field.tobytes() == new[:len(field)].tobytes()
    assert before['triangles'] == ref['triangles'] == 17576
    delta = {k: after[k]-before[k] for k in ('bytes', 'triangles', 'vertices', 'textures',
                                             'texels', 'materials', 'primitives')}
    assert delta['triangles'] == 1040
    full = sum(p['triangles'] for p in meta)
    result = dict(before=before, after=after, delta=delta, source_triangles_preserved=17576,
                  assembly_triangles=[full, full+delta['triangles']], pivot_cm=ref['pivot_cm'],
                  unreal='NON ESEGUITO', game='NON ESEGUITO')
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        report = folder/'inspection.json'
        subprocess.run(['blender', '-b', '--factory-startup', '--disable-autoexec', '-t', '4',
                        '--python-exit-code', '1', '-P', str(HERE/'verify.py'), '--',
                        str(SOURCE), str(candidate), str(report)], check=True)
        a, b = json.loads(report.read_text())
        for entry, check in ((before, a), (after, b)):
            assert entry['triangles'] == check['triangles']
            entry['reimport'] = check
        for key in a['poses']:
            for field in ('body_contacts', 'tip_height_cm', 'low_point_cm'):
                assert a['poses'][key][field] == b['poses'][key][field]
        if proof:
            result['proof'] = media(*proof, folder)
    dest.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(delta))


if __name__ == '__main__' and '--' not in sys.argv:
    verify(*map(Path, sys.argv[1:]))
