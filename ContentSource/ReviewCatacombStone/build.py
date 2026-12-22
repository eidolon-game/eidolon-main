"""Generate a stand-alone GLB variant from the single installed shell.

Keep the mesh, sections, image count and metal payload intact. Modify only stone
UV translations and uniform scales, base tints, normal strength and three maps.
"""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.dont_write_bytecode = True
from stone import maps

ROOT = Path(__file__).resolve().parents[1]/'FirstDescent'
SOURCE = ROOT/'SM_Descent_Catacombs.glb'
MASTER = '98d523780eac91eb0f8a7c00cafde4f4da5f81f4d092c18b8580a59fe9376b43'
TINTS = {0: (.282, .249, .211), 1: (.149, .148, .138),
         3: (.515, .442, .335), 4: (.216, .213, .207)}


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


def components(doc, chunks):
    # The bevels often use ashlar even where the broad face uses another tint.
    # Weld only in this lookup so each connected piece gets one UV transform.
    primitives = doc['meshes'][0]['primitives']
    xyz = [field(doc, chunks, p['attributes']['POSITION']) for p in primitives]
    pts, ids = np.unique(np.concatenate(xyz), axis=0, return_inverse=True)
    offsets = np.cumsum([0]+list(map(len, xyz)))
    faces = np.concatenate([field(doc, chunks, p['indices']).astype(int)+offsets[i]
                            for i, p in enumerate(primitives)]).reshape(-1, 3)
    tri = ids.reshape(-1)[faces]
    a, b = tri.ravel(), np.roll(tri, 1, 1).ravel()
    graph = coo_matrix((np.ones(len(a)), (a, b)), shape=(len(pts), len(pts)))
    count, labels = connected_components(graph, directed=False)
    assert count == 1438
    return np.split(labels[ids.reshape(-1)], offsets[1:-1]), count


def courses(doc, chunks, parts, scale, phase):
    """Keep neighbouring wall courses in different strips of the same periodic tile."""
    xyz = np.concatenate([field(doc, chunks, p['attributes']['POSITION'])
                          for p in doc['meshes'][0]['primitives']])
    lo = np.full((len(scale), 3), np.inf)
    hi = -lo
    np.minimum.at(lo, np.concatenate(parts), xyz)
    np.maximum.at(hi, np.concatenate(parts), xyz)
    span = hi-lo
    center = .5*(hi+lo)
    thin = np.minimum(span[:, 0], span[:, 2])
    walls = ((abs(span[:, 1]-.356) < .020) & (abs(thin-.267) < .020))
    assert walls.sum() == 1040
    row = np.floor(center[:, 1]/.375)
    along = np.where(span[:, 0] > span[:, 2], center[:, 0], center[:, 2])
    # Projected wall V in the original GLB is 1 - .75*height. Reserve
    # > one block height between adjoining courses, including the stagger.
    mid = (.414214*row + .061*along + .020*phase[:, 1] + .315) % 1
    shift = mid - (1-.75*center[:, 1])*scale[:, 0]
    phase[walls, 1] = shift[walls] % 1


def generate(out):
    entry = json.loads((ROOT/'manifest.json').read_bytes())['meshes']['Catacombs']
    assert sha256(SOURCE.read_bytes()).hexdigest() == entry['sha256'] == MASTER
    doc, chunks = read(SOURCE)
    parts, n = components(doc, chunks)
    rng = np.random.default_rng(5027)
    scale = rng.uniform(1.036, 1.297, size=(n, 1))
    phase = rng.random((n, 2))
    courses(doc, chunks, parts, scale, phase)
    for i, prim in enumerate(doc['meshes'][0]['primitives']):
        assert prim['material'] == i
        if i not in TINTS:
            assert doc['materials'][i]['name'] == 'Catacombs bronze'
            continue
        mat = doc['materials'][i]
        pbr = mat['pbrMetallicRoughness']
        assert [pbr['baseColorTexture']['index'], mat['normalTexture']['index'],
                pbr['metallicRoughnessTexture']['index']] == [0, 1, 2]
        pbr['baseColorFactor'] = [*TINTS[i], 1]
        mat['normalTexture']['scale'] = .87
        uv = field(doc, chunks, prim['attributes']['TEXCOORD_0'])
        # Positive similarity without rotation leaves tangent direction and parity intact.
        uv[:] = uv*scale[parts[i]] + phase[parts[i]]
    for i, payload in enumerate(maps()):
        image = doc['images'][i]
        assert image['name'].startswith('stone-0.8-0-')
        chunks[image['bufferView']] = payload
    write(doc, chunks, out)


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
