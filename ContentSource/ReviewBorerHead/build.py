"""Derive one rigid head from the pivot-local MineBorer GLB. All lengths in metres."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

import numpy as np

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parents[1]/'MineBorer'
SOURCE = BASE/'SM_MineBorer_Head.glb'
MASTER = '7508c966c9999ff7764d917055f7f49a71d1fec3a5cbdbb02294ba9390c848d7'
FIELDS = ('POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT')


def read(path):
    blob = path.read_bytes()
    assert struct.unpack_from('<4sII', blob) == (b'glTF', 2, len(blob))
    n, tag = struct.unpack_from('<I4s', blob, 12)
    assert tag == b'JSON' and blob[24+n:28+n] == b'BIN\0'
    doc = json.loads(blob[20:20+n])
    data = blob[28+n:]
    def chunk(view):
        start = view.get('byteOffset', 0)
        return data[start:start+view['byteLength']]
    return doc, [chunk(v) for v in doc['bufferViews']]


def write(doc, chunks, path):
    data = bytearray()
    for view, payload in zip(doc['bufferViews'], chunks, strict=True):
        data.extend(b'\0'*(-len(data) % 4))
        view.update(byteOffset=len(data), byteLength=len(payload))
        data.extend(payload)
    doc['buffers'][0]['byteLength'] = len(data)
    data.extend(b'\0'*(-len(data) % 4))
    header = json.dumps(doc, separators=(',', ':')).encode()
    header += b' '*(-len(header) % 4)
    head = struct.pack('<4sIII4s', b'glTF', 2, 28+len(header)+len(data), len(header), b'JSON')
    with path.open('xb') as target:
        target.write(head + header + struct.pack('<I4s', len(data), b'BIN\0') + data)


def keys(doc, i):
    p = doc['meshes'][0]['primitives'][i]
    assert p['material'] == i
    return [p['attributes'][k] for k in FIELDS]+[p['indices']]


def slot(doc, parts, i):
    def field(key):
        a = doc['accessors'][key]
        view = doc['bufferViews'][a['bufferView']]
        assert not a.get('byteOffset') and 'byteStride' not in view
        dt = {5126: '<f4', 5123: '<u2'}[a['componentType']]
        return np.frombuffer(parts[a['bufferView']], dtype=dt).reshape(a['count'], -1)
    p, n, uv, t, f = map(field, keys(doc, i))
    return p, n, uv, t, f.reshape(-1, 3)


def install(doc, parts, i, fields):
    for key, array in zip(keys(doc, i), fields, strict=True):
        a = doc['accessors'][key]
        if a['type'] == 'SCALAR':
            assert array.max() < 65536
            array = array.reshape(-1, 1)
        arr = array.astype('<u2' if a['componentType'] == 5123 else '<f4')
        a['count'] = len(arr)
        if 'min' in a:
            a.update(min=arr.min(0).tolist(), max=arr.max(0).tolist())
        parts[a['bufferView']] = arr.tobytes()


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def tangent(n, axis, bit):
    t = unit(axis-n*(n*axis).sum(1)[:, None])
    sign = np.where((np.cross(n, t)*bit).sum(1) >= 0, 1, -1)
    return np.c_[t, sign]


# z forward, lateral centre, height, horizontal and vertical radii. The flared
# brow keys into the wedge. A thinner folded cheek returns under each recess.
BROW = [
    (.545, .505, .017, .034, .028), (.635, .59, -.021, .113, .082),
    (.719, .624, -.057, .137, .096), (.794, .652, -.086, .139, .091),
    (.859, .683, -.112, .116, .083), (.934, .707, -.139, .098, .08),
    (1.01, .715, -.169, .094, .075), (1.079, .710, -.19, .096, .06),
    (1.139, .687, -.211, .098, .05), (1.207, .639, -.237, .10, .053),
    (1.29, .544, -.268, .083, .044), (1.375, .411, -.302, .047, .026)]
CHEEK = [
    (.665, .539, -.22, .065, .061), (.767, .611, -.247, .128, .086),
    (.868, .656, -.287, .123, .082), (.963, .687, -.312, .102, .069),
    (1.04, .701, -.337, .097, .054), (1.101, .7, -.345, .093, .055),
    (1.158, .669, -.354, .101, .06), (1.248, .587, -.372, .094, .05),
    (1.332, .503, -.38, .063, .039), (1.405, .405, -.385, .043, .021)]


def scales(rows, side):
    # Keep UVs continuous around the visible lip, split on the inner return.
    profile = np.array([(-1, 0), (-.75, -.7), (-.11, -.94), (.42, -1),
                        (.88, -.84), (1, -.54), (.966, -.27), (.86, -.12),
                        (.804, .31), (.58, .65), (.13, 1), (-.61, .84)])
    points, tex, faces = [], [], []
    width = len(profile)
    for j, (z, x, y, rx, ry) in enumerate(rows):
        v = j/(len(rows)-1)
        for k, (a, b) in enumerate(profile):
            off = .0035*np.sin(2.86*j+.82*k+side)
            points.append((side*(x+a*rx+off), y+b*ry+off, z))
            tex.append((.696+k*.012, .24+v*.48))
    for j in range(1, len(rows)):
        for k in range(width):
            a = width*(j-1)+k
            b = width*(j-1)+(k+1)%width
            faces.extend([(a, b, a+width), (a+width, b, b+width)])
    last = (len(rows)-1)*width
    for k in range(2, width):
        faces.extend([(0, k, k-1), (last, last+k-1, last+k)])
    p, uv, f = map(np.array, (points, tex, faces))
    if side < 0:
        f = f[:, ::-1]
    return p, uv, f


def add_pair(fields, rows):
    p, n, uv, t, f = fields
    f = f.astype(int)
    for side in (-1, 1):
        xyz, coords, faces = scales(rows, side)
        a, b, c = xyz[faces].transpose(1, 0, 2)
        face_normals = unit(np.cross(b-a, c-a))
        normals = np.zeros_like(xyz)
        for k in range(3):
            np.add.at(normals, faces[:, k], face_normals)
        normals = unit(normals)
        wrap = xyz.reshape(len(rows), -1, 3)
        across = (np.roll(wrap, -1, 1)-np.roll(wrap, 1, 1)).reshape(-1, 3)
        along = np.gradient(wrap, axis=0).reshape(-1, 3)
        tan = tangent(normals, across, along)
        # Caps use a separate planar chart and hard normals. Duplicate the
        # hidden seam so no longitudinal UV triangle crosses the entire strip.
        width = wrap.shape[1]
        side_faces = 2*width*(len(rows)-1)
        start = len(xyz)
        for j in range(len(rows)-1):
            end = faces[2*((j+1)*width-1):2*(j+1)*width]
            for r in (j,j+1):
                end[end == width*r] = start+r
        idx = np.arange(0, start, width)
        xyz = np.vstack([xyz, xyz[idx]])
        normals = np.vstack([normals, normals[idx]])
        tan = np.vstack([tan, tan[idx]])
        coords = np.vstack([coords, coords[idx]+[width*.012,0]])
        for cap in (0, 1):
            first = cap*(start-width)
            ring = wrap[-1 if cap else 0]
            face = faces[side_faces+cap::2]
            face += len(xyz)-first
            xyz = np.vstack([xyz,ring])
            chart = (ring[:,:2]-ring[:,:2].mean(0))*.39+[.766,.31]
            coords = np.vstack([coords,chart])
            normals = np.vstack([normals,np.tile([0,0,2*cap-1],(width,1))])
            tan = np.vstack([tan,np.tile([1,0,0,2*cap-1],(width,1))])
        f = np.vstack([f, faces+len(p)])
        p, n, uv, t = [np.vstack(pair) for pair in zip((p, n, uv, t),
                                                       (xyz, normals, coords, tan))]
    return p, n, uv, t, f


def generate(dest):
    from relief import mineral, pigment
    original = json.loads((BASE/'manifest.json').read_bytes())
    head, = [p for p in original['parts'] if p['name'] == 'Head']
    assert sha256(SOURCE.read_bytes()).hexdigest() == head['sha256'] == MASTER
    doc, parts = read(SOURCE)
    for i, rows in ((2, CHEEK), (4, BROW)):
        install(doc, parts, i, add_pair(slot(doc, parts, i), rows))
    for index, keel in ((6, False), (9, True)):
        for j, image in enumerate(mineral(keel)):
            item = doc['images'][index+j]
            parts[item['bufferView']] = image
            item['name'] += ' R07'
            if j == 1:
                item['mimeType'] = 'image/jpeg'
    # Project pigment over the existing narrow optical tissue. No extra glow.
    p, n, uv, t, f = slot(doc, parts, 3)
    uv = np.stack([.5+4*(p[:, 2]-1.1), .5-7*(p[:, 1]+.268)], axis=1)
    assert uv.min() > 0 and uv.max() < 1
    t = tangent(n, np.array([0., 0., 1.]), np.array([0., -1., 0.]))
    install(doc, parts, 3, (p, n, uv, t, f))
    material = doc['materials'][3]['pbrMetallicRoughness']
    material.update(baseColorFactor=[1., 1., 1., 1.], roughnessFactor=.243,
                    baseColorTexture=dict(index=len(doc['textures'])))
    doc['textures'].append(dict(sampler=0, source=len(doc['images'])))
    doc['images'].append(dict(bufferView=len(parts), mimeType='image/png', name='Amber R07'))
    doc['bufferViews'].append(dict(buffer=0))
    parts.append(pigment())
    write(doc, parts, dest)


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
