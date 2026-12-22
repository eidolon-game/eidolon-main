"""Blender 4.3.2. Compare two independent imports, using R28's published ray test."""
import json
from hashlib import sha256
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Studio/Tools/scripts/review_visual"))
from leech_rig import load, check, arr, CLIP
from leech_readback import xyz, fresh, extract, bounds, authored
from leech_band_arc import probe
from leech_visibility import BAND

PIN = "8af56d47a8f41a92d46ea12cca4cf5e9a2339179c546656a65e63b0ed11e0610"


def contract(a, b):
    for k in ('skins', 'nodes', 'animations', 'scenes'):
        check(a[0][k] == b[0][k], k)
    keys = [a[0]['skins'][0]['inverseBindMatrices']]
    keys.extend(s[k] for s in a[0]['animations'][0]['samplers'] for k in ('input', 'output'))
    for i in keys:
        check(np.array_equal(arr(a, i), arr(b, i)), 'bind or track')
    for p, q in zip(*[x[0]['meshes'][0]['primitives'] for x in (a, b)], strict=True):
        if p['material'] == 4:
            continue
        check(np.array_equal(arr(a, p['indices']), arr(b, q['indices'])), 'original topology')
        for k in ('JOINTS_0', 'WEIGHTS_0', 'POSITION'):
            u, v = (arr(x, y['attributes'][k]) for x, y in ((a, p), (b, q)))
            for r in p['extras']['source_parts']:
                if r['name'] == BAND and k == 'POSITION':
                    continue
                sl = slice(r['first'], r['first']+r['count'])
                check(np.array_equal(u[sl], v[sl]), r['name']+' '+k)


def groups(faces):
    # Compare each moving claw as a unit against every other named part.
    out = {}
    for key, tri in faces.items():
        name = 'Hook'+key[-1] if key.startswith('Upper hook') and 'hinge' not in key else key
        out.setdefault(name, []).append(tri)
    return {k: np.vstack(parts) for k, parts in out.items()}


def self_hits(v, tri):
    # Ignore topological neighbours including coincident UV seam vertices.
    points, index = np.unique(np.round(v, 6), return_inverse=True, axis=0)
    local = index.flatten()[tri]
    b = BVHTree.FromPolygons(points.tolist(), local.tolist(), all_triangles=True)
    return sum(i < j and set(local[i]).isdisjoint(local[j]) for i, j in b.overlap(b))


