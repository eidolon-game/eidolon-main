"""Articulate the fused body of the quarry Borer in a separate Blender scene."""

import hashlib
import json
import sys
from math import cos, pi, sin
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "MineBorer"
META = json.loads((BASE / "manifest.json").read_text())
PIV = {}
for part in META["parts"]:
    f, r, u = part["pivot_cm"]
    PIV[part["name"]] = np.array([-r, -f, u + 148.0]) / 100
BODY = PIV["Body"]
RIG = "BorerMotion"
TAKE = "B_Borer_Stride"
DIGEST = "94bc7141588c3a57affcf744ecd6aac080af8c1dad7fa1e41e8a4eff35cfbc54"
LEGS = ["ForeLeft", "ForeRight", "HindLeft", "HindRight"]
NAMES = [
    "Root",
    "MineBorer_Body",
    "MineBorer_Head",
    "MineBorer_RearPlateLeft",
    "MineBorer_RearPlateRight",
] + [f"MineBorer_{l}{s}" for l in LEGS for s in ("", "_Lower", "_Foot")]
H = 7.7 / 1.05 / 60
STOP = 84 + (7.7 - 0.775) / H
OPEN = STOP + 15
READY = OPEN + 114
END = 281


def path(f):
    return min(0.775, f * 1.55 / 60) + max(0.0, min(6.925, (f - 84) * H))


