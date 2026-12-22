"""Build the single in-place take against the verified public Kael R02 rig."""

from pathlib import Path
import argparse
import hashlib
import json
import struct

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation


R02 = "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
RATE = 120
LAST = 192


def rotation(axis, deg):
    return Rotation.from_euler(axis, deg, degrees=True).as_matrix()


# Authoring coordinates in metres: +X left, -Y forward, Z up.
BASIS = rotation("x", 90)


def swing(a, b):
    """Shortest arc from neutral segment to its IK direction."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    return Rotation.from_quat([*np.cross(a, b), 1 + a @ b]).as_matrix()


def source(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != R02:
        raise ValueError("Expected the unmodified public R02 from #88")
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + length])
    (skin,) = doc["skins"]
    ids = skin["joints"]
    if sorted(ids) != list(range(17)):
        raise ValueError("Unexpected joint map")
    nodes = doc["nodes"][:17]
    ibm = doc["accessors"][skin["inverseBindMatrices"]]
    view = doc["bufferViews"][ibm["bufferView"]]
    offset = 28 + length + view["byteOffset"] + ibm.get("byteOffset", 0)
    bind = np.frombuffer(data, "<f4", 17 * 16, offset).reshape(17, 16)
    return nodes, ids, bind


def rig(nodes, root):
    parent, pos, axes = {}, {}, {}

    def visit(index, prev, origin, basis):
        node = nodes[index]
        name = node["name"]
        parent[name] = prev
        pos[name] = origin + basis @ node.get("translation", [0.0, 0.0, 0.0])
        axes[name] = (
            basis @ Rotation.from_quat(node.get("rotation", [0.0, 0.0, 0.0, 1.0])).as_matrix()
        )
        for child in node.get("children", []):
            visit(child, name, pos[name], axes[name])

    visit(root, None, np.zeros(3), BASIS)
    if len(pos) != 17 or parent["Root"] is not None:
        raise ValueError("Hierarchy")
    return parent, pos, axes


def controls():
    # Frame at 60 fps, pelvis height and fore/aft bias, spine, chest, gaze, twist,
    # L/R upper arm pitch, L/R elbow flexion, arm spread (degrees).
    # fmt: off
    body = np.array([
        [0, .916, .000,  1,  1,  0,  0,   0,  -1,   7,   9, -6],
        [3, .901, .012,  5,  7,  1,  1,   9,   6,  12,  14, -3],
        [8, .742, .092, 22, 31,  8,  3,  45,  38,  16,  21,  3],
        [10,.754, .074, 23, 29,  7,  4,  40,  31,  12,  26,  5],
        [13,.873,-.008,  9, 11,  0,  2,   9, -32,  17,  44,  2],
        [15,.958,-.048,  4,  5, -3, -4, -17, -68,  26,  42, -1],
        [20,.949,-.060,  3,  5, -5, -9, -29, -97,  30,  33, -3],
        [29,.913,-.034, 10, 13, -1,-12,   6, -76,  31,  46,  5],
        [42,.885,-.006, 16, 21,  6,-13,  35, -42,  32,  63, 10],
        [50,.880, .010, 16, 20,  9,-10,  40, -34,  28,  58, 13],
        [62,.893, .022, 12, 15, 12, -6,  33,  -7,  20,  42, 24],
        [71,.924, .025,  8, 10, 13, -2,  20,  15,  17,  22, 30],
        [76,.946, .019,  7, 10, 10,  1,  16,  20,  13,  16, 26],
        [81,.715, .092, 25, 34, 15,  4, -32, -24,  30,  34, 14],
        [83,.722, .091, 26, 36, 16,  4, -46, -38,  34,  34, 10],
        [89,.866, .025, 10, 14,  3,  1,  -8, -12,  21,  19,  0],
        [93,.914, .002,  2,  2, -1,  0,   4,   3,   8,  10, -5],
        [96,.916, .000,  1,  1,  0,  0,   0,  -1,   7,   9, -6],
    ])
    # Pitch around the toe of the actual R02 outsole, then clearance above
    # the capsule base, posterior offset, lateral opening. L leads, R trails.
    legs = np.array([
        [0,   0,  0,    0,    0,     0,     0,   0],
        [11,  0,  0,    0,    0,     0,     0,   0],
        [13,  4,  2,    0,    0,     0,     0,   0],
        [15, 17, 15,    0,    0,     0,     0,   0],
        [19, 26, 30, .036, .021, -.041,  .030,.007],
        [27, 21, 42, .145, .055, -.165,  .161,.026],
        [41, 10, 48, .292, .126, -.263,  .297,.048],
        [47,  9, 47, .306, .140, -.274,  .312,.051],
        [55,  8, 42, .286, .127, -.253,  .279,.054],
        [65,  9, 30, .144, .084, -.160,  .168,.042],
        [72, 11, 18, .024, .027, -.039,  .031,.011],
        [76, 12, 13,    0,    0,     0,     0,   0],
        [79,  0,  0,    0,    0,     0,     0,   0],
        [96,  0,  0,    0,    0,     0,     0,   0],
    ])
    # fmt: on
    return [PchipInterpolator(a[:, 0], a[:, 1:])(np.arange(LAST + 1) / 2) for a in (body, legs)]


def pose(body, legs, rest):
    h, back, lean, chest, gaze, twist, al, ar, el, er, spread = body
    pelvis = np.array([0.001 * twist, back, h])

    # Absolute deltas from rest. Keep view level as shoulders counter-rotate.
    def X(a):
        return rotation("x", a)

    def Y(a):
        return rotation("y", a)

    def Z(a):
        return rotation("z", a)

    rot = dict(
        Root=np.eye(3),
        Pelvis=Z(-twist * 0.32) @ X(lean * 0.32),
        Spine=Z(twist * 0.32) @ X(lean),
        Chest=Z(twist) @ X(chest) @ Y(0.22 * twist),
        Head=Z(0.12 * twist) @ X(gaze),
    )
    for j, (side, sign) in enumerate([(".L", 1), (".R", -1)]):
        arm = Z(twist) @ X([al, ar][j]) @ Y(-spread * sign)
        forearm = arm @ X(-[el, er][j])
        rot["Arm" + side], rot["Forearm" + side] = arm, forearm
        rot["Hand" + side] = forearm @ Z(9 * sign) @ X(4)

        thigh, shin, foot = [p + side for p in ("Thigh", "Shin", "Foot")]
        pole = np.array([0.18 * sign, -1.0, 0.0])
        toe = np.array([rest[foot][0], -0.213, 0.0])
        rot[foot] = X(legs[j])
        ankle = toe + rot[foot] @ (rest[foot] - toe) + [sign * legs[6], legs[4 + j], legs[2 + j]]
        hip = pelvis + rot["Pelvis"] @ (rest[thigh] - rest["Pelvis"])
        upper, lower = rest[shin] - rest[thigh], rest[foot] - rest[shin]
        length = np.linalg.norm(ankle - hip)
        line = (ankle - hip) / length
        pole -= line * (pole @ line)
        along = (upper @ upper - lower @ lower + length**2) / (2 * length)
        bend = upper @ upper - along**2
        if bend <= 0:
            raise ValueError(("Unreachable", side, h, length))
        knee = hip + line * along + pole * np.sqrt(bend) / np.linalg.norm(pole)
        rot[thigh], rot[shin] = swing(upper, knee - hip), swing(lower, ankle - knee)
    return pelvis, rot


def build(reference, target):
    nodes, ids, bind = source(reference)
    parent, pos, axes = rig(nodes, ids[0])
    doc = dict(
        asset={"version": "2.0", "generator": "Eidolon / Kael Jump 01"},
        scene=0,
        scenes=[dict(nodes=[17, 18])],
        nodes=nodes,
        bufferViews=[],
        accessors=[],
    )
    binary = bytearray()

    def add(array, kind, component=5126, bounds=False, target=None):
        a = np.asarray(array, dtype={5126: "<f4", 5123: "<u2"}[component])
        assert np.isfinite(a).all()
        view = dict(buffer=0, byteOffset=len(binary), byteLength=a.nbytes)
        if target:
            view["target"] = target
        acc = dict(
            bufferView=len(doc["bufferViews"]), count=len(a), componentType=component, type=kind
        )
        if bounds:
            acc.update(
                min=a.min(axis=0).reshape(-1).tolist(), max=a.max(axis=0).reshape(-1).tolist()
            )
        binary.extend(a.tobytes())
        binary.extend(bytes(-len(binary) % 4))
        doc["bufferViews"].append(view)
        doc["accessors"].append(acc)
        return len(doc["accessors"]) - 1

    # Minimal original joint markers keep the skin addressable on import.
    # No reference geometry, clips, materials, morphs or textures are embedded.
    names = [nodes[i]["name"] for i in ids]
    nodes.extend(
        [dict(name="Kael", children=[ids[0]]), dict(name="QA_joint_markers_only", mesh=0, skin=0)]
    )
    doc["skins"] = [dict(name="Kael", joints=ids, inverseBindMatrices=add(bind, "MAT4"))]
    verts, indices, joints = [], [], []
    for j, name in enumerate(names):
        base = len(verts)
        for axis in np.vstack([np.eye(3), -np.eye(3)]):
            verts.append(BASIS.T @ (pos[name] + axis * 0.014))
            joints.append([j, 0, 0, 0])
        for i, k in [(0, 1), (1, 3), (3, 4), (4, 0)]:
            indices.extend([base + i, base + k, base + 2, base + k, base + i, base + 5])
    attr = dict(
        POSITION=add(verts, "VEC3", bounds=True, target=34962),
        JOINTS_0=add(joints, "VEC4", 5123, target=34962),
        WEIGHTS_0=add([[1, 0, 0, 0]] * len(verts), "VEC4", target=34962),
    )
    doc["meshes"] = [
        dict(
            name="QA_joint_markers_only",
            primitives=[dict(attributes=attr, indices=add(indices, "SCALAR", 5123, target=34963))],
        )
    ]
    take = dict(name="A_Kael_Jump", samplers=[], channels=[])
    times = add(np.arange(LAST + 1) / RATE, "SCALAR", bounds=True)
    samples = [pose(a, b, pos) for a, b in zip(*controls())]

    def track(index, path, values):
        output = add(values, "VEC4" if path == "rotation" else "VEC3")
        take["channels"].append(
            dict(sampler=len(take["samplers"]), target=dict(node=index, path=path))
        )
        take["samplers"].append(dict(input=times, output=output, interpolation="LINEAR"))

    track(ids[1], "translation", [axes["Root"].T @ p for p, _ in samples])
    for i, name in zip(ids[1:], names[1:]):
        par = parent[name]
        matrices = [(r[par] @ axes[par]).T @ (r[name] @ axes[name]) for _, r in samples]
        quats = Rotation.from_matrix(matrices).as_quat()
        for f in range(1, len(quats)):
            if quats[f] @ quats[f - 1] < 0:
                quats[f] *= -1
        track(i, "rotation", quats)
    doc.update(animations=[take], buffers=[dict(byteLength=len(binary))])
    meta = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    meta += b" " * (-len(meta) % 4)
    target.write_bytes(
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(meta) + len(binary), len(meta), b"JSON")
        + meta
        + struct.pack("<I4s", len(binary), b"BIN\0")
        + binary
    )
    print(hashlib.sha256(target.read_bytes()).hexdigest(), target.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    if args.target.exists():
        parser.error("Use an unused output path")
    build(args.reference, args.target)