def sample(path, pair, revised):
    parts, faces, tri, data = extract(pair)
    s = fresh(path)
    body = bpy.data.objects['MortarLeech']
    [rig] = [o for o in s.objects if o.type == 'ARMATURE']
    check(len(rig.data.bones) == 12 and rig.animation_data.action.name.startswith(CLIP), 'rig')
    check(len(body.data.materials) == 6 and len(body.data.vertices) == len(data['POSITION']), 'mesh')
    check(np.array_equal(np.array([tuple(t.vertices) for t in body.data.polygons]), tri), 'order')
    check(all(im.packed_file for im in bpy.data.images if im.type == 'IMAGE'), 'packed')
    base = np.concatenate([np.arange(r.start, r.stop) for k, r in parts.items()
                           if k.startswith(('Ground', 'Adhesion', 'Mineral'))])
    pads = [r for k, r in parts.items() if k.startswith('Adhesion')]
    check(len(base) == 6461 and len(pads) == 8, 'anchor')
    transforms = []
    pos = np.c_[data['POSITION'], np.ones(len(data['POSITION']))]
    for j in range(12):
        ids, slot = np.where((data['JOINTS_0'] == j) & (data['WEIGHTS_0'] > 0))
        transforms.append((ids, pos[ids], data['WEIGHTS_0'][ids, slot, None]))
    surfaces = groups(faces)
    moving = ['Hook1', 'Hook2', 'Hook3', BAND]
    # The swept sheath's distal half is identified by its UV rows. Cap UVs lie
    # completely on their respective side of this cut.
    if revised:
        p = pair[0]['meshes'][0]['primitives'][4]
        uv = arr(pair, p['attributes']['TEXCOORD_0'])
        offset = parts['Upper hook sheath 1'].start
    distal = {}
    for k in moving[:3]:
        t = surfaces[k]
        distal[k] = (t[np.max(uv[t-offset, 1], axis=1) <= .5] if revised else
                     np.vstack([faces['Upper hook '+label+' '+k[-1]] for label in ('crook', 'tip')]))
    active = {**surfaces, **{'Distal'+k: v for k, v in distal.items()}}
    lookup = {}
    for name, fs in active.items():
        ids, idx = np.unique(fs, return_inverse=True)
        lookup[name] = (ids, idx.reshape(-1, 3).tolist())
    drift = pad_error = residual = travel = 0.
    low, high, contacts, free_hits = [], [], [], []
    reversals = 0
    for frame, matrices in enumerate(authored(pair)):
        s.frame_set(frame)
        v = xyz(body.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        expected = np.zeros_like(v)
        for mat, (ids, points, weights) in zip(matrices, transforms, strict=True):
            expected[ids] += (points@mat.T)*weights
        error = np.linalg.norm(v-expected[:, [0, 2, 1]]*[1, -1, 1], axis=1)
        check(np.isfinite(v).all() and error.max() < 5e-6, 'skin')
        residual = max(residual, error.max())
        if not frame:
            start = v.copy()
            internal = {k: self_hits(v, surfaces[k]) for k in moving} if revised else {}
        soft = faces['Anchored soft column']
        normal = np.cross(v[soft[:, 1]]-v[soft[:, 0]], v[soft[:, 2]]-v[soft[:, 0]])
        if frame:
            reversals += int(np.sum((normal*prev).sum(1) <= 0))
        prev = normal
        low.append(v.min(0))
        high.append(v.max(0))
        travel = max(travel, np.linalg.norm((v-start)[parts['Filament point']].mean(0)))
        drift = max(drift, np.linalg.norm(v[base]-start[base], axis=1).max())
        pad_error = max(pad_error, max(abs(v[sl, 2].min()-.001) for sl in pads))
        boxes, cache = {}, {}
        for name, (ids, _) in lookup.items():
            vertices = v[ids]
            boxes[name] = vertices.min(0), vertices.max(0)
        def bvh(k):
            if k not in cache:
                ids, tris = lookup[k]
                cache[k] = BVHTree.FromPolygons(v[ids].tolist(), tris, all_triangles=True)
            return cache[k]
        def hits(k, j):
            a, b = boxes[k]
            c, d = boxes[j]
            return not ((b < c).any() or (d < a).any()) and bool(bvh(k).overlap(bvh(j)))
        found = set()
        for k in moving:
            for j in surfaces:
                if j == k or (j in moving and j < k):
                    continue
                if hits(k, j):
                    found.add(k+' / '+j)
                    if k in distal and hits('Distal'+k, j):
                        free_hits.append([frame, k, j])
        contacts.append(found)
    mm = lambda distance: round(float(distance)*1000, 6)
    return dict(sha256=sha256(path.read_bytes()).hexdigest(), frames=len(low), triangles=len(tri),
                vertices=len(v), images=len(pair[0]['images']), rest_m=bounds(start),
                sweep_m=bounds(np.vstack([low, high])), anchor_vertices=len(base), pads=len(pads),
                anchor_drift_mm=mm(drift), pad_error_mm=mm(pad_error), datum_mm=1,
                loop_mm=mm(np.linalg.norm(v-start, axis=1).max()), skin_error_mm=mm(residual),
                tip_travel_mm=mm(travel), column_flips=reversals, distal_hits=free_hits,
                rigid_self_hits=internal, contacts={k: sum(k in fs for fs in contacts)
                for k in sorted(set.union(*contacts))}), contacts


def contrast(src, shot):
    """Measure the displayed PNG, using geometry for the mask, never for color selection."""
    from mathutils import Vector
    parts, faces, tri, _ = extract(load(src))
    scene = fresh(src)
    scene.frame_set(65)
    v = xyz(bpy.data.objects['MortarLeech'].evaluated_get(bpy.context.evaluated_depsgraph_get()))
    tree = BVHTree.FromPolygons(v.tolist(), tri.tolist(), all_triangles=True)
    eye = Vector((0, -2.97, 1.56))
    basis = (Vector((0, -.055, 1.18))-eye).to_track_quat('-Z', 'Y').to_matrix()
    x, y, z = (Vector(col) for col in basis.transposed())
    q = parts[BAND]
    local = (v[q]-eye)@np.asarray(basis)
    cx, cy = np.rint([960, 540]-960*np.mean(local[:, :2]/local[:, 2:], axis=0)).astype(int)
    cols = np.arange(cx-65, cx+65)
    rows = np.arange(cy-65, cy+65)
    mask = np.zeros((len(rows), len(cols)), bool)
    for r, j in enumerate(rows):
        for c, i in enumerate(cols):
            ray = -z+y*((j+.5-540)/960)+x*((i+.5-960)/960)
            hit = tree.ray_cast(eye, ray)[2]
            mask[r, c] = hit is not None and q.start <= tri[hit, 0] < q.stop
    image = bpy.data.images.load(str(shot))
    check(tuple(image.size) == (1920, 1080), 'proof size')
    values = np.empty(1920*1080*4, dtype='f')
    image.pixels.foreach_get(values)
    rgb = values.reshape(1080, 1920, 4)[rows[:, None], cols, :3]
    luminance = rgb@[.2126, .7152, .0722]
    def expand(radius):
        return np.logical_or.reduce([np.roll(mask, (i, j), axis=(0, 1))
                                     for i in range(-radius, radius+1)
                                     for j in range(-radius, radius+1) if i*i+j*j <= radius**2])
    outer = expand(8) & ~expand(2)
    inner_y, outer_y = np.median(luminance[mask]), np.median(luminance[outer])
    return dict(png_sha256=sha256(shot.read_bytes()).hexdigest(), visible=int(mask.sum()),
                band_y=round(float(inner_y), 5), neighbourhood_y=round(float(outer_y), 5),
                absolute_delta_y=round(float(abs(inner_y-outer_y)), 5))


def arc(path):
    report = probe(path)
    rows = report['rows']
    return dict(samples=len(rows), occluded=report['zero'], min_pixels=min(r['pixels'] for r in rows),
                min_fraction=min(r['fraction'] for r in rows),
                frontal_px_60_to_70=[r['pixels'] for r in rows if r['angle'] == 0],
                min_px_by_azimuth=report['minimum_by_angle'])


if __name__ == '__main__':
    a, b, out, stills = [Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]]
    before, after = load(a, PIN), load(b)
    contract(before, after)
    result = dict(blender=bpy.app.version_string, ue_5_9_0='NON ESEGUITO', clip=CLIP, fps=24)
    result['before'], old = sample(a, before, False)
    result['after'], new = sample(b, after, True)
    added = [[i, sorted(y-x)] for i, (x, y) in enumerate(zip(old, new, strict=True)) if y-x]
    result['new_contact_frames'] = added
    print(json.dumps(result), flush=True)
    for k, src in [('before', a), ('after', b)]:
        result[k]['arc'] = arc(src)
        result[k]['frame65'] = contrast(src, stills/f'game_{k}.png')
        check(result[k]['frame65']['visible'] == result[k]['arc']['frontal_px_60_to_70'][5], 'mask')
    q = result['after']
    with out.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write('\n')
    check(not added and not q['distal_hits'] and not any(q['rigid_self_hits'].values()), 'contact')
    check(q['frames'] == 145 and q['rest_m'] == result['before']['rest_m'], 'rest scale')
    check(all(q['contacts'].get(f'Hook{i} / Upper hook hinge {i}') == 145 for i in (1, 2, 3)), 'seat')
    check(max(q['anchor_drift_mm'], q['pad_error_mm'], q['loop_mm']) < .001 and not q['column_flips'], 'motion')
    check(q['arc']['samples'] == 231 and q['arc']['min_pixels'] >= 100 and q['arc']['min_fraction'] >= .25, 'view')
    old_box, new_box = (np.array(result[k]['sweep_m']) for k in ('before', 'after'))
    check((new_box[0] >= old_box[0]-1e-6).all() and (new_box[1] <= old_box[1]+1e-6).all(), 'sweep')
    print('OK', q['arc'])
