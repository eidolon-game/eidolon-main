"""Rebuild a blind recess and its fittings within the Descent master bounds."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.dont_write_bytecode = True
from entrance import make_entrance, maps

ROOT = Path(__file__).resolve().parents[1]/'FirstDescent'
SOURCE = ROOT/'SM_Descent_Descent.glb'
MASTER = '04306eeb6d2077abff0615a2707078353b106590d52f6e258d2fb95213eb810f'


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




def selected(lo, hi):
    centers = [(0,2.18,-1.02)]
    centers += [(k*.239,1.21+(4-abs(k))*.101,.022) for k in range(-4,5)]
    centers += [(0,h,.074) for h in (.28,1.72,2.25)]
    centers += [(s*1.83,1.90,.279) for s in (-1,1)]
    centers += [(s*1.83,2.56,.325) for s in (-1,1)]
    centers += [(k*.677,4.83,0) for k in (-3,-1,1,3)]
    ids = []
    for center in centers:
        i, = np.flatnonzero(np.linalg.norm(.5*(lo+hi)-center, axis=1) < 1.e-5)
        ids.append(i)
    assert len(lo) == 104 and len(set(ids)) == 21
    return ids


def generate(out):
    entry = json.loads((ROOT/'manifest.json').read_bytes())['meshes']['Descent']
    assert sha256(SOURCE.read_bytes()).hexdigest() == entry['sha256'] == MASTER
    doc, chunks = read(SOURCE)
    records, faces, lo, hi = groups(doc, chunks)
    ids = selected(lo, hi)
    parts = make_entrance()
    for slot, ((attrs, idx), labels) in enumerate(zip(records, faces)):
        kept = idx[~np.isin(labels, ids)]
        used, remap = np.unique(kept, return_inverse=True)
        vertices, tris = [v[used] for v in attrs], remap.reshape(-1, 3)
        if slot in parts:
            fields, new = parts[slot]
            vertices = [np.concatenate(pair) for pair in zip(vertices, fields, strict=True)]
            tris = np.concatenate([tris,new+len(used)])
        install(doc, chunks, slot, vertices, tris)
    # Isolate all names, including byte-identical stone, from other import tests.
    for kind, start in [('stone',0),('bronze',3),('iron',6)]:
        if start:
            for j, payload in enumerate(maps(kind)):
                chunks[doc['images'][start+j]['bufferView']] = payload
            mat = doc['materials'][start//3+1]
            mat['pbrMetallicRoughness']['baseColorFactor'] = [1,1,1,1]
        for j, label in enumerate(['color','normal','rough-metal']):
            name = 'Entrance10-'+kind+'-'+label
            doc['images'][start+j]['name'] = doc['textures'][start+j]['name'] = name
    doc['materials'][1]['pbrMetallicRoughness']['baseColorFactor'] = [.022,.021,.019,1]
    doc['asset']['generator'] = 'Eidolon / ReviewAbyssEntrance / build.py'
    write(doc, chunks, out)


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
