"""Reopen GLBs without sharing data, inspect geometry, bound rotation and measure stills."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import GRIP, SHOTS, motion

SOURCE = '30bb84e7ba8c8fd640952e9d39c19cbc33a4c5479478943721146588945e4e4e'
LANDMARKS = ('Grip core', 'Upper ferrule', 'Lower ferrule', 'Centered crossguard', 'Wheel pommel')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inspect_glb(path):
    data = path.read_bytes()
    magic, version, length, size, kind = struct.unpack_from('<4sIII4s', data)
    assert (magic, version, length, kind) == (b'glTF', 2, len(data), b'JSON')
    model = json.loads(data[20:20+size])
    assert len(model['buffers']) == 1 and 'uri' not in model['buffers'][0]
    assert not any(model.get(k) for k in ('skins', 'animations', 'cameras'))
    assert len(model['nodes']) == len(model['meshes'])
    prims = [p for m in model['meshes'] for p in m['primitives']]
    for p in prims:
        assert set(p['attributes']) >= {'TEXCOORD_0', 'NORMAL', 'POSITION', 'TANGENT'}
    images = {}
    for i, img in enumerate(model['images']):
        assert 'uri' not in img and img['mimeType'] == 'image/png'
        view = model['bufferViews'][img['bufferView']]
        off = 28 + size + view.get('byteOffset', 0)
        png = data[off:off+view['byteLength']]
        assert png[:8] == b'\x89PNG\r\n\x1a\n'
        images[i] = {'sha256': digest(png), 'size_px': struct.unpack_from('>II', png, 16)}
    maps = {}
    for mat in model['materials']:
        pbr = mat['pbrMetallicRoughness']
        refs = [pbr['baseColorTexture'], mat['normalTexture'], pbr['metallicRoughnessTexture']]
        maps[mat['name']] = [images[model['textures'][r['index']]['source']] for r in refs]
    assert len(maps) == 4 and len(images) == 12
    colors = [node['name'] for node in model['nodes']
              if any('COLOR_0' in prim['attributes'] for prim in model['meshes'][node['mesh']]['primitives'])]
    assert all(s.get('wrapS', 10497) == s.get('wrapT', 10497) == 10497 for s in model.get('samplers', []))
    return {'color0_nodes': colors, 'sha256': digest(data), 'bytes': length, 'mesh_count': len(model['meshes']),
            'primitives_with_tangents': len(prims), 'maps_base_normal_mr': maps}


def area_stats(parts):
    """Jacobian of 3D → UV measured on each triangle in its local orthonormal plane."""
    xyz = np.concatenate([p[0] for p in parts])
    uv = np.concatenate([p[1] for p in parts])
    a, b = xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0]
    length = np.linalg.norm(a, axis=1)
    double = np.linalg.norm(np.cross(a, b), axis=1)
    assert double.min() > 1e-14
    tx = np.sum(a*b, axis=1)/length
    jac = np.stack(((uv[:, 1]-uv[:, 0])/length[:, None],
                    (uv[:, 2]-uv[:, 0]) / (double/length)[:, None]), axis=1)
    jac[:, 1] -= jac[:, 0]*(tx*length/double)[:, None]
    sv = np.linalg.svd(jac, compute_uv=False)
    assert sv.min() > 1e-9
    scale = np.sqrt(sv[:, 0]*sv[:, 1])
    stretch = sv[:, 0]/sv[:, 1]
    lo, hi = np.percentile(scale, (5, 95))
    return {'triangles': len(xyz), 'uv_collapsed': 0, 'stretch_gt8': int(sum(stretch > 8)),
            'stretch_max': round(float(stretch.max()), 4),
            'uv_density_p95_over_p05': round(float(hi/lo), 4)}


def measure_motion(objects):
    markers = {name: (objects[name], Vector((0, 0, 0))) for name in LANDMARKS}
    blade = objects['Blade']
    markers['tip'] = blade, max((v.co.copy() for v in blade.data.vertices), key=lambda v: v.z)
    rest = {name: obj.matrix_world.copy() for name, (obj, _) in markers.items()}
    offsets = {key: rest[key] @ point - GRIP for key, (_, point) in markers.items()}
    drift = travel = closure = 0.
    for i in range(49):
        rigid = motion(i / 48)
        for key, (obj, _) in markers.items():
            obj.matrix_world = rigid @ rest[key]
        bpy.context.view_layer.update()
        for key, (obj, point) in markers.items():
            world = obj.matrix_world @ point
            drift = max(drift, (rigid.inverted() @ world - GRIP - offsets[key]).length)
            delta = (world - motion(0) @ (GRIP + offsets[key])).length
            if key == 'tip':
                travel = max(travel, delta)
            if i == 48:
                closure = max(closure, delta)
    assert drift < 1e-6 and closure < 1e-6
    return {'samples_including_endpoint': 49, 'max_marker_drift_mm': round(drift*1000, 6),
            'max_closure_error_mm': round(closure*1000, 6), 'max_tip_offset_mm': round(travel*1000, 5)}


def inspect(path):
    info = inspect_glb(path)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    bpy.context.view_layer.update()
    objects = bpy.context.scene.objects
    assert len(objects) == info['mesh_count'] and len(bpy.data.images) >= 12
    trees, parts, coords, self_hits = {}, [], [], {}
    info['retained_points'] = {}
    for obj in objects:
        mesh = obj.data
        assert obj.type == 'MESH' and not obj.name.startswith('UCX_')
        world = [tuple(obj.matrix_world @ v.co) for v in mesh.vertices]
        coords.extend(world)
        faces = [tuple(face.vertices) for face in mesh.polygons]
        bvh = BVHTree.FromPolygons(world, faces, all_triangles=True)
        trees[obj.name] = bvh
        xyz = np.array(world)[np.array(faces)]
        uv = np.array([item.uv[:] for item in mesh.uv_layers.active.data]).reshape(-1, 3, 2)
        assert np.isfinite(xyz).all() and np.isfinite(uv).all()
        parts.append((xyz, uv))
        # glTF splits vertices along UV and normal seams. Ignore concurrent corners.
        hits = sum(1 for i, j in bvh.overlap(bvh) if i < j and
                   set(world[k] for k in faces[i]).isdisjoint(world[k] for k in faces[j]))
        if hits:
            self_hits[obj.name] = hits
        if obj.name.startswith(('Guard pin', 'Peened tang')):
            info['retained_points'][obj.name] = digest(np.array(sorted(set(world)), dtype='<f4').tobytes())
        if obj.name == 'Blade':
            # Verify that a common pixel mask is legitimate even after UV seam splits.
            patches = sorted((mesh.materials[f.material_index].name, sorted(world[i] for i in f.vertices))
                             for f in mesh.polygons)
            info['blade_material_faces_sha256'] = digest(json.dumps(patches).encode())
            info['blade'] = area_stats([(xyz, uv)])
            points = np.array(sorted(set(world)), dtype='<f4')
            info['blade_points_sha256'] = digest(points.tobytes())
    contacts = [[a, b] for a in sorted(trees) for b in sorted(trees)
                if a < b and trees[a].overlap(trees[b])]
    assert np.allclose(objects['Blade'].matrix_world, np.eye(4))
    info.update(area_stats(parts))
    info['bounds_mm'] = (np.array([np.min(coords, axis=0), np.max(coords, axis=0)])*1000).round(5).tolist()
    info['origins_mm'] = {name: (np.array(objects[name].matrix_world.translation)*1000).round(5).tolist()
                          for name in LANDMARKS}
    info['bvh_contacts'] = contacts
    points = {}
    for key in ('Lower ferrule', 'Upper ferrule'):
        for other in (('Grip core', 'Wheel pommel') if key == 'Lower ferrule' else
                      ('Grip core', 'Centered crossguard')):
            obj = objects[key]
            gap = min(trees[other].find_nearest(obj.matrix_world @ v.co)[3] for v in obj.data.vertices)
            points[key+' to '+other] = round(gap*1000, 5)
    info['ferrule_vertex_to_surface_min_mm'] = points
    info['groups_connected_by_bvh'] = groups = []
    remaining = set(trees)
    while remaining:
        group = {min(remaining)}
        while True:
            expanded = group.union(*(set(pair) for pair in contacts if group.intersection(pair)))
            if group == expanded:
                break
            group = expanded
        remaining -= group
        groups.append(sorted(group))
    info['self_crossings'] = self_hits
    info['motion'] = measure_motion(objects)
    return info


def blade_pixels(i, obj):
    """Sample pixel centres of the mid-blade inside the native game crop."""
    distance, z, lens, width, _ = SHOTS['game']
    focal = lens*width/36
    camera = motion(0) @ Vector((0, 0, z)) + Vector((0, -distance, 0))
    transform = motion(i / 48)
    world = [transform @ v.co for v in obj.data.vertices]
    faces = [tuple(f.vertices) for f in obj.data.polygons]
    tree = BVHTree.FromPolygons(world, faces, all_triangles=True)
    y0 = (transform @ Vector((0, 0, .165))) - camera
    y1 = (transform @ Vector((0, 0, .78))) - camera
    px0, py0 = focal*y0.x/y0.y, focal*y0.z/y0.y
    px1, py1 = focal*y1.x/y1.y, focal*y1.z/y1.y
    pixels = {'sword_forged_steel': [], 'sword_honed_edge': []}
    # A strip wider than both edges. Endpoints omit guard and tip.
    for y in range(int(py0)+1, int(py1)):
        mid = int(px0 + (px1-px0)*(y+.5-py0)/(py1-py0))
        for x in range(mid-18, mid+19):
            _, _, index, _ = tree.ray_cast(camera, Vector((x+.5, focal, y+.5)))
            if index is not None:
                mat = obj.data.materials[obj.data.polygons[index].material_index].name
                pixels[mat].append((269-y, 300+x))
    return [np.array(x).T for x in pixels.values()]


def brightness(image, masks):
    values = []
    for y, x in masks:
        rgb = image[y, x, :3]
        values.append(float(np.median(rgb @ np.array([.2126, .7152, .0722]))))
    return [round(k, 5) for k in (*values, abs(values[0]-values[1]))]


def visual(proof, obj):
    masks = [blade_pixels(i, obj) for i in range(48)]
    data = {}
    for label in ('before', 'after'):
        path = proof/f'game_{label}.png'
        img = bpy.data.images.load(str(path.resolve()))
        assert tuple(img.size) == (1920, 1080)
        rgba = np.empty(1920*1080*4, np.float32)
        img.pixels.foreach_get(rgba)
        crop = rgba.reshape(1080, 1920, 4)[::-1][270:810, 660:1260]
        data[label] = {'still_linear_body_edge_abs_delta': brightness(crop, masks[0])}
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(proof/'game.mp4'),
                                   '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
    rgb = np.frombuffer(raw, np.uint8).reshape(48, 624, 1200, 3)
    for label, x in [('before', 0), ('after', 600)]:
        delta = [brightness(frame[50:590, x:x+600]/255, mask)[2] for frame, mask in zip(rgb, masks)]
        data[label].update({'movie_abs_delta_encoded': delta,
                            'movie_median': round(float(np.median(delta)), 5),
                            'movie_min': min(delta)})
    lo, hi = [data[label]['movie_abs_delta_encoded'] for label in ('before', 'after')]
    data['larger_delta_frames'] = sum(a > b for a, b in zip(hi, lo))
    data['min_body_edge_pixels'] = [min(m[j].shape[1] for m in masks) for j in (0, 1)]
    return data


def main():
    source, dest, proof, output = [Path(p) for p in sys.argv[sys.argv.index('--')+1:]]
    assert digest(source.read_bytes()) == SOURCE
    before = inspect(source)
    assert before['sha256'] == SOURCE
    after = inspect(dest)
    for key in ('blade_points_sha256', 'blade_material_faces_sha256', 'retained_points', 'origins_mm'):
        assert before[key] == after[key]
    assert set(before['maps_base_normal_mr']) == set(after['maps_base_normal_mr'])
    assert sorted(after['color0_nodes']) == sorted(LANDMARKS)
    assert np.allclose(before['bounds_mm'], after['bounds_mm'], rtol=0, atol=.001)
    assert not after['self_crossings'] and len(after['groups_connected_by_bvh']) == 1
    assert not after['stretch_gt8'] and after['uv_density_p95_over_p05'] < 4
    expected = [('Blade', 'Centered crossguard'), ('Centered crossguard', 'Upper ferrule'),
                ('Grip core', 'Upper ferrule'), ('Grip core', 'Lower ferrule'),
                ('Lower ferrule', 'Wheel pommel')]
    expected.extend(('Centered crossguard', n) for n in bpy.context.scene.objects.keys()
                    if n.startswith('Guard pin'))
    expected.extend((n, 'Wheel pommel') for n in bpy.context.scene.objects.keys()
                    if n.startswith('Peened tang'))
    assert len(expected) == 11 and sorted(expected) == [tuple(p) for p in after['bvh_contacts']]
    report = {'blender': bpy.app.version_string, 'ue_5_9_0': 'NON ESEGUITO',
              'before': before, 'after': after, 'game': visual(proof, bpy.context.scene.objects['Blade'])}
    assert report['game']['after']['movie_median'] > report['game']['before']['movie_median']
    assert report['game']['after']['movie_min'] > report['game']['before']['movie_min']
    with output.open('x', encoding='utf-8') as file:
        json.dump(report, file, indent=2)
        file.write('\n')


if __name__ == '__main__':
    main()
