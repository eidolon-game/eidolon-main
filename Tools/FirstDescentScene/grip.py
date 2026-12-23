"""Blender 4.3.2, read-only study for #244. See docs/game/first-descent-scene/presa.md."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import radians, sqrt
from pathlib import Path
import struct
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion

# Pinned to #246, in cm and seconds. Gravity is a hypothesis from #93.
ROOM, HALF, SPEED, GRAVITY, FLIGHT = 300., 96., 500., 980., .773
OFF, DOWN, END = 15, 76, 96  # #151 at 60 fps, two samples per frame
TO_BLENDER = Matrix.Rotation(radians(90), 4, 'X')
GRIP = Matrix.Translation((0., 0., .015))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verified(path, digest):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, f"Unexpected SHA-256 for {path.name}")
    return data


def glb(path, digest):
    # Both pinned files use tightly packed float accessors, no external buffers.
    data = verified(path, digest)
    size, = struct.unpack_from('<I', data, 12)
    doc = json.loads(data[20:20 + size])
    binary = memoryview(data)[28 + size:]

    def values(index):
        a = doc['accessors'][index]
        view = doc['bufferViews'][a['bufferView']]
        cols = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        offset = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        require(a['componentType'] == 5126 and 'byteStride' not in view, 'accessor')
        return np.frombuffer(binary, '<f4', cols * a['count'], offset).reshape(-1, cols)

    return doc, values


def weapon(folder):
    doc, values = glb(folder / 'ValdrisRecruitSword.glb',
                      '0a13146b06a84069ce42aa4d5371b2740f8ae306d8cd7c79fe63809997804dff')
    parts = []
    for node in doc['nodes']:
        require(not {'children', 'rotation', 'scale', 'matrix'}.intersection(node), 'sword TRS')
        delta = np.array(node.get('translation', [0., 0., 0.]))
        if node['name'] == 'Grip core':
            require(np.allclose(delta, [0., .015, 0.]), 'grip pivot')
        for primitive in doc['meshes'][node['mesh']]['primitives']:
            parts.append(values(primitive['attributes']['POSITION']) + delta)
    vertices = np.vstack(parts) @ np.asarray(TO_BLENDER.to_3x3()).T
    require(np.allclose([vertices[:, 2].min(), vertices[:, 2].max()], [-.112, .91]), 'blade')
    print(f'{len(doc["nodes"])} parts, {len(vertices)} positions')
    return vertices


def measure(rig):
    sword = bpy.data.objects['Valdris']
    for label in ('B_Presa', 'B_Vicino', 'B_Lontano', 'B_Interrotto', 'B_Mancato'):
        rig.animation_data.action = bpy.data.actions[label]
        sword.animation_data.action = bpy.data.actions['Spada_' + label]
        frames = []
        for tick in range(60, 161):
            bpy.context.scene.frame_set(tick // 2, subframe=(tick % 2) * .5)
            hand = rig.matrix_world @ rig.pose.bones['Hand.R'].matrix
            frames.append(np.asarray(hand.inverted() @ sword.matrix_world @ GRIP))
        if label == 'B_Presa':
            socket = np.mean(frames, axis=0)
        diff = np.asarray(frames) - socket
        drift = np.linalg.norm(diff[:, :3, 3], axis=1).max() * 1000
        axes = np.abs(diff[:, :3, :3]).max()
        print(f'{label} peak relative offset {drift:.6f} mm, axis delta {axes:.2g}')
        if label in ('B_Interrotto', 'B_Mancato'):
            require(drift > 70., 'negative control attached')
        else:
            require(drift < .002 and axes < 2e-6, 'grip drift')
    rest = np.asarray(rig.data.bones['Hand.R'].matrix_local) @ socket
    print('Blender bind, columns X Y Z grip_m\n', rest[:3])
    print('Midpoint +12 mm in bind (m)', rest[:3, 3] - .003 * rest[:3, 2])
    return Matrix(socket)


def jump(folder, rig):
    doc, values = glb(folder / 'A_Kael_Jump.glb',
                      '0b07061c3b97fed3d272fc934865d4d318bc7fab1ae236d3fa70a09b21615b27')
    action, = doc['animations']
    channels = {}
    for ch in action['channels']:
        sampler = action['samplers'][ch['sampler']]
        target = ch['target']
        require(np.allclose(values(sampler['input'])[:, 0], np.arange(193) / 120), 'clock')
        channels[target['node'], target['path']] = values(sampler['output'])

    def pose(tick):
        bones = {}

        def visit(i, parent):
            node = doc['nodes'][i]

            def read(field, default):
                if tick is not None and (i, field) in channels:
                    return channels[i, field][tick]
                return node.get(field, default)

            x, y, z, w = read('rotation', [0, 0, 0, 1])
            local = Matrix.LocRotScale(read('translation', [0, 0, 0]), Quaternion((w, x, y, z)),
                                       read('scale', [1, 1, 1]))
            world = parent @ local
            if i in doc['skins'][0]['joints']:
                bone = rig.data.bones[node['name']]
                expected = bone.parent.name if bone.parent else 'Kael'
                require(expected == parents[i], 'parent ' + bone.name)
                bones[bone.name] = world
            for child in node.get('children', []):
                visit(child, world)

        # The exported joint basis is already local to the bone. Convert the scene once.
        visit(root, TO_BLENDER)
        return bones

    parents = {child: n['name'] for n in doc['nodes'] for child in n.get('children', [])}
    root, = [i for i in doc['scenes'][0]['nodes'] if doc['nodes'][i]['name'] == 'Kael']
    rest = pose(None)
    error = max(np.abs(np.asarray(m) - np.asarray(rig.data.bones[k].matrix_local)).max()
                for k, m in rest.items())
    print(f'{len(rest)} common joints, maximum bind matrix entry difference {error:.3g}')
    require(len(rest) == 17 and error < 1e-5, 'bind mismatch')
    return pose


def envelope(pose, socket, vertices, table):
    # From #246 the blade sits 15 mm below the socket. Keep the two offsets separate.
    local = socket @ GRIP.inverted()
    height = ROOM - 2 * HALF
    impact = (SPEED - sqrt(SPEED ** 2 - 2 * GRAVITY * height)) / GRAVITY
    rows = []
    for tick in range(2 * OFF, 2 * END + 1):
        frame = tick / 2
        world = np.asarray(pose(tick)['Hand.R'] @ local)
        top = 100 * (vertices @ world[2, :3] + world[2, 3]).max()
        # Independent of the flight model. Actor Z above this value puts steel through the plane.
        limit = ROOM - top + HALF
        t = (frame - OFF) * FLIGHT / (DOWN - OFF)
        rise = SPEED * t - GRAVITY * t * t / 2
        if t >= impact:
            rise = max(0., height - GRAVITY * (t - impact) ** 2 / 2)
        if frame >= DOWN:
            rise = 0.  # confirmed landing takes priority in SceneRules
        rows.append((frame, top, limit, rise, HALF + rise - limit))
    print('F,weapon_top_from_base_cm,actor_Z_limit_cm,modeled_rise_cm,modeled_excess_cm')
    peak = max(rows, key=lambda row: row[-1])
    for row in rows:
        if table or row[0] in (OFF, 30, peak[0], 45, DOWN, 81, END):
            print(','.join(f'{v:.4f}' for v in row))
    hits = [r[0] for r in rows if r[-1] > 0]
    print(f'Modeled crossings {len(hits)}/{len(rows)}', (hits[0], hits[-1]) if hits else ())
    print('Study only. No UE collision, visual acceptance or gameplay result.')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('studio', type=Path)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--table', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    verified(args.studio, '964b01024cf81c9da2fc7489647f0d6eb3e45ab72b5e1f63cc19f3c4bbcd6bb4')
    folder = args.folder.resolve()
    vertices = weapon(folder)
    bpy.ops.wm.open_mainfile(filepath=str(args.studio.resolve()), load_ui=False, use_scripts=False)
    rig = bpy.data.objects['Kael']
    pose = jump(folder, rig)
    envelope(pose, measure(rig), vertices, args.table)


if __name__ == '__main__':
    main()
