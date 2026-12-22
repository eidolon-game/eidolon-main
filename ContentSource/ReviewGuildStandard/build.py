"""Bake a pair of identical guild standards into a standalone copy of Hall."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.dont_write_bytecode = True
from standard import make_standard, maps

ROOT = Path(__file__).resolve().parents[1]/'FirstDescent'
SOURCE = ROOT/'SM_Descent_Hall.glb'
MASTER = '4766511fa39e8170a96b3adb41e2033f678b9cf0ce060c98964d3f556cfa25e4'
CENTERS = (.47, 4.62)
CRIMSON = 8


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


def identify(faces, lo, hi):
    centers = (hi+lo)/2
    picks = []
    for x in CENTERS:
        targets = np.array([(x, 2.34, .23), (x, 3.48, .244), (x, 2.21, .274),
                            (x-.355, 2.34, .267), (x+.355, 2.34, .267),
                            (x-.105, 2.5, .28), (x+.105, 2.5, .28)])
        ids = []
        for target in targets:
            found, = np.flatnonzero(np.linalg.norm(centers-target, axis=1) < .00001)
            ids.append(int(found))
        assert np.allclose(hi[ids[0]]-lo[ids[0]], (.79, 2.19, .048))
        picks.append(ids)
    assert set(faces[CRIMSON]) == {p[0] for p in picks}
    assert len(set(sum(picks, []))) == 14
    return picks


def install(doc, chunks, slot, attributes, indices):
    p = doc['meshes'][0]['primitives'][slot]
    keys = [p['attributes'][k] for k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT')]
    assert indices.max() < 65536 and indices.max() < len(attributes[0])
    for key, array in zip(keys+[p['indices']], [*attributes, indices.reshape(-1, 1)]):
        acc = doc['accessors'][key]
        acc['count'] = len(array)
        if 'min' in acc:
            acc.update(min=array.min(0).tolist(), max=array.max(0).tolist())
        payload = array.astype('<u2' if acc['componentType'] == 5123 else '<f4')
        chunks[acc['bufferView']] = payload.tobytes()


def atlas(doc, chunks):
    m = doc['materials'][CRIMSON]
    assert m['name'] == 'Hall wood crimson'
    pbr = m['pbrMetallicRoughness']
    pbr['baseColorFactor'] = [1., 1., 1., 1.]
    m['normalTexture']['scale'] = .78
    targets = (pbr['baseColorTexture'], m['normalTexture'], pbr['metallicRoughnessTexture'])
    for target, payload, label in zip(targets, maps(), ('base', 'normal', 'rough-metal')):
        name = 'GuildStandard-'+label
        target['index'] = len(doc['textures'])
        doc['textures'].append(dict(name=name, source=len(doc['images'])))
        mime = 'image/jpeg' if label == 'base' else 'image/png'
        doc['images'].append(dict(name=name, mimeType=mime, bufferView=len(chunks)))
        doc['bufferViews'].append(dict(buffer=0))
        chunks.append(payload)


def generate(out):
    entry = json.loads((ROOT/'manifest.json').read_bytes())['meshes']['Hall']
    assert sha256(SOURCE.read_bytes()).hexdigest() == entry['sha256'] == MASTER
    doc, chunks = read(SOURCE)
    records, faces, lo, hi = groups(doc, chunks)
    picks = identify(faces, lo, hi)
    assemblies = []
    for side, ids in enumerate(picks):
        board = np.concatenate([a[0][idx[labels == ids[0]]] for (a, idx), labels
                                in zip(records, faces) if ids[0] in labels])
        assert board.shape == (60, 3, 3)
        assemblies.append(make_standard(side, CENTERS[side], board, (lo[ids]+hi[ids])/2))
    for slot, ((a, idx), labels) in enumerate(zip(records, faces)):
        kept = idx[~np.isin(labels, picks)]
        if len(kept) == len(idx):
            continue
        if slot == CRIMSON:
            assert not len(kept)
            fields = [np.concatenate(z) for z in zip(assemblies[0][0], assemblies[1][0])]
            ids = np.concatenate([assemblies[0][1], assemblies[1][1]+len(assemblies[0][0][0])])
            install(doc, chunks, slot, fields, ids)
        else:
            assert slot in (0, 2, 3, 9)
            used, remap = np.unique(kept, return_inverse=True)
            install(doc, chunks, slot, [v[used] for v in a], remap.reshape(-1, 3))
    atlas(doc, chunks)
    write(doc, chunks, out)


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
