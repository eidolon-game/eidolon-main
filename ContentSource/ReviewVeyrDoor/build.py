"""Derive a self-contained facade from the original, replacing only the door."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.dont_write_bytecode = True
from door import make_door, maps

ROOT = Path(__file__).resolve().parents[1]/'FirstDescent'
SOURCE = ROOT/'SM_Descent_Veyr.glb'
MASTER = '9adfd48bc9c9d177ce3eb99344ef1c937971c0ea62a3b382fa91abfbef5a7a89'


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
    assert indices.max() < 65536 and indices.max() < len(attributes[0])
    for key, array in zip(keys+[p['indices']], [*attributes, indices.reshape(-1, 1)]):
        acc = doc['accessors'][key]
        acc['count'] = len(array)
        if 'min' in acc:
            acc.update(min=array.min(0).tolist(), max=array.max(0).tolist())
        dtype = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[acc['componentType']]
        payload = array.astype(dtype)
        chunks[acc['bufferView']] = payload.tobytes()


def identify(faces, lo, hi):
    """Locate each solid from the house recipe, including the ashlar bevels."""
    mid = (lo+hi)/2
    x = np.arange(8)*.178-.623
    targets = [(a, (2.02+np.sqrt(.72**2-a*a))/2, .097) for a in x]
    for z in (.41, 1.66):
        targets += [(-.21, z, .205)] + [(-.62+i*.206, z, .241) for i in range(5)]
    targets += [(.463+.097*np.cos(t), 1.075+.097*np.sin(t), .252)
                for t in np.arange(12)*np.pi/6]
    targets.append((.463, 1.159, .22))
    ids = []
    for target in targets:
        found, = np.flatnonzero(np.linalg.norm(mid-target, axis=1) < 1.e-5)
        ids.append(int(found))
    assert len(set(ids)) == 33 and len(lo) == 239
    assert set(faces[2]) | set(faces[4]) == set(ids[8:])
    assert np.allclose((hi-lo)[ids[:8]][:, [0, 2]], (.171, .158))
    return ids


def atlas(doc, chunks):
    # Only these two sets are private to the door in the source mesh.
    for slot, expected, name, first in [(2, 'bronze', 'Fittings', 3), (4, 'iron', 'Oak', 9)]:
        m = doc['materials'][slot]
        assert m['name'] == 'Veyr '+expected
        m['name'] = 'Veyr door '+name
        pbr = m['pbrMetallicRoughness']
        pbr['baseColorFactor'] = [1., 1., 1., 1.]
        targets = (pbr['baseColorTexture'], m['normalTexture'], pbr['metallicRoughnessTexture'])
        for i, target, payload, label in zip(range(first, first+3), targets, maps(name),
                                              ('base', 'normal', 'rough-metal'), strict=True):
            tex = doc['textures'][target['index']]
            assert tex['source'] == i
            image = doc['images'][i]
            tex['name'] = image['name'] = 'VeyrDoor-'+name+'-'+label
            image['mimeType'] = 'image/jpeg' if label == 'base' else 'image/png'
            chunks[image['bufferView']] = payload


def generate(out):
    entry = json.loads((ROOT/'manifest.json').read_bytes())['meshes']['Veyr']
    assert sha256(SOURCE.read_bytes()).hexdigest() == entry['sha256'] == MASTER
    doc, chunks = read(SOURCE)
    records, faces, lo, hi = groups(doc, chunks)
    ids = identify(faces, lo, hi)
    replacement = make_door(lo[ids], hi[ids])
    for slot, ((a, idx), labels) in enumerate(zip(records, faces)):
        kept = idx[~np.isin(labels, ids)]
        if len(kept) == len(idx):
            continue
        if slot in replacement:
            assert not len(kept)
            install(doc, chunks, slot, *replacement[slot])
        else:
            assert slot in (0, 3, 6)
            used, remap = np.unique(kept, return_inverse=True)
            install(doc, chunks, slot, [v[used] for v in a], remap.reshape(-1, 3))
    atlas(doc, chunks)
    write(doc, chunks, out)


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
