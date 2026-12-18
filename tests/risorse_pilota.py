"""Prove locali che non richiedono i modelli privati."""
from pathlib import Path
import json
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools'))
from verifica_kael import fingerprints
from verifica_kit import index


def sample(offset=0, duplicate=False):
    channel = {'target': {'node': 1, 'path': 'rotation'}, 'sampler': 0}
    sampler = {'input': 0, 'output': 1, 'interpolation': 'LINEAR'}
    animation = {'name': 'Idle', 'channels': [channel], 'samplers': [sampler]}
    doc = {'skins': [{'joints': list(range(17))}],
           'animations': [animation] * (2 if duplicate else 1),
           'accessors': [{'bufferView': i, 'type': kind, 'componentType': 5126, 'count': 1}
                         for i, kind in enumerate(('SCALAR', 'VEC4'))],
           'bufferViews': [{'buffer': 0, 'byteLength': 4},
                           {'buffer': 0, 'byteOffset': 4 + offset, 'byteLength': 16}]}
    header = json.dumps(doc).encode()
    header += b' ' * (-len(header) % 4)
    data = struct.pack('<5f', 0, 0, 0, 0, 1)
    return (struct.pack('<4sIII4s', b'glTF', 2, 28 + len(header) + len(data), len(header), b'JSON')
            + header + struct.pack('<I4s', len(data), b'BIN\0') + data)


class Checkpoint(unittest.TestCase):
    def test_manifest(self):
        row = b'0' * 64 + b'  mesh.glb\n'
        self.assertEqual(index(row, 'kit/'), {'kit/mesh.glb': '0' * 64})
        for bad in (b'', row * 2, b'x', row.replace(b'mesh', b'../mesh'),
                    row.replace(b'mesh', b'D:\\mesh'), row.replace(b'mesh', b'/mesh')):
            with self.assertRaises(ValueError):
                index(bad, '')

    def test_binary(self):
        good = sample()
        self.assertEqual(list(fingerprints(good)), ['Idle'])
        modified = good[:-1] + b'\0'
        self.assertNotEqual(fingerprints(good), fingerprints(modified))

    def test_broken(self):
        for bad in (b'', sample()[:-1], sample(1), sample(duplicate=True)):
            with self.assertRaises(ValueError):
                fingerprints(bad)


if __name__ == '__main__':
    unittest.main()