def ramp(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def joint_points(j):
    s = (-1) ** j
    if j < 2:
        return np.array(
            [[s * 0.83, -0.77, 1.85], [s * 1.5, -0.65, 1.08], [s * 1.67, -1.35, 0.405]]
        )
    return np.array(
        [
            [s * 0.62, 1.04, 1.46],
            [s * 1.27, 1.67 - 0.12 * s, 0.6],
            [s * 1.37, 1.24, 0.185],
        ]
    )


def clusters(v, t):
    _, inv = np.unique(v.round(6), axis=0, return_inverse=True)
    faces = inv.reshape(-1)[t]
    a, b = faces.ravel(), np.roll(faces, 1, 1).ravel()
    graph = coo_matrix((np.ones(len(a)), (a, b)), shape=(inv.size, inv.size))
    return connected_components(graph, directed=False)[1][inv.reshape(-1)]


def smooth(x):
    t = np.clip(x, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def partition(v, t, material):
    labels = np.full(len(v), -1)
    w = np.zeros((len(v), len(NAMES)))
    w[:, 1] = 1.0
    for slot in (0, 1, 4):
        tri = t[material == slot]
        ids, loc = np.unique(tri, return_inverse=True)
        islands = clusters(v[ids], loc.reshape(-1, 3))
        for k in set(islands):
            vs = ids[islands == k]
            x, y, z = v[vs].mean(0)
            if slot == 0 and y > 0:
                continue
            if slot == 1 and not (abs(x) > 0.95 and z < 1.5):
                continue
            j = int(x < 0) + 2 * int(y > 0)
            labels[vs] = j
            idx = 5 + j * 3
            w[vs, 1] = 0.0
            if slot == 4:
                w[vs, idx + 2] = 1.0
                continue
            z = v[vs, 2]
            # Blend the muscles across both joints. The tendons use the
            # same continuous field so that they follow the forelegs.
            if j < 2:
                u = smooth((z - 0.73) / 0.77)
                anchor = smooth((1.38 - np.abs(v[vs, 0])) / 0.8) * smooth(
                    (z - 1.16) / 0.65
                )
                foot = smooth((0.84 - z) / 0.44)
            else:
                # Follow the diagonal tarsal crease. Its thin, oblique
                # triangles suffer under a vertical-only blend.
                ridge = smooth((z - 0.19) / 0.22) * smooth((1.0 - z) / 0.33)
                skin_z = z + 0.55 * ridge * np.clip(
                    v[vs, 1] - joint_points(j)[1, 1] + 0.15, -0.19, 0.19
                )
                u = smooth((skin_z - 0.27) / 0.83)
                anchor = smooth((1.04 - np.abs(v[vs, 0])) / 0.56) * smooth(
                    (z - 0.8) / 0.55
                )
                anchor = 1 - (1 - anchor) * (1 - smooth((z - 0.92) / 0.62))
                foot = smooth((0.77 - skin_z) / 0.59)
            w[vs, 1] = anchor
            w[vs, idx] = u * (1 - anchor)
            w[vs, idx + 1] = (1 - u) * (1 - anchor) * (1 - foot)
            w[vs, idx + 2] = (1 - u) * (1 - anchor) * foot
    assert np.allclose(w.sum(1), 1) and np.max((w > 0).sum(1)) <= 4
    low = np.array([v[labels == j, 2].min() for j in range(4)])
    assert np.all((low > 0.007) & (low < 0.025)), low
    return w, labels, low


def read(work):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 60
    scene.frame_start = 0
    scene.frame_end = END - 1
    objects = {}
    for part in META["parts"]:
        tag = part["name"]
        src = work / "Head.glb" if tag == "Head" else BASE / part["file"]
        assert hashlib.sha256(src.read_bytes()).hexdigest() == (
            DIGEST if tag == "Head" else part["sha256"]
        )
        old = set(scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(src), merge_vertices=False)
        (obj,) = set(scene.objects) - old
        assert obj.name == "SM_MineBorer_" + tag
        obj.location = PIV[tag]
        objects[tag] = obj
    bpy.context.view_layer.update()
    body = objects["Body"]
    v = np.array([vert.co[:] for vert in body.data.vertices]) + BODY
    tri = np.array([p.vertices[:] for p in body.data.polygons])
    mat = np.array([p.material_index for p in body.data.polygons])
    weights, labels, low = partition(v, tri, mat)
    return objects, v, tri, mat, weights, labels, low


def bind(objects, weights):
    data = bpy.data.armatures.new(RIG)
    rig = bpy.data.objects.new(RIG, data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    pivots = [
        np.zeros(3),
        *PIV.values(),
        *(p for j in range(4) for p in joint_points(j)),
    ]
    for i, (name, pt) in enumerate(zip(NAMES, pivots)):
        bone = data.edit_bones.new(name)
        bone.head = pt
        bone.tail = pt + np.array([0, 0.27, 0])
        if i:
            parent = 0 if i == 1 else 1 if i <= 4 or (i - 5) % 3 == 0 else i - 1
            bone.parent = data.edit_bones[NAMES[parent]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for j, obj in enumerate(objects.values()):
        if not j:
            for i, n in enumerate(NAMES):
                col = weights[:, i]
                ids = np.where(col > 0)[0]
                if not len(ids):
                    continue
                group = obj.vertex_groups.new(name=n)
                group.add(ids[col[ids] == 1].tolist(), 1.0, "REPLACE")
                for k in ids[col[ids] < 1]:
                    group.add([int(k)], float(col[k]), "REPLACE")
        else:
            group = obj.vertex_groups.new(name=NAMES[1 + j])
            group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        obj.modifiers.new(name="Study", type="ARMATURE").object = rig
    rig.animation_data_create()
    return rig


def transform(point, rot, goal=None):
    if goal is None:
        goal = point
    m = np.eye(4)
    m[:3, :3] = rot
    m[:3, 3] = goal - rot @ point
    return m


def rx(degrees):
    return Rotation.from_euler("x", degrees, degrees=True).as_matrix()


def hinges(pitch, release):
    axis = META["rear_open_from_rest"]["axis"]
    v = (
        np.array([axis[1], axis[0], -axis[2]])
        * release
        * META["rear_open_from_rest"]["radians"]
    )
    return [
        transform(PIV["Head"], rx(pitch)),
        transform(PIV["RearLeft"], Rotation.from_rotvec(v).as_matrix()),
        transform(PIV["RearRight"], Rotation.from_rotvec(-v).as_matrix()),
    ]


def baseline(f):
    return np.array(
        [
            np.eye(4),
            np.eye(4),
            *hinges(16 if 30 <= f < STOP else 0, int(OPEN <= f < READY)),
            *[np.eye(4) for _ in range(12)],
        ]
    )


def steps(j):
    # Lift, plant, world advance of the new print, apex clearance.
    foot = (
        [(0, 13.5, 0.52, 0.153), (29, 41, 0.775, 0.137)]
        if j in (0, 3)
        else [(14, 28, 0.775, 0.227)]
    )
    if j < 2:
        for i in range(3):
            land = 88.5 + 1.8 * j + 23 * i
            lift = 76 + j * 1.7 if not i else land - 13
            foot.append((lift, land, path(land) + 0.515, 0.35 if i else 0.24))
        foot.append((150 + 12 * j, 161 + 12 * j, 7.7, 0.145))
    else:
        for i in range(2):
            land = 99.5 + 1.8 * (j - 2) + 23 * i
            lift = 84.6 + 1.6 * (j - 2) if not i else land - 13
            foot.append((lift, land, path(land) + 0.555, 0.28 if i else 0.33))
        foot.append((132.5 + 1.8 * (j - 2), 145 + 1.8 * (j - 2), 7.7, 0.22))
    return foot


STEPS = [steps(j) for j in range(4)]


def footprint(f, j):
    advance = 0.0
    z = tilt = side = 0.0
    for a, b, target, h in STEPS[j]:
        if f <= a:
            break
        if f >= b:
            advance = target
            continue
        t = (f - a) / (b - a)
        e = sin(pi * t) ** 2
        advance += (target - advance) * ramp(t)
        z = h * e
        side = 0.055 * e * (-1) ** j
        tilt = min(10, h * 47) * e * cos(pi * t)
        break
    return np.array([side, path(f) - advance, z]), tilt


def curve(values):
    return PchipInterpolator(*np.array(values).T)


dz = curve(
    [
        (0, 0),
        (3, -0.037),
        (11, 0.016),
        (17, -0.045),
        (25, 0.016),
        (31, -0.057),
        (41, -0.09),
        (57, -0.045),
        (75, -0.175),
        (84, -0.015),
        (86, 0.017),
        (92, -0.125),
        (98, -0.015),
        (103, -0.126),
        (109, 0.017),
        (115, -0.125),
        (121, -0.015),
        (126, -0.126),
        (132, 0.017),
        (138, -0.125),
        (STOP, -0.094),
        (145, -0.223),
        (155, -0.113),
        (169, -0.064),
        (212, -0.096),
        (249, -0.081),
        (267, 0),
        (280, 0),
    ]
)
push = curve(
    [
        (0, 0),
        (7, -0.034),
        (18, 0.022),
        (31, -0.073),
        (44, -0.018),
        (66, 0.112),
        (75, 0.161),
        (84, -0.105),
        (89, -0.023),
        (110, 0),
        (135, 0),
        (STOP, -0.041),
        (144, -0.189),
        (153, 0.096),
        (167, -0.037),
        (181, 0.017),
        (205, 0),
        (280, 0),
    ]
)
pitch = curve(
    [
        (0, 0),
        (4, -1.1),
        (16, 1.3),
        (25, -1.1),
        (31, 2.1),
        (43, 3.8),
        (61, 1.8),
        (74, -1.6),
        (84, -3.3),
        (92, 3.5),
        (104, -3.3),
        (115, 3.5),
        (127, -3.3),
        (138, 3.5),
        (STOP, 2.2),
        (144, 6.1),
        (154, -2.8),
        (166, 0.7),
        (181, 0),
        (259, 0.8),
        (267, 0),
        (280, 0),
    ]
)
sway = curve(
    [
        (0, 0),
        (6, -0.035),
        (13, 0),
        (21, 0.038),
        (28, 0),
        (34, -0.03),
        (45, 0),
        (70, 0),
        (82, 0.045),
        (93, -0.043),
        (105, 0.048),
        (116, -0.043),
        (128, 0.048),
        (139, -0.043),
        (152, 0.028),
        (173, 0),
        (280, 0),
    ]
)


def normalize(v):
    return v / np.linalg.norm(v)


def align(a, b):
    v = np.cross(normalize(a), normalize(b))
    return Rotation.from_rotvec(
        v
        * (
            np.arctan2(np.linalg.norm(v), np.dot(normalize(a), normalize(b)))
            / max(1e-10, np.linalg.norm(v))
        )
    ).as_matrix()


def limb(f, j, body, offset):
    hip, knee, ankle = joint_points(j)
    start = body[:3, :3] @ hip + body[:3, 3]
    target, tilt = footprint(f, j)
    end = ankle + target - [0, 0, offset]
    a, b = np.linalg.norm(knee - hip), np.linalg.norm(ankle - knee)
    d = np.linalg.norm(end - start)
    axis = normalize(end - start)
    # Keep a soft bend as the muscles approach full extension.
    along = (a * a - b * b + d * d) / (2 * d)
    along = min(0.86 * d, max(0.26 * d, along))
    pole = knee - (
        hip
        + (ankle - hip)
        * np.dot(knee - hip, ankle - hip)
        / np.dot(ankle - hip, ankle - hip)
    )
    direction = normalize(pole - axis * np.dot(axis, pole))
    height = np.sqrt(0.023 + np.logaddexp(0, (a * a - along * along - 0.023) * 19) / 19)
    elbow = start + axis * along + direction * height
    q1 = Rotation.from_rotvec(
        0.72 * Rotation.from_matrix(align(knee - hip, elbow - start)).as_rotvec()
    ).as_matrix()
    q2 = Rotation.from_rotvec(
        (0.75 if j < 2 else 0.48)
        * Rotation.from_matrix(align(ankle - knee, end - elbow)).as_rotvec()
    ).as_matrix()
    return [
        transform(hip, q1, start),
        transform(ankle, q2, end),
        transform(ankle, rx(tilt), end),
    ]


def pose(f, low):
    s = float(sway(f))
    body = transform(
        BODY,
        Rotation.from_euler(
            "xyz", [float(pitch(f)), s * 36, s * 29], degrees=True
        ).as_matrix(),
        BODY + [s, float(push(f)), float(dz(f))],
    )
    wind = ramp((f - 30) / 7) * ramp((STOP + 8 - f) / 8)
    nod = 2.2 * sin(pi * (f - 37) / 10) * ramp((48 - f) / 9) if f > 37 else 0
    release = ramp((f - OPEN) / 8) * ramp((READY - f) / 8)
    return np.array(
        [
            np.eye(4),
            body,
            *[body @ a for a in hinges(16 * wind + nod, release)],
            *[m for j in range(4) for m in limb(f, j, body, low[j])],
        ]
    )


def build(work):
    obs, _v, _tri, _mat, w, _labels, low = read(work)
    rig = bind(obs, w)
    sc = bpy.context.scene
    rig.animation_data.action = bpy.data.actions.new(TAKE)
    prior = {}
    times = np.unique(
        np.r_[
            np.arange((END - 1) * 2 + 1) / 2, np.arange(0, 1741) / 10, STOP, OPEN, READY
        ]
    )
    bones = [rig.pose.bones[n] for n in NAMES]
    rest = np.array([b.bone.matrix_local for b in bones])
    for f in times:
        p = pose(f, low)
        for i, b in enumerate(bones[1:], 1):
            parent = NAMES.index(b.parent.name)
            tr = Matrix(
                np.linalg.inv(rest[i]) @ np.linalg.inv(p[parent]) @ p[i] @ rest[i]
            )
            q = tr.to_quaternion()
            if i in prior:
                q.make_compatible(prior[i])
            b.rotation_quaternion = q
            prior[i] = q.copy()
            b.location = tr.translation
            b.keyframe_insert("rotation_quaternion", frame=f, group=b.name)
            if i == 1 or i >= 5:
                b.keyframe_insert("location", frame=f, group=b.name)
    for fc in rig.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    for f, n in [
        (0, "Approach"),
        (30, "Windup"),
        (84, "Charge"),
        (STOP, "Impact"),
        (OPEN, "Recovery"),
        (READY, "Ready"),
    ]:
        sc.timeline_markers.new(n, frame=int(np.ceil(f)))
    sc.frame_set(0)
    rig.hide_set(True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "Borer.blend"), compress=True)


if __name__ == "__main__":
    build(Path(sys.argv[-1]).resolve())
