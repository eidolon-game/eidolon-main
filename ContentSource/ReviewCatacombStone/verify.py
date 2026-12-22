"""Inspect the embedded data and compare the two GLBs in a clean Blender process."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

sys.dont_write_bytecode = True


def reimport(path):
    import bpy
    from render import imported
    bpy.ops.wm.read_factory_settings(use_empty=True)
    shell = imported(path)
    mesh = shell.data
    assert shell.name == 'SM_Descent_Catacombs'
    assert np.allclose(shell.matrix_world, np.eye(4))
    assert len(mesh.uv_layers) == 1 and len(mesh.materials) == 5
    points = np.empty(3*len(mesh.vertices), dtype=np.float32)
    mesh.vertices.foreach_get('co', points)
    points = points.reshape(-1, 3)
    triangles = np.empty(3*len(mesh.polygons), dtype=np.int32)
    assert len(mesh.loops) == len(triangles)
    mesh.loops.foreach_get('vertex_index', triangles)
    uv = np.empty(2*len(triangles), dtype=np.float32)
    mesh.uv_layers.active.data.foreach_get('uv', uv)
    uvs = uv.reshape(-1, 3, 2).astype(float)
    uvs[:, :, 1] = 1-uvs[:, :, 1]
    mat = np.empty(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get('material_index', mat)
    xyz = points[triangles].reshape(-1, 3, 3)
    area = np.linalg.norm(np.cross(xyz[:, 1]-xyz[:, 0], xyz[:, 2]-xyz[:, 0]), axis=1)/2
    # Two large triangles per slab. Bounding rectangles exclude all bevels.
    ids = np.flatnonzero((np.abs(xyz[:, :, 2]-.003).max(1) < .00001) & (area > .4))
    shelves = {}
    for k in ids:
        xy = xyz[k, :, :2].astype(float)
        center = (xy.min(0)+xy.max(0))/2
        key = tuple(np.floor(center).astype(int))
        transform = np.linalg.solve(np.c_[xy, np.ones(3)], uvs[k])
        if key in shelves:
            prev = shelves[key]
            assert prev[2] == int(mat[k]) and np.allclose(prev[3], transform, atol=1e-5)
        shelves[key] = [*map(int, key), int(mat[k]), transform.tolist()]
    assert len(ids) == 416 and len(shelves) == 208
    # Broad front faces flanking the original gate. Group by quarter-metre
    # horizontal centre and course, independent of stagger and small edge wear.
    walls, intervals = {}, {}
    front = ((np.abs(xyz[:, :, 1]+.14).max(1) < .015)
             & (np.ptp(xyz[:, :, 2], axis=1) > .30) & (np.ptp(xyz[:, :, 0], axis=1) > .4))
    for k in np.flatnonzero(front):
        xz = xyz[k][:, [0, 2]].astype(float)
        center = (xz.min(0)+xz.max(0))/2
        key = (round(float(center[0]*4)), int(center[1]/.375))
        transform = np.linalg.solve(np.c_[xz, np.ones(3)], uvs[k])
        if key in walls:
            prev = walls[key]
            assert prev[2] == int(mat[k]) and np.allclose(prev[3], transform, atol=1e-5)
        walls[key] = [*key, int(mat[k]), transform.tolist()]
        intervals.setdefault(key, []).extend(uvs[k, :, 1])
    # Two faces in adjacent courses overlap horizontally when their nominal
    # centres are separated by at most half a metre in this staggered bond.
    gaps = []
    for (a, row), va in intervals.items():
        for (b, level), vb in intervals.items():
            if level != row+1 or abs(a-b) > 2:
                continue
            ma, mb = (min(va)+max(va))*.5, (min(vb)+max(vb))*.5
            distance = abs((ma-mb+.5) % 1-.5)
            gaps.append(distance - (np.ptp(va)+np.ptp(vb))*.5)
    assert len(gaps) == 140
    local = dict(pairs=len(gaps), overlaps=sum(int(d <= 0) for d in gaps),
                 min_v_gap=round(float(min(gaps)), 6))
    assert front.sum() == 200 and len(walls) == 100
    imgs = sorted([[im.name, *im.size] for im in bpy.data.images if im.type == 'IMAGE'
                   and im.name.startswith(('stone-', 'bronze-'))])
    assert len(imgs) == 6
    return dict(node=shell.name, vertices=len(points), triangles=len(area),
                slots=[m.name for m in mesh.materials], images=imgs,
                bounds_m=np.stack([points.min(0), points.max(0)]).astype(float).round(6).tolist(),
                geometry_sha256=sha256(points.tobytes()+triangles.tobytes()+mat.tobytes()).hexdigest(),
                floor=list(shelves.values()), wall=list(walls.values()), adjacent_rows=local)


if '--' in sys.argv:
    import bpy
    sys.path.insert(0, str(Path(__file__).parent.resolve()))
    src, candidate, report = map(Path, sys.argv[sys.argv.index('--')+1:])
    report.write_text(json.dumps(dict(version=bpy.app.version_string,
                                      before=reimport(src), after=reimport(candidate))))


def inspect_glb(path):
    from PIL import Image
    from build import read, field
    doc, chunks = read(path)
    primitives = doc['meshes'][0]['primitives']
    geometry = sha256()
    triangle_count, vertex_count = 0, 0
    collapsed = 0
    for p in primitives:
        for k in ('POSITION', 'NORMAL', 'TANGENT'):
            geometry.update(field(doc, chunks, p['attributes'][k]).tobytes())
        idx = field(doc, chunks, p['indices'])
        geometry.update(idx.tobytes())
        triangle_count += idx.size//3
        uv = field(doc, chunks, p['attributes']['TEXCOORD_0']).astype(float)
        assert np.isfinite(uv).all()
        vertex_count += len(uv)
        abc = uv[idx.reshape(-1, 3)]
        determinant = np.linalg.det(abc[:, 1:]-abc[:, :1])
        collapsed += int((np.abs(determinant) < 1e-12).sum())
    assert not collapsed
    images, total, stone = [], 0, 0
    stone_maps = {}
    for im in doc['images']:
        data = chunks[im['bufferView']]
        x = Image.open(BytesIO(data))
        x.load()
        assert x.size == (512, 512)
        total += x.width*x.height
        if im['name'].startswith('stone-'):
            stone += len(data)
            pixels = np.asarray(x, dtype=float)
            # Compare absolute differences across each wrap with interior neighbours.
            ratios = []
            for axis in (0, 1):
                edge = pixels.take(0, axis=axis)-pixels.take(-1, axis=axis)
                mean_step = np.abs(np.diff(pixels, axis=axis)).mean()
                ratios.append(round(float(np.abs(edge).mean()/mean_step), 5))
            stats = dict(wrap_over_internal_yx=ratios)
            if im['name'].endswith('-normal'):
                err = np.abs(np.linalg.norm(pixels/127.5-1, axis=2)-1)
                assert err.max() < .008 and pixels[:, :, 2].min() > 127
                stats['max_normal_length_error'] = round(float(err.max()), 6)
            if im['name'].endswith('-roughness-metal'):
                assert (pixels[:, :, 2] == 0).all() and (pixels[:, :, 0] == 255).all()
                g = pixels[:, :, 1]
                stats.update(metal=0, roughness_8bit=[int(g.min()), int(g.max())])
            stone_maps[im['name']] = stats
        images.append(dict(name=im['name'], size=x.size, bytes=len(data),
                           sha256=sha256(data).hexdigest()))
    base = np.asarray(Image.open(BytesIO(chunks[doc['images'][0]['bufferView']])))/255.
    rgb = np.where(base <= .04045, base/12.92, ((base+.055)/1.055)**2.4)
    return doc, chunks, rgb, dict(sha256=sha256(path.read_bytes()).hexdigest(),
                                  bytes=path.stat().st_size, triangles=triangle_count,
                                  vertices_gltf=vertex_count, sections=len(primitives),
                                  materials=len(doc['materials']), embedded_texels=total,
                                  stone_bytes=stone, stone_maps=stone_maps, collapsed_uv=collapsed,
                                  geometry_sha256=geometry.hexdigest(), images=images)


def scope(a, b):
    from copy import deepcopy
    from build import field, TINTS
    src, dst = deepcopy(a[0]), deepcopy(b[0])
    allowed = {im['bufferView'] for im in src['images'][:3]}
    scales = []
    for i in TINTS:
        p = src['meshes'][0]['primitives'][i]
        key = p['attributes']['TEXCOORD_0']
        allowed.add(src['accessors'][key]['bufferView'])
        idx = field(src, a[1], p['indices']).reshape(-1, 3)
        uv = [field(rec[0], rec[1], key)[idx].astype(float) for rec in (a, b)]
        e, f = [v[:, 1:]-v[:, :1] for v in uv]
        assert (np.sign(np.linalg.det(e)) == np.sign(np.linalg.det(f))).all()
        scale = (e*f).sum((1, 2))/(e*e).sum((1, 2))
        assert np.max(np.abs(f-scale[:, None, None]*e)) < .000005
        scales.extend([float(scale.min()), float(scale.max())])
        for j in (src, dst):
            m = j['materials'][i]
            m['pbrMetallicRoughness'].pop('baseColorFactor')
            m['normalTexture'].pop('scale')
    changed = {i for i, (old, new) in enumerate(zip(a[1], b[1], strict=True)) if old != new}
    assert changed == allowed
    for j in (src, dst):
        j['buffers'][0].pop('byteLength')
        for view in j['bufferViews']:
            view.pop('byteOffset', None)
            view.pop('byteLength')
    assert src == dst
    assert min(scales) > 0
    return dict(changed_views=sorted(changed), min_scale=round(min(scales), 5),
                max_scale=round(max(scales), 5), changed_uv_handedness=0,
                unchanged_bronze=True, unchanged_layout=True)


def repetition(patches, record, wall=False):
    """Evaluate the surface colour at corresponding physical points in reimported UV0."""
    from scipy.ndimage import map_coordinates
    doc, _, base, _ = record
    half = .12 if wall else .42
    axis = np.linspace(-half, half, 96)
    grid = np.stack(np.meshgrid(axis, axis), axis=-1).reshape(-1, 2)
    data, values, materials = {}, {}, {}
    luma = {}
    for x, y, slot, affine in patches:
        center = (x*.25, (y+.5)*.375) if wall else (x+.5, y+.5)
        uv = np.c_[grid + center, np.ones(len(grid))] @ affine
        pbr = doc['materials'][slot]['pbrMetallicRoughness']
        tint = np.array(pbr['baseColorFactor'][:3])
        if slot not in luma:
            luma[slot] = base @ (tint * [.2126, .7152, .0722])
        image = luma[slot]
        light = map_coordinates(image, uv[:, ::-1].T*512-.5, order=1, mode='grid-wrap')
        key = (x, y)
        values[key], materials[key] = light.mean(), slot
        light -= values[key]
        data[key] = light/np.linalg.norm(light)

    pairs, same, adjacent = [], [], []
    for (x, y), patch in data.items():
        targets = [(x+16, y)] if wall else [(x+4, y), (x, y+4)]
        for other in targets:
            if other in data:
                corr = float(patch @ data[other])
                pairs.append(corr)
                if materials[x, y] == materials[other]:
                    same.append(corr)
        if wall:
            continue
        for other in ((x+1, y), (x, y+1)):
            if other in data:
                v, w = values[x, y], values[other]
                adjacent.append(abs(v-w)/(v+w))

    def summary(v):
        return dict(pairs=len(v), median=round(float(np.median(v)), 5),
                    p95=round(float(np.percentile(v, 95)), 5),
                    above_099=sum(t > .99 for t in v))

    if wall:
        return dict(blocks=len(data), patch_cm=24, grid=96, pearson_4m=summary(pairs),
                    same_slot_4m=summary(same))
    return dict(slabs=len(data), patch_cm=84, grid=96, pearson_4m=summary(pairs),
                same_slot_4m=summary(same), adjacent_pairs=len(adjacent),
                median_adjacent_michelson=round(float(np.median(adjacent)), 5),
                mean_reflectance=round(float(np.mean(list(values.values()))), 5))


def media(proof):
    from PIL import Image
    pairs = {}
    for view in ('encounter', 'floor', 'wall', 'detail'):
        w = 1600 if view == 'encounter' else 1440
        imgs = []
        for label in ('before', 'after'):
            with Image.open(proof/f'{view}_{label}.png') as img:
                assert img.size == (w, w*9//16) and img.mode == 'RGB'
                imgs.append(np.asarray(img, dtype=np.int16))
        err = np.abs(imgs[0]-imgs[1])
        assert np.any(err)
        pairs[view] = dict(width=w, height=w*9//16, mean_abs_srgb_8bit=round(float(err.mean()), 2))
    clip, = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-count_frames', '-show_entries',
        'stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration',
        '-of', 'json', str(proof/'approach.mp4')]))['streams']
    assert (clip['codec_name'], clip['width'], clip['height']) == ('h264', 1280, 444)
    assert int(clip['nb_read_frames']) == 48 and clip['avg_frame_rate'] == '24/1'
    return dict(pairs=pairs, clip=clip)


def report(candidate, out, proof=None):
    from build import SOURCE, MASTER, ROOT, components
    manifest = json.loads((ROOT/'manifest.json').read_bytes())['meshes']
    context = {}
    for name in ('Catacombs', 'Grate', 'Crawler'):
        file = ROOT/manifest[name]['file']
        context[file.name] = sha256(file.read_bytes()).hexdigest()
        assert context[file.name] == manifest[name]['sha256']
    assert context[SOURCE.name] == MASTER
    before, after = [inspect_glb(f) for f in (SOURCE, candidate)]
    changes = scope(before, after)
    changes['position_components'] = components(before[0], before[1])[1]
    with tempfile.TemporaryDirectory() as tmp:
        dump = Path(tmp)/'reimport.json'
        subprocess.run(['blender', '-b', '--factory-startup', '--disable-autoexec', '-t', '4',
                        '--python-exit-code', '1', '-P', str(Path(__file__).resolve()), '--',
                        str(SOURCE), str(candidate), str(dump)], check=True)
        readback = json.loads(dump.read_bytes())
    base, study = readback['before'], readback['after']
    floor0, floor1 = base.pop('floor'), study.pop('floor')
    wall0, wall1 = base.pop('wall'), study.pop('wall')
    assert [r[:3] for r in wall0] == [r[:3] for r in wall1]
    adjacent = dict(before=base.pop('adjacent_rows'), after=study.pop('adjacent_rows'))
    assert adjacent['after']['overlaps'] == 0
    assert base == study
    assert [r[:3] for r in floor0] == [r[:3] for r in floor1]
    keys = ('bytes', 'stone_bytes', 'triangles', 'vertices_gltf', 'sections',
            'materials', 'embedded_texels')
    a, b = before[3], after[3]
    assert a['geometry_sha256'] == b['geometry_sha256']
    assert a['triangles'] == base['triangles'] == manifest['Catacombs']['triangles']
    assert a['vertices_gltf'] == base['vertices']
    assert all(a[k] == b[k] for k in keys[2:])
    result = dict(context_sha256=context, blender=readback['version'],
                  reimport_common=base, scope=changes,
                  before=a, after=b, delta={k: b[k]-a[k] for k in keys},
                  floor=dict(before=repetition(floor0, before), after=repetition(floor1, after),
                             new_maps_old_uv_control=repetition(floor0, after)),
                  adjacent_rows=adjacent,
                  wall=dict(before=repetition(wall0, before, True), after=repetition(wall1, after, True),
                            new_maps_old_uv_control=repetition(wall0, after, True)),
                  unreal='NON ESEGUITO', game='NON ESEGUITO')
    if proof is not None:
        result['media'] = media(proof)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__' and '--' not in sys.argv:
    report(*map(Path, sys.argv[1:]))
