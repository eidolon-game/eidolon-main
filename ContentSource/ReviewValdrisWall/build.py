"""Standalone First Descent courtyard. Replace the perimeter only."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.dont_write_bytecode = True
from wall import make_wall, maps

ROOT = Path(__file__).resolve().parents[1]/'FirstDescent'
SOURCE = ROOT/'SM_Descent_Court.glb'
MASTER = 'c0995c39a53f472b3c8cde27809234e4ab7dbe1f3aeb2a979d3ba313db92bc68'


def read(path):
    blob = path.read_bytes()
    assert struct.unpack_from('<4sII', blob) == (b'glTF', 2, len(blob))
    n, tag = struct.unpack_from('<I4s', blob, 12)
    assert tag == b'JSON' and blob[24+n:28+n] == b'BIN\0'
    doc = json.loads(blob[20:20+n])
    data = blob[28+n:]
    assert doc['buffers'][0]['byteLength'] <= len(data)
    def extract(view):
        offset = view.get('byteOffset', 0)
        return bytearray(data[offset:offset+view['byteLength']])
    return doc, [extract(v) for v in doc['bufferViews']]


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


def field(doc, chunks, key):
    a = doc['accessors'][key]
    view = doc['bufferViews'][a['bufferView']]
    assert not a.get('byteOffset') and 'byteStride' not in view
    dtype = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]
    return np.frombuffer(chunks[a['bufferView']], dtype).reshape(a['count'], -1)


def arrays(doc, chunks, slot):
    p = doc['meshes'][0]['primitives'][slot]
    assert p['material'] == slot and len(p['attributes']) == 4
    attrs = [field(doc, chunks, p['attributes'][k]) for k in
             ('POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT')]
    return attrs, field(doc, chunks, p['indices']).reshape(-1, 3)


def groups(doc, chunks):
    # Split at real boundaries, welding positions only in this lookup table.
    records = [arrays(doc, chunks, i) for i in range(len(doc['materials']))]
    xyz = [a[0] for a, _ in records]
    pos, index = np.unique(np.concatenate(xyz), axis=0, return_inverse=True)
    offsets = np.cumsum([0]+list(map(len, xyz)))
    triangles = np.concatenate([f.astype(int)+offsets[i] for i, (_, f) in enumerate(records)])
    f = index.reshape(-1)[triangles]
    edges = (f.ravel(), np.roll(f, 1, axis=1).ravel())
    graph = coo_matrix((np.ones(f.size), edges), shape=(len(pos), len(pos)))
    n, labels = connected_components(graph, directed=False)
    lo = np.full((n, 3), np.inf)
    hi = -lo
    np.minimum.at(lo, labels, pos)
    np.maximum.at(hi, labels, pos)
    faces = np.split(labels[f[:, 0]], np.cumsum([len(f) for _, f in records])[:-1])
    return records, faces, lo, hi


def install(doc, chunks, slot, attributes, indices):
    p = doc['meshes'][0]['primitives'][slot]
    keys = [p['attributes'][k] for k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT')]
    assert indices.max() < len(attributes[0])
    for key, array in zip(keys+[p['indices']], [*attributes, indices.reshape(-1, 1)]):
        acc = doc['accessors'][key]
        acc['count'] = len(array)
        if 'min' in acc:
            acc.update(min=array.min(0).tolist(), max=array.max(0).tolist())
        dtype = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[acc['componentType']]
        payload = array.astype(dtype)
        chunks[acc['bufferView']] = payload.tobytes()


def perimeter(lo, hi):
    # Identify the 260 units by dimensions and centres from valdris_court.py.
    ids = []
    mid = .5*(lo+hi)
    for side in (-1,1):
        for count, span, edge, reverse in [(30,1.2,13,False),(22,26/22,18,True)]:
            for i in range(count):
                a = (i-(count-1)/2)*span
                stack = [(3.78,.44,7.56), (7.67,.56,.22)]
                if not i % 2:
                    stack.append((8.22,.46,.87))
                for h, width, rise in stack:
                    goal = (a,h,-side*edge) if reverse else (side*edge,h,-a)
                    index, = np.flatnonzero(np.linalg.norm(mid-goal, axis=1) < 1.e-5)
                    extent = (hi-lo)[index]
                    assert np.allclose(extent[[2 if reverse else 0,1]], (width, rise))
                    ids.append(index)
    assert len(set(ids)) == 260 and len(mid) == 1016
    return ids


def append_wall(doc, chunks, fields, triangles):
    def add(data, target=None):
        index = len(chunks)
        view = dict(buffer=0)
        if target:
            view['target'] = target
        doc['bufferViews'].append(view)
        chunks.append(data)
        return index

    attrs = {}
    for name, field, fmt in zip(['POSITION','NORMAL','TEXCOORD_0','TANGENT'], fields,
                                ['VEC3','VEC3','VEC2','VEC4'], strict=True):
        acc = dict(bufferView=add(field.astype('<f4').tobytes(),34962),
                   type=fmt, componentType=5126, count=len(field))
        if name == 'POSITION':
            acc.update(min=field.min(0).tolist(), max=field.max(0).tolist())
        attrs[name] = len(doc['accessors'])
        doc['accessors'].append(acc)
    assert triangles.max() < len(fields[0]) < 65536
    doc['meshes'][0]['primitives'].append(dict(attributes=attrs,
                                               indices=len(doc['accessors']), material=3))
    doc['accessors'].append(dict(bufferView=add(triangles.astype('<u2').tobytes(),34963),
                                 type='SCALAR', componentType=5123, count=triangles.size))
    assert len(doc['materials']) == len(doc['textures']) == len(doc['images']) == 3
    doc['materials'].append(dict(name='Court09 curtain wall', doubleSided=False,
        pbrMetallicRoughness=dict(baseColorTexture=dict(index=3),
                                  metallicRoughnessTexture=dict(index=5)),
        normalTexture=dict(index=4, scale=.90)))
    for label, data in zip(('color','normal','rough-metal'), maps(), strict=True):
        name = 'Court09-wall-'+label
        doc['textures'].append(dict(name=name, source=len(doc['images'])))
        mime = 'image/jpeg' if label == 'color' else 'image/png'
        doc['images'].append(dict(name=name, mimeType=mime, bufferView=add(data)))


def generate(out):
    entry = json.loads((ROOT/'manifest.json').read_bytes())['meshes']['Court']
    assert sha256(SOURCE.read_bytes()).hexdigest() == entry['sha256'] == MASTER
    doc, chunks = read(SOURCE)
    records, faces, lo, hi = groups(doc, chunks)
    ids = perimeter(lo, hi)
    for slot, ((attrs, idx), labels) in enumerate(zip(records, faces)):
        kept = idx[~np.isin(labels, ids)]
        if len(kept) == len(idx):
            continue
        used, remap = np.unique(kept, return_inverse=True)
        install(doc, chunks, slot, [v[used] for v in attrs], remap.reshape(-1, 3))
    append_wall(doc, chunks, *make_wall(lo[ids], hi[ids]))
    write(doc, chunks, out)


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
